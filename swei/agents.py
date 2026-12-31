"""Talks to the coding agent the user is already signed in to.

One contract for every agent: a request goes in on stdin, one reply comes out. Each request carries
the whole conversation, so nothing depends on an agent remembering a session. Tools are switched off,
the agent runs in an empty folder, and any reply that follows tool use is thrown away."""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .runner import run_process


class AgentError(Exception):
    pass


@dataclass
class Reply:
    text: str
    tools: list[str] = field(default_factory=list)


# Set by the agent that launched us. Left in place, a nested agent thinks it is a sub-task.
NESTED = re.compile(r"^(CLAUDECODE|CLAUDE_CODE_(?!OAUTH|USE_)\w*|CODEX_(?!HOME)\w*|AGY_\w*|ANTIGRAVITY_(?!HOME)\w*)$")


# How the agents say that nobody is signed in, each in its own words.
SIGNED_OUT = re.compile(r"not (logged|signed) in|/login|codex login|oauth|authenticat|unauthori[sz]ed|\b401\b|invalid api key", re.I)
SHELL = "powershell" if os.name == "nt" else "sh"


def _env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not NESTED.match(k)}
    env["PATH"] = os.pathsep.join([env.get("PATH", ""), *_usual()])  # what one of them starts may be there too
    return env


def _usual() -> list[str]:
    """Where the installers put these programs, for when that is not on the PATH yet."""
    if os.name == "nt":
        return [str(Path.home() / ".local" / "bin"), str(Path(os.environ.get("LOCALAPPDATA", ""), "agy", "bin"))]
    return [str(Path.home() / ".local" / "bin"), "/opt/homebrew/bin", "/usr/local/bin"]


def find(binary: str) -> str | None:
    return shutil.which(binary) or shutil.which(binary, path=os.pathsep.join(_usual()))


def _lines(out: str) -> list[dict[str, Any]]:
    found = []
    for line in out.split("\n"):  # other line separators can occur inside a string
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict):
            found.append(d)
    return found


class Agent:
    key = ""
    label = ""
    binary = ""
    checked = True  # tools can be switched off, or their use is reported
    can_search = True
    long = True  # takes requests that hold a whole small codebase
    search_tools: tuple[str, ...] = ()
    install: dict[str, str] = {}
    sign_in = ""

    def __init__(self, model: str | None = None) -> None:
        self.model = model

    def available(self) -> bool:
        return find(self.binary) is not None

    def command(self, system: str, prompt: str, search: bool, effort: str, aside: Path) -> tuple[list[str], str]:
        """(arguments, stdin). `aside` is a folder for files the agent reads at startup."""
        raise NotImplementedError

    def parse(self, out: str) -> Reply:
        raise NotImplementedError

    def ask(self, system: str, prompt: str, **kw: Any) -> Reply:
        try:
            return self._ask(system, prompt, **kw)
        except AgentError as e:
            if self.sign_in and SIGNED_OUT.search(str(e)):
                raise AgentError(f"{self.label} is not signed in. Run this in a terminal: {self.sign_in}") from e
            raise

    def _ask(
        self,
        system: str,
        prompt: str,
        *,
        search: bool = False,
        effort: str = "low",
        timeout: float = 120,
        cancel: threading.Event | None = None,
    ) -> Reply:
        if search and not self.can_search:
            raise AgentError(f"{self.label} cannot be limited to web search.")
        with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
            empty, aside = Path(tmp, "empty"), Path(tmp, "aside")
            empty.mkdir()
            aside.mkdir()
            exe = find(self.binary)
            if not exe:
                raise AgentError(f"{self.label} is not installed.")
            argv, stdin = self.command(system, prompt, search, effort, aside)
            code, out, err = run_process([exe, *argv[1:]], cwd=empty, timeout=timeout, env=_env(), stdin=stdin, cancel=cancel)
        if cancel is not None and cancel.is_set():
            raise AgentError("Cancelled.")
        if code is None:
            raise AgentError(f"{self.label} did not answer within {timeout:.0f} seconds.")
        reply = self.parse(out.replace("\r\n", "\n"))  # Windows programs end lines with both
        if not reply.text.strip():
            last = (err.strip() or out.strip() or "no output").splitlines()[-1][:300]
            raise AgentError(f"{self.label} gave no reply: {last}")
        extra = [t for t in reply.tools if not (search and t in self.search_tools)]
        if extra:
            raise AgentError(f"{self.label} used a tool ({extra[0]}), so its reply was thrown away.")
        reply.text = reply.text.strip()
        return reply


class Claude(Agent):
    key, label, binary = "claude", "Claude Code", "claude"
    install = {"sh": "curl -fsSL https://claude.ai/install.sh | bash", "powershell": "irm https://claude.ai/install.ps1 | iex"}
    sign_in = "claude auth login"
    search_tools = ("WebSearch",)

    def command(self, system, prompt, search, effort, aside):
        f = aside / "system.txt"
        f.write_text(system, encoding="utf-8", errors="replace")
        argv = [
            "claude",
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--strict-mcp-config",
            "--setting-sources=",
            "--no-session-persistence",
        ]
        argv += ["--disable-slash-commands", "--effort", effort, "--system-prompt-file", str(f)]
        argv += ["--tools", "WebSearch", "--allowedTools", "WebSearch"] if search else ["--tools="]
        return argv + (["--model", self.model] if self.model else []), prompt

    def parse(self, out):
        r = Reply("")
        for d in _lines(out):
            if d.get("type") == "assistant":
                r.tools += [c.get("name", "tool") for c in d["message"].get("content", []) if c.get("type") == "tool_use"]
            elif d.get("type") == "result":
                if d.get("is_error"):
                    raise AgentError(f"Claude Code: {str(d.get('result') or d.get('subtype'))[:300]}")
                r.text = d.get("result") or ""
        return r


class Codex(Agent):
    key, label, binary = "codex", "Codex", "codex"
    install = {
        "sh": "curl -fsSL https://chatgpt.com/codex/install.sh | sh",
        "powershell": "irm https://chatgpt.com/codex/install.ps1 | iex",
    }
    sign_in = "codex login"
    search_tools = ("web_search",)
    OFF = (
        "shell_tool",
        "unified_exec",
        "apps",
        "plugins",
        "hooks",
        "multi_agent",
        "browser_use",
        "computer_use",
        "image_generation",
        "view_image",
        "code_mode_host",
    )
    _known: set[str] | None = None

    def _features(self) -> list[str]:
        """Only name features this version has: an unknown one stops the run."""
        if Codex._known is None:
            exe = find("codex") or "codex"
            code, out, _ = run_process([exe, "features", "list"], cwd=Path(tempfile.gettempdir()), timeout=20, env=_env())
            known = {x.split()[0] for x in out.splitlines() if x.split() and "removed" not in x}
            if code != 0 or "shell_tool" not in known:
                raise AgentError("Codex did not list its tools, so they cannot be switched off. Update Codex and try again.")
            Codex._known = known
        return [f for f in self.OFF if f in Codex._known]

    def command(self, system, prompt, search, effort, aside):
        argv = [
            "codex",
            "exec",
            "--json",
            "--ephemeral",
            "--skip-git-repo-check",
            "-s",
            "read-only",
            "--ignore-user-config",
            "--ignore-rules",
        ]
        argv += ["-c", f"model_reasoning_effort={effort}", "-c", f"web_search={'live' if search else 'disabled'}"]
        for f in self._features():
            argv += ["--disable", f]
        return argv + (["-m", self.model] if self.model else []) + ["-"], f"{system}\n\n{prompt}"

    def parse(self, out):
        r = Reply("")
        for d in _lines(out):
            item = d.get("item") or {}
            kind = item.get("type")
            if d.get("type") in ("error", "turn.failed"):
                raise AgentError(f"Codex: {str(d.get('message') or d.get('error'))[:300]}")
            if kind == "agent_message" and d["type"] == "item.completed" and item.get("phase") != "commentary":
                r.text = item.get("text", "")
            elif kind and kind not in ("agent_message", "reasoning", "error", "todo_list"):
                r.tools.append(kind)
        return r


class Antigravity(Agent):
    key, label, binary = "agy", "Antigravity", "agy"
    install = {
        "sh": "curl -fsSL https://antigravity.google/cli/install.sh | bash",
        "powershell": "irm https://antigravity.google/cli/install.ps1 | iex",
    }
    sign_in = "agy login"
    search_tools = ("search_web",)
    long = False
    LIMIT = 110_000  # above this it hands the text over as a file, which the rules below then block
    RULES = {
        "toolPermission": "strict",
        "permissions": {
            "deny": [f"{x}(*)" for x in ("command", "read_file", "write_file", "read_url", "execute_url", "download_url", "mcp")]
        },
    }

    def command(self, system, prompt, search, effort, aside):
        text = f"{system}\n\n{prompt}"
        if len(text.encode()) > self.LIMIT:
            raise AgentError("This request is too long for Antigravity.")
        f = aside / "settings.json"
        f.write_text(json.dumps(self.RULES), encoding="utf-8")
        argv = [
            "agy",
            "--input-format",
            "stream-json",
            "--output-format",
            "stream-json",
            "--disable-slash-commands",
            "--effort",
            effort,
            "--settings",
            str(f),
        ]
        return argv + (["--model", self.model] if self.model else []), json.dumps({"event": "user", "message": {"content": text}}) + "\n"

    def parse(self, out):
        r = Reply("")
        for d in _lines(out):
            step = d.get("step_update") or {}
            if step.get("step_type") == "tool":
                r.tools.append(step.get("tool_name", "tool"))
            elif d.get("event") == "result":
                res = d["result"]
                if res.get("status") != "SUCCESS":
                    raise AgentError(f"Antigravity: {str(res.get('error') or res.get('status'))[:300]}")
                r.text = res.get("response") or ""
                r.tools += ["search_web"] if res.get("webSearches") else []
        return r


class Custom(Agent):
    """Any other agent: a command that reads the request on stdin and prints the reply."""

    key, checked, can_search = "custom", False, False

    def __init__(self, command: str, model: str | None = None) -> None:
        super().__init__(model)
        self.argv = shlex.split(command, posix=os.name != "nt")
        self.binary = self.argv[0]
        self.label = Path(self.binary).stem

    def command(self, system, prompt, search, effort, aside):
        return self.argv, f"{system}\n\n{prompt}"

    def parse(self, out):
        return Reply(out)


KNOWN: dict[str, type[Agent]] = {a.key: a for a in (Claude, Codex, Antigravity)}


def installed() -> list[Agent]:
    return [a for a in (k() for k in KNOWN.values()) if a.available()]


def pick(name: str | None, command: str | None = None, model: str | None = None) -> Agent | None:
    if command:
        return Custom(command, model)
    if name in KNOWN:
        return KNOWN[name](model)
    found = installed()
    if found:
        found[0].model = model
    return found[0] if found else None


def ask_json(agent: Agent, system: str, prompt: str, **kw: Any) -> dict[str, Any]:
    """Ask for one JSON object. Retries once, because agents sometimes add words around it."""
    for attempt in range(2):
        text = agent.ask(system, prompt, **kw).text
        a, b = text.find("{"), text.rfind("}")
        try:
            d = json.loads(text[a : b + 1])
            if isinstance(d, dict):
                return d
        except ValueError:
            pass
        if attempt == 0:
            prompt += "\n\nYour last reply was not valid JSON. Reply with the JSON object only."
    raise AgentError(f"{agent.label} did not return a usable answer.")


def timed(agent: Agent) -> float:
    """Seconds for a one-line reply. Used by the setup check."""
    t = time.monotonic()
    agent.ask("Reply with one word.", "Say ready.", timeout=90)
    return time.monotonic() - t

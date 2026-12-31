"""Runs solutions in a separate process with a time limit, and compares their answers.

Not a sandbox: it stops runaway code, it does not contain hostile code."""

from __future__ import annotations

import json
import math
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent / "runners"
WINDOWS = os.name == "nt"
KEEP_ENV = ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP", "TMPDIR", "JAVA_HOME", "LANG", "PATHEXT", "COMSPEC")
MIN_JAVA = 17


@dataclass
class Outcome:
    """`fatal` means nothing ran: a compile error, a missing class, or a missing tool."""

    results: list[dict[str, Any]] = field(default_factory=list)
    fatal: str | None = None
    timed_out: bool = False


def clean_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k.upper() in KEEP_ENV}
    return env | {"PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}


def stop_tree(p: subprocess.Popen[Any]) -> None:
    """Stop a process and what it started. The two systems need different methods."""
    try:
        if WINDOWS:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, check=False)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    if p.poll() is None:
        p.kill()


def run_process(
    argv: list[str],
    *,
    cwd: Path,
    timeout: float,
    env: dict[str, str] | None = None,
    stdin: str | None = None,
    cancel: threading.Event | None = None,
) -> tuple[int | None, str, str]:
    """(exit code or None on timeout or cancel, stdout, stderr). Output goes to files so a child that
    keeps a pipe open cannot block us."""
    kw: dict[str, Any] = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {"start_new_session": True}  # type: ignore[attr-defined]
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as inp:
        inp.write((stdin or "").encode("utf-8"))
        inp.seek(0)
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdin=inp, stdout=out, stderr=err, **kw)
        code: int | None
        try:
            if cancel is None:
                code = p.wait(timeout)
            else:
                end = time.monotonic() + timeout
                while (code := p.poll()) is None and time.monotonic() < end and not cancel.wait(0.05):
                    pass
        except subprocess.TimeoutExpired:
            code = None
        finally:
            stop_tree(p)
            p.wait()
        out.seek(0)
        err.seek(0)
        return code, out.read().decode("utf-8", "replace"), err.read().decode("utf-8", "replace")


def find_java() -> tuple[str, str] | None:
    """(javac, java) from JAVA_HOME or PATH, or None."""
    home = os.environ.get("JAVA_HOME")
    ext = ".exe" if WINDOWS else ""
    if home:
        c, j = Path(home, "bin", "javac" + ext), Path(home, "bin", "java" + ext)
        if c.exists() and j.exists():
            return str(c), str(j)
    c2, j2 = shutil.which("javac"), shutil.which("java")
    return (c2, j2) if c2 and j2 else None


def java_version() -> int | None:
    """The JDK's major version, or None if there is no working JDK (macOS ships a stub)."""
    tools = find_java()
    if not tools:
        return None
    code, out, err = run_process([tools[0], "-version"], cwd=Path(tempfile.gettempdir()), timeout=20)
    words = (out + err).split()
    if code != 0 or "javac" not in words:
        return None
    return int(words[words.index("javac") + 1].split(".")[0].split("-")[0])


def run_solution(lang: str, source: str, entry: dict[str, str], cases: list[dict[str, Any]], timeout: float) -> Outcome:
    """`entry` has `python` (function or class name), `java_class` and, for functions, `java_method`."""
    with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
        d = Path(tmp)
        job, res = d / "job.json", d / "results.jsonl"
        sent = [{k: c[k] for k in ("args", "init", "calls") if k in c} for c in cases]
        if lang == "python":
            job.write_text(json.dumps({"source": source, "entry": entry["python"], "cases": sent}), encoding="utf-8")
            argv = [sys.executable, "-I", str(HERE / "pyrun.py"), str(job), str(res)]
        else:
            tools = find_java()
            if not tools:
                return Outcome(fatal="Java is not installed. Run the setup check.")
            job.write_text(
                json.dumps({"java_class": entry["java_class"], "java_method": entry.get("java_method"), "cases": sent}), encoding="utf-8"
            )
            (d / f"{entry['java_class']}.java").write_text(source, encoding="utf-8")
            shutil.copy(HERE / "Runner.java", d)
            fast = "-J-XX:TieredStopAtLevel=1"
            for name in (f"{entry['java_class']}.java", "Runner.java"):
                code, out, err = run_process(
                    [tools[0], fast, "-encoding", "UTF-8", "-nowarn", "-cp", ".", "-d", ".", name], cwd=d, timeout=60, env=clean_env()
                )
                if code != 0:
                    return Outcome(fatal=(err or out or "javac did not finish")[:3000].strip())
            argv = [tools[1], "-Xss16m", "-Xmx1g", "-cp", ".", "Runner", str(job), str(res)]
        code, _, err = run_process(argv, cwd=d, timeout=timeout + 5, env=clean_env())
        lines = res.read_text(encoding="utf-8").splitlines() if res.exists() else []
        recs = []
        for line in lines:
            try:
                recs.append(json.loads(line))
            except ValueError:
                break
        if recs and "fatal" in recs[0]:
            return Outcome(fatal=recs[0]["fatal"])
        if code is None:
            return Outcome(recs, timed_out=True)
        if code != 0 and len(recs) < len(cases):
            return Outcome(recs, fatal=None if recs else (err[-1500:].strip() or f"exited with code {code}"))
        return Outcome(recs)


def same(a: Any, b: Any, tol: float = 0.0) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b or (tol > 0 and math.isclose(a, b, rel_tol=tol, abs_tol=tol))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    return type(a) is type(b) and a == b


@dataclass
class Judged:
    passed: int
    total: int
    cases: list[dict[str, Any]]
    fatal: str | None = None
    slow: bool = False

    @property
    def ok(self) -> bool:
        return self.fatal is None and self.passed == self.total and not self.slow


def judge(
    lang: str, source: str, entry: dict[str, str], cases: list[dict[str, Any]], *, tol: float = 0.0, limit_ms: float = 2000
) -> Judged:
    """Cases carry `expected`. A case marked `large` must also finish inside `limit_ms`."""
    budget = max(4.0, sum(limit_ms if c.get("large") else 50 for c in cases) / 1000 * 1.5)
    out = run_solution(lang, source, entry, cases, budget)
    if out.fatal:
        return Judged(0, len(cases), [], fatal=out.fatal)
    rows, passed, slow = [], 0, False
    for i, c in enumerate(cases):
        r: dict[str, Any] = (
            out.results[i] if i < len(out.results) else {"error": "Ran out of time." if out.timed_out else "Your program stopped early."}
        )
        good = "got" in r and same(r["got"], c["expected"], tol)
        late = bool(c.get("large")) and (r.get("ms", 0) > limit_ms or "got" not in r and out.timed_out)
        slow |= late
        passed += good and not late
        rows.append(
            {
                "ok": good and not late,
                "late": late,
                "large": bool(c.get("large")),
                "got": r.get("got"),
                "error": r.get("error"),
                "ms": round(r.get("ms", 0), 1),
                "stdout": r.get("stdout", ""),
                "expected": c["expected"],
                "case": c,
            }
        )
        if i >= len(out.results):
            break
    return Judged(passed, len(cases), rows, slow=slow)

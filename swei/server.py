"""The local web server. It accepts connections from this computer only, and only with the secret
that `start` put in the page's address."""

from __future__ import annotations

import hmac
import json
import mimetypes
import os
import random
import secrets
import socketserver
import threading
import time
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from . import __version__, agents, prepare, runner, store
from .problems import KINDS, LANGS, MANY, MINUTES, NEW, NO_CODE, ROUNDS, SHIPPED, TALKS, TOPICS, Problem, load_all
from .session import Refused, Session

STATIC = Path(__file__).parent / "static"
IDLE_EXIT = 2 * 3600
CHECKED_FOR = 1800
POLL = 20
CSP = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"


class App:
    def __init__(self, agent: agents.Agent | None) -> None:
        self.agent = agent
        self.key = secrets.token_urlsafe(24)
        self.once: set[str] = set()  # addresses that open the page one time
        self.session: Session | None = None
        self.reviewing: dict[str, Session] = {}  # left while their review was still being written
        self.jobs: dict[str, prepare.Job] = {}
        self.lock = threading.Lock()
        self.last_seen = time.time()
        self.stopping = threading.Event()
        self.question = ""
        self.answered: dict[str, float] = {}  # when each agent last passed the check
        v = runner.java_version()
        self.java = v if v and v >= runner.MIN_JAVA else None
        self.cpp = runner.find_cpp()
        threading.Thread(target=self._clock, daemon=True).start()

    def _clock(self) -> None:
        while True:
            time.sleep(1)
            s = self.session
            if s:
                try:
                    s.tick()
                except Exception as e:  # keep the clock alive
                    s.trouble = f"Clock: {type(e).__name__}: {e}"

    # Choosing problems ----------------------------------------------------------------------

    def problems(self) -> dict[str, Problem]:
        return {**load_all(SHIPPED), **prepare.library()}

    def choose(self, round_: str, lang: str, count: int, topic: str = "", exclude: tuple[str, ...] = ()) -> list[Problem]:
        """Unseen first, then the ones seen longest ago. Topics of past misses are preferred."""
        seen, weak = store.seen(), {t for m in store.due(round_) for t in m["topics"]}
        pool = [
            p
            for p in self.problems().values()
            if p.round == round_ and lang in p.langs and p.id not in exclude and not p.data.get("untested")
        ]
        if topic:
            pool = [p for p in pool if topic in p.topics]
        random.shuffle(pool)
        pool.sort(key=lambda p: (seen.get(p.id, 0), not weak & set(p.topics)))
        if round_ == "test" and count == 2 and not topic:  # one easier, one harder
            first = pool[:1]
            other = [p for p in pool[1:] if p.data.get("level") != first[0].data.get("level")] or pool[1:]
            pool = sorted(first + other[:1], key=lambda p: p.data.get("level", 1))
        return pool[:count]

    def mixed(self, lang: str, got: list[Problem]) -> list[Problem]:
        pool = self.choose("language", lang, 10**6, exclude=tuple(p.id for p in got))
        turns = [k for _ in range(2) for k in KINDS]
        for p in got:
            turns.remove(p.kind)
        for k in turns:
            got += [p for p in pool if p.kind == k and p not in got][:1]
        return got

    def spread(self, lang: str, got: list[Problem]) -> list[Problem]:
        """Questions for a discussion: unseen first, and about different subjects where there is a choice."""
        pool = self.choose("talk", lang, 10**6, exclude=tuple(p.id for p in got))
        new = self.choose("talk", lang, 10**6, exclude=(*store.seen(), *(p.id for p in got)))
        for some in (new, pool):
            for other in (True, False):
                for p in some:
                    if len(got) < TALKS and p not in got and not (other and p.topics[0] in {x.topics[0] for x in got}):
                        got.append(p)
        return got

    def has(self, lang: str) -> None:
        if lang == "java" and not self.java:
            raise Refused(f"Java {runner.MIN_JAVA} or newer is not installed. Install a JDK, or choose another language.")
        if lang == "cpp" and not self.cpp:
            raise Refused("No C++20 compiler was found. Install one, or choose another language.")

    def start(self, b: dict[str, Any]) -> dict[str, Any]:
        round_, lang = b.get("round"), b.get("language")
        if round_ not in ROUNDS or lang not in LANGS:
            raise Refused("Choose a round and a language.")
        if round_ not in NO_CODE:
            self.has(lang)
        if self.session and self.session.d["state"] == "live":
            raise Refused("An interview is already running.")
        need = {"test": 2, "language": 2 * len(KINDS), "talk": TALKS}.get(round_, 1)
        mine = [self.problems()[x] for x in b.get("problems", []) if x in self.problems()]
        if any(p.round != round_ for p in mine):
            raise Refused("That question belongs to another round.")
        if round_ == "language":  # two of each kind, taking turns
            got = self.mixed(lang, mine[:1])
        elif round_ == "talk":
            got = self.spread(lang, mine[:1])
        else:
            got = mine[:need]
        if len(got) < need:
            got += self.choose(round_, lang, need - len(got), "" if mine else str(b.get("topic") or ""), tuple(p.id for p in got))
        if len(got) < need and b.get("topic"):
            got += self.choose(round_, lang, need - len(got), "", tuple(p.id for p in got))
        if len(got) < need:
            raise Refused("There is no problem for this choice.")
        minutes = b.get("minutes")
        minutes = int(minutes) if isinstance(minutes, (int, float)) and 15 <= minutes <= 180 else MINUTES[round_]
        self._leave()
        self.session = Session.start(round_, lang, got, self.agent, minutes)
        return self._claimed(b.get("tab"))

    def _leave(self) -> None:
        """One review per session: whoever comes back finds the one already running."""
        for s in [self.session, *self.reviewing.values()]:
            if s:
                with s.lock:  # until everything about it has been saved
                    if s.d["state"] == "reviewing":
                        self.reviewing[s.d["id"]] = s
                    else:
                        self.reviewing.pop(s.d["id"], None)

    def open(self, sid: str, tab: str | None = None) -> dict[str, Any]:
        self._open(sid)
        return self._claimed(tab)

    def _claimed(self, tab: str | None) -> dict[str, Any]:
        """From here on only this tab can change the interview, starting from exactly what it is shown."""
        s = self.session
        assert s
        with s.lock:
            if tab:
                s.act({"type": "here", "tab": tab})
            return s.view()

    def _open(self, sid: str) -> None:
        """Reopen a finished session, or carry on with one that was cut off."""
        if self.session and self.session.d["id"] == sid:
            return
        if self.session and self.session.d["state"] == "live":
            raise Refused("An interview is already running.")
        self._leave()
        if sid in self.reviewing:
            self.session = self.reviewing[sid]
            self.session.agent = self.agent
            return
        d, known = store.session(sid), self.problems()
        if not d or any(p not in known for p in d["problems"]):
            raise Refused("That session is no longer available.")
        s = Session(d, [known[p] for p in d["problems"]], self.agent)
        if d["state"] == "reviewing":
            s.busy = "review"
            threading.Thread(target=s.debrief, daemon=True).start()
        self.session = s

    def check(self) -> dict[str, Any]:
        """Asks the agent for one word, because only a reply proves that it is signed in."""
        a = self.agent
        if a is None or time.time() - self.answered.get(a.key, 0) < CHECKED_FOR:
            return {"trouble": ""}
        try:
            agents.timed(a)
        except agents.AgentError as e:
            return {"trouble": str(e)}
        self.answered[a.key] = time.time()
        return {"trouble": ""}

    def use(self, agent: agents.Agent | None) -> None:
        self.agent = agent
        if self.session:  # a finished session can still get its review
            self.session.agent = agent

    def tries(self) -> dict[str, list[dict[str, Any]]]:
        """For each question, how its sessions ended, newest first, for the question bank."""
        out: dict[str, list[dict[str, Any]]] = {}
        for s in store.sessions():
            for i, p in enumerate(s["problems"]):
                if s["round"] in MANY and i not in s.get("opened", []):
                    continue
                said, good = _ended(s, p)
                lang = s["language"] if s["round"] not in NO_CODE else ""
                out.setdefault(p, []).append({"id": s["id"], "language": lang, "result": said, "good": good, "at": s["started"]})
        return out

    def home(self) -> dict[str, Any]:
        if self.agent is None:  # one may have been installed since
            self.use(agents.pick(None))
        all_ = self.problems().values()
        seen, tries = store.seen(), self.tries()

        def shown(p: Problem) -> dict[str, Any]:
            mine = tries.get(p.id, [])
            return p.public() | {"seen": p.id in seen, "last": mine[0] if mine else None, "tries": mine[:8]}

        recent = []
        for s in store.sessions()[:12]:
            rep = s.get("report") or {}
            passed = (
                f"{sum(f['ok'] for f in s['finals'])} of {len(s['finals'])} problems solved" if s["round"] == "test" and s["finals"] else ""
            )
            how = (
                "Unfinished"
                if s["state"] == "live"
                else passed or rep.get("verdict") or ("No verdict" if s["state"] == "done" else "Review not finished")
            )
            recent.append(
                {
                    "id": s["id"],
                    "round": ROUNDS[s["round"]],
                    "language": s["language"] if s["round"] not in NO_CODE else "",
                    "result": how,
                    "at": s["started"],
                }
            )
        live = self.session.d["id"] if self.session and self.session.d["state"] == "live" else None
        return {
            "version": __version__,
            "agent": self.agent
            and {"key": self.agent.key, "label": self.agent.label, "checked": self.agent.checked, "search": self.agent.can_search},
            "agents": [
                {
                    "key": a.key,
                    "label": a.label,
                    "there": a().available(),
                    "command": a.binary,
                    "install": a.install.get(agents.SHELL, ""),
                    "signIn": a.sign_in,
                }
                for a in agents.KNOWN.values()
            ],
            "java": bool(self.java),
            "cpp": bool(self.cpp),
            "rounds": [{"key": k, "name": v, "minutes": MINUTES[k]} for k, v in ROUNDS.items()],
            "topics": TOPICS,
            "settings": store.settings(),
            "problems": [shown(p) for p in all_ if not p.data.get("untested")],
            "unseen": {r: sum(p.round == r and p.id not in seen for p in all_) for r in ROUNDS},
            "due": [
                {"id": m["id"], "topic": m["topic"], "round": m["round"], "roundName": ROUNDS[m["round"]], "at": m["at"]}
                for m in sorted(store.due(), key=lambda m: m["session"], reverse=True)  # each review puts the most useful first
            ],
            "recent": recent,
            "library": [
                {**shown(p), "tested": not p.data.get("untested"), "source": p.data.get("source")} for p in prepare.library().values()
            ],
            "live": live,
            "reviewing": self.session.d["id"] if self.session and self.session.d["state"] == "reviewing" else None,
            "question": self.question,
            "job": j.view() if (j := self._running()) else None,
            "folder": str(store.home()),
        }

    def busy(self) -> bool:
        """Whether stopping now would cut something off."""
        states = {s.d["state"] for s in [self.session, *self.reviewing.values()] if s}
        return bool(states & {"live", "reviewing"}) or self._running() is not None

    def _running(self) -> prepare.Job | None:
        return next((j for j in self.jobs.values() if j.state == "running" and not j.cancel.is_set()), None)

    # Preparing and searching ----------------------------------------------------------------

    def job(self, b: dict[str, Any]) -> dict[str, Any]:
        if self.agent is None:
            raise Refused("This needs a signed-in agent.")
        if self._running():
            raise Refused("Something is already being prepared. Stop it or wait for it to finish.")
        kind = b.get("kind")
        if kind == "search":
            if not self.agent.can_search:
                raise Refused(f"{self.agent.label} cannot be limited to web search, so searching is off. You can still paste a question.")
            if not str(b.get("company") or "").strip() and not str(b.get("topic") or "").strip():
                raise Refused("Enter a company, a topic, or both.")
            j = prepare.Job("search")
            work = partial(prepare.search, j, self.agent, company=str(b.get("company") or ""), topic=str(b.get("topic") or ""))
        else:
            round_, lang, wording, source = b.get("round"), b.get("language"), str(b.get("text") or "").strip()[: prepare.LONGEST], None
            if kind == "found":
                src = self.jobs.get(str(b.get("search")))
                found = src.result.get("_found", []) if src else []
                if not isinstance(b.get("index"), int) or not 0 <= b["index"] < len(found):
                    raise Refused("Search again. Those results are no longer available.")
                q = found[b["index"]]
                round_, wording, source = q["round"], q["_wording"], q["source"]
            if round_ == "assist" and not self.agent.long:
                raise Refused(
                    f"{self.agent.label} cannot take in enough text to write a small codebase. Use another agent for this, or a built-in problem."
                )
            if round_ not in NEW or lang not in LANGS or kind not in ("generate", "paste", "found"):
                raise Refused("Choose a round and a language.")
            if round_ != "design":
                self.has(lang)
                if not self.java and not self.cpp:
                    raise Refused("A new problem is tested in two languages. Install a JDK or a C++ compiler first.")
            if kind != "generate" and len(wording) < 30:
                raise Refused("Paste the whole question first.")
            j = prepare.Job(kind)
            kw = {
                "round_": round_,
                "lang": lang,
                "partner": lang if lang != "python" else "java" if self.java else "cpp",
                "topic": str(b.get("topic") or "")[:200],
                "wording": wording,
                "vary": bool(b.get("vary")),
                "level": 2 if b.get("level") == 2 else 1,
                "source": source,
            }
            work = partial(prepare.make, j, self.agent, origin={"generate": "generated", "paste": "pasted", "found": "found"}[kind], **kw)

        def run() -> None:
            try:
                work()
            except Exception as e:
                j.finish("failed", f"It stopped unexpectedly: {type(e).__name__}")

        j.language = b.get("language") if b.get("language") in LANGS else ""
        self.jobs[j.id] = j
        threading.Thread(target=run, daemon=True).start()
        return j.view()

    # Requests -------------------------------------------------------------------------------

    def get(self, path: str, q: dict[str, str]) -> Any:
        if path == "/api/home":
            return self.home()
        if path == "/api/session":
            if not self.session:
                return None
            if q.get("since"):
                self.session.wait(int(q["since"]), POLL)
            return self.session.view()
        if path == "/api/answers":
            if not self.session:
                raise Refused("There is no session.")
            return self.session.answers()
        if path == "/api/tests":
            if not self.session or not q.get("n", "").isdigit() or q.get("id") != self.session.d["id"]:  # another tab opened another one
                raise Refused("There is no session.")
            return self.session.tests(int(q["n"]))
        if path == "/api/job":
            j = self.jobs.get(q.get("id", ""))
            if not j:
                raise Refused("That is no longer available.")
            with j.changed:
                if q.get("since") and j.version == int(q["since"]):
                    j.changed.wait(POLL)
            return j.view()
        if path == "/api/ping":
            return {"ok": True}
        raise KeyError(path)

    def post(self, path: str, b: dict[str, Any]) -> Any:
        if path == "/api/start":
            with self.lock:
                return self.start(b)
        if path == "/api/open":
            with self.lock:
                return self.open(str(b.get("id")), b.get("tab"))
        if path == "/api/act":
            if not self.session or b.get("session") not in (None, self.session.d["id"]):
                raise Refused("That interview is not open here any more.")
            self.session.act(b)
            return {"ok": True, "version": self.session.version}
        if path == "/api/job":
            with self.lock:
                return self.job(b)
        if path == "/api/job/stop":
            j = self.jobs.get(str(b.get("id")))
            if j:
                j.cancel.set()
            return {"ok": True}
        if path == "/api/check":
            return self.check()
        if path == "/api/settings":
            known = {"theme": ("", "light", "dark"), "language": LANGS}
            store.set_settings(**{k: b[k] for k in known if b.get(k) in known[k]})
            return {"ok": True}
        if path == "/api/settle":
            store.settle(str(b.get("id")))
            return self.home()
        if path == "/api/once":
            token = "once." + secrets.token_urlsafe(24)
            self.once.add(token)
            return {"once": token}
        if path == "/api/quit":
            with self.lock:
                if b.get("idle") and self.busy():
                    return {"ok": False}
            threading.Timer(0.5, self.stopping.set).start()  # after this answer has been sent
            return {"ok": True}
        if path == "/api/agent":
            if self.session and self.session.d["state"] == "live":
                raise Refused("Finish the interview first.")
            if b.get("key") in agents.KNOWN:
                self.use(agents.pick(b["key"]))
            return self.home()
        if path == "/api/question":  # from the chat with the agent that opened the page
            self.question = str(b.get("text") or "").strip()[: prepare.LONGEST]
            return {"live": bool(self.session and self.session.d["state"] == "live")}
        raise KeyError(path)


def _ended(s: dict[str, Any], problem: str) -> tuple[str, bool | None]:
    """What to say about one question of a session, and whether that is good. A verdict stands for a session with one question."""
    if s["state"] != "done":
        return ("Unfinished" if s["state"] == "live" else "Review not finished"), None
    rep = s.get("report") or {}
    if s["round"] in ("test", *MANY):
        mine = next((f for f in s["finals"] if f["problem"] == problem), None)
        if mine is None or mine.get("untested") or mine.get("trouble"):
            return "Not tested", None
        if mine.get("kind") == "explain":
            points = [c["seen"] for c in rep.get("checklist", []) if c.get("of") == problem]
            if rep.get("judged") is False or not points:
                return "Done", None
            had = sum({"yes": 1.0, "partly": 0.5}.get(x, 0.0) for x in points)
            return f"{had:g} of {len(points)} points", had / len(points) >= 0.6
        return ("Solved" if mine["ok"] else "Not solved"), bool(mine["ok"])
    said = rep.get("verdict")
    return said or "No verdict", said in ("Yes", "Lean yes") if said else None


def whole(x: Any) -> Any:
    """The same data without halves of characters, which JSON allows and files do not."""
    if isinstance(x, str):
        return x.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "replace")
    if isinstance(x, dict):
        return {whole(k): whole(v) for k, v in x.items()}
    return [whole(v) for v in x] if isinstance(x, list) else x


class Handler(BaseHTTPRequestHandler):
    app: App
    protocol_version = "HTTP/1.1"

    def log_message(self, *a: Any) -> None:
        pass

    def _send(self, code: int, body: bytes, kind: str) -> None:
        self.send_response(code)
        for k, v in {
            "Content-Type": kind,
            "Content-Length": str(len(body)),
            "Cache-Control": "no-store",
            "Content-Security-Policy": CSP,
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "Cross-Origin-Resource-Policy": "same-origin",
        }.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, data: Any, code: int = 200) -> None:
        self._send(code, json.dumps(data, ensure_ascii=False).encode(errors="replace"), "application/json; charset=utf-8")

    def _allowed(self, api: bool) -> bool:
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        if self.headers.get("Host") not in hosts or origin is not None and origin not in {f"http://{h}" for h in hosts}:
            return False
        return not api or hmac.compare_digest((self.headers.get("X-Swei-Key") or "").encode(), self.app.key.encode())

    def _handle(self, body: dict[str, Any] | None) -> None:
        u = urlparse(self.path)
        api = u.path.startswith("/api/")
        if u.path == "/api/enter" and body is not None and self._allowed(False):
            known = body.get("once") in self.app.once
            self.app.once.discard(str(body.get("once")))
            self._json({"key": self.app.key} if known else {"error": "This address has been used."}, 200 if known else 403)
            return
        if not self._allowed(api):
            self._json({"error": "Not allowed. Open the page with the address from the start command."}, 403)
            return
        if api:
            self.app.last_seen = time.time()
            try:
                q = {k: v[0] for k, v in parse_qs(u.query).items()}
                self._json(self.app.get(u.path, q) if body is None else self.app.post(u.path, body))
            except Refused as e:
                self._json({"error": str(e)}, 409)
            except KeyError:
                self._json({"error": "Not found."}, 404)
            except (ValueError, TypeError) as e:
                self._json({"error": f"Bad request: {e}"}, 400)
            return
        name = "index.html" if u.path == "/" else u.path.lstrip("/")
        f = (STATIC / name).resolve()
        if STATIC.resolve() not in f.parents or not f.is_file():
            self._json({"error": "Not found."}, 404)
            return
        # Windows can map .js to text/plain in its registry, and the browser would then refuse it.
        kind = {".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".woff2": "font/woff2"}.get(
            f.suffix
        ) or mimetypes.guess_type(f.name)[0]
        body = f.read_bytes()
        if name == "index.html" and (theme := store.settings().get("theme")):  # before anything is painted
            body = body.replace(b"<html ", f'<html data-theme="{theme}" '.encode(), 1)
        self._send(200, body, (kind or "application/octet-stream") + ("; charset=utf-8" if (kind or "").startswith("text/") else ""))

    def do_GET(self) -> None:
        self._guard(lambda: self._handle(None))

    def do_POST(self) -> None:
        def go() -> None:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 2_000_000 or not (self.headers.get("Content-Type") or "").startswith("application/json"):
                self.close_connection = True
                self._json({"error": "Bad request."}, 400)
                return
            try:
                data = whole(json.loads(self.rfile.read(n) or b"{}"))
            except (ValueError, RecursionError):
                data = None
            if not isinstance(data, dict):
                self._json({"error": "Bad request."}, 400)
                return
            self._handle(data)

        self._guard(go)

    def _guard(self, fn: Any) -> None:
        try:
            fn()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # elsewhere it only means: right after a stop. On Windows it would share the port.

    def server_bind(self) -> None:
        # Not HTTPServer's own: it looks up this computer's name, which can take long, and macOS then asks about the local network.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "127.0.0.1", self.server_address[1]


def serve(app: App, port: int = 0) -> Server:
    """A running server on this computer only. Port 0 lets the system choose."""
    handler = type("BoundHandler", (Handler,), {"app": app})
    server = Server(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server

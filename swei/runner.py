"""Runs solutions in a separate process with a time limit, and compares their answers.

Not a sandbox: it stops runaway code, it does not contain hostile code."""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

HERE = Path(__file__).parent / "runners"
WINDOWS = os.name == "nt"
KEEP_ENV = ("PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP", "TMPDIR", "JAVA_HOME", "LANG", "PATHEXT", "COMSPEC")
MIN_JAVA = 17
MOST_OUTPUT = 100_000_000  # bytes a program may write before it is stopped
TOO_MUCH = "It wrote too much output, so it was stopped."
NO_TIME = "Ran out of time."

_active: dict[int, Any] = {}  # what is running now, so that nothing outlives this program
_active_lock = threading.Lock()
_closing = False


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
            if p.poll() is None:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, check=False)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    if p.poll() is None:
        p.kill()


def _capped(argv: list[str], timeout: float) -> list[str]:
    """The same command with a limit on its processor time, far above what it may use. An endless loop then ends
    by itself, even if this program was killed and can no longer stop it. Windows has `_job` for that."""
    return argv if WINDOWS else ["/bin/sh", "-c", f'ulimit -t {int(timeout) * 8 + 30}; exec "$@"', "sh", *argv]


def _job(p: subprocess.Popen[Any]) -> Any:
    """Windows only: puts a process that has not started yet into a job, then lets it run. Closing the job ends
    everything the process started, even after the process itself has gone."""
    if not WINDOWS:
        return None
    import ctypes
    from ctypes import wintypes as w

    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64 * 2), ("flags", w.DWORD), ("b", ctypes.c_size_t * 2), ("c", w.DWORD), ("d", ctypes.c_size_t), ("e", w.DWORD * 2)]  # fmt: skip

    class Limits(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]

    k = ctypes.WinDLL("kernel32", use_last_error=True)  # type: ignore[attr-defined]
    k.CreateJobObjectW.restype = w.HANDLE
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.CloseHandle.argtypes = [w.HANDLE]
    job = k.CreateJobObjectW(None, None)
    limits = Limits()
    limits.basic.flags = 0x2000  # kill on close
    handle = int(p._handle)  # type: ignore[attr-defined]
    ready = (
        job and k.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits)) and k.AssignProcessToJobObject(job, handle)
    )
    resume = ctypes.WinDLL("ntdll").NtResumeProcess  # type: ignore[attr-defined]
    resume.argtypes = [w.HANDLE]
    if not ready or resume(handle) != 0:
        why = ctypes.get_last_error()  # type: ignore[attr-defined]
        p.kill()
        if job:
            k.CloseHandle(job)
        raise OSError(f"Windows could not keep the program contained (error {why}).")
    return lambda: k.CloseHandle(job)


def stop_all() -> None:
    """For the end of the program: stops what is running and lets nothing new start."""
    global _closing
    with _active_lock:
        _closing = True
        running = list(_active.values())
    for p in running:
        stop_tree(p)


def _written(cwd: Path, *files: Any) -> int:
    total = sum(os.fstat(f.fileno()).st_size for f in files)
    if cwd == Path(tempfile.gettempdir()):  # shared with every other program
        return total
    try:
        with os.scandir(cwd) as found:
            for f in found:
                total += f.stat(follow_symlinks=False).st_size
    except OSError:  # a file went away while we looked
        pass
    return total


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
    kw: dict[str, Any] = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | 0x4} if WINDOWS else {"start_new_session": True}  # type: ignore[attr-defined]
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as inp:
        inp.write((stdin or "").encode("utf-8"))
        inp.seek(0)
        with _active_lock:
            if _closing:
                raise OSError("The program is stopping.")
            p = subprocess.Popen(argv, cwd=cwd, env=env, stdin=inp, stdout=out, stderr=err, **kw)
            _active[p.pid] = p
        code: int | None = None
        flood = False
        close = None
        try:
            close = _job(p)
            end = time.monotonic() + timeout
            while code is None and not flood and not (cancel and cancel.is_set()) and (left := end - time.monotonic()) > 0:
                try:
                    code = p.wait(min(0.1, left))
                except subprocess.TimeoutExpired:
                    flood = _written(cwd, out, err) > MOST_OUTPUT
        finally:
            stop_tree(p)
            if close:
                close()
            p.wait()
            with _active_lock:
                _active.pop(p.pid, None)
        if flood or _written(cwd, out, err) > MOST_OUTPUT:
            return None, "", TOO_MUCH
        out.seek(0)
        err.seek(0)
        return code, out.read(MOST_OUTPUT).decode("utf-8", "replace"), err.read(MOST_OUTPUT).decode("utf-8", "replace")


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


CPP_FLAGS = ["-std=c++20", "-O2", "-w", "-D_GLIBCXX_ASSERTIONS", "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_FAST"]


@lru_cache
def find_cpp() -> tuple[str, str] | None:
    """(compiler, its name and version) for a compiler that really builds C++20, or None."""
    if sys.platform == "darwin" and subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True, check=False).returncode:
        return None  # Apple's stub would open an install window instead of compiling
    for name in ("clang++", "g++", "c++") if sys.platform == "darwin" else ("g++", "clang++", "c++"):
        path = shutil.which(name)
        if not path:
            continue
        with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
            d = Path(tmp)
            (d / "t.cpp").write_text("#include <concepts>\n#include <span>\nint main() { return std::same_as<int, int> ? 0 : 1; }\n")
            code, _, _ = run_process([path, *CPP_FLAGS, "t.cpp", "-o", "t.exe"], cwd=d, timeout=60, env=clean_env())
            if code != 0 or run_process([str(d / "t.exe")], cwd=d, timeout=20, env=clean_env())[0] != 0:
                continue
        _, out, _ = run_process([path, "--version"], cwd=Path(tempfile.gettempdir()), timeout=20)
        return path, out.splitlines()[0].strip() if out.strip() else name
    return None


def _cpp_main(entry: dict[str, str], include: str, cases: list[dict[str, Any]]) -> str:
    """The program around a solution. It names the methods the cases call, and C++ works out their types."""
    head = f'#include "runner.h"\n#include "{include}"\n'
    name = entry.get("java_method") or entry["java_class"]
    if entry.get("java_method"):
        body = f'return {{swei::wire(&{name}, *c.get("args"), "{name}")}};'
    else:
        methods = sorted({m for c in cases for m, _ in c["calls"]})
        sizes = sorted({len(c["init"]) for c in cases})
        if not all(re.fullmatch(r"[A-Za-z]\w*", m) for m in methods):
            raise ValueError("A test case names an odd method.")
        # A template, so that a missing method is a message and not a page of compiler errors.
        head += "".join(
            f'template <class T> swei::Call call_{m}(T& t, const swei::Json& a) {{\n    if constexpr (requires {{ &T::{m}; }}) return swei::wire(t, &T::{m}, a, "{m}");\n'
            f'    else throw std::invalid_argument("your class must define one public {m}");\n}}\n'
            for m in methods
        )
        head += "static std::shared_ptr<void> kept;\n"
        make = "".join(f"if (init.a.size() == {n}) made = swei::make<{name}, {n}>(init);\n    " for n in sizes)
        pick = " else ".join(f'if (m == "{m}") calls.push_back(call_{m}(t, q.a[1]));' for m in methods)
        body = f"""const swei::Json& init = *c.get("init");
    std::shared_ptr<{name}> made;
    {make}kept = made;
    {name}& t = *made;
    std::vector<swei::Call> calls;
    for (const swei::Json& q : c.get("calls")->a) {{
        const std::string& m = q.a[0].s;
        {pick}
    }}
    return calls;"""
    return f"{head}static std::vector<swei::Call> prepare(const swei::Json& c) {{\n    {body}\n}}\nint main(int argc, char** argv) {{ return swei::run(argc, argv, prepare); }}\n"


def _own_errors(said: str) -> str:
    """Leaves out what the compiler says about the program we put around the solution."""
    lines = said.splitlines()
    at = next((i for i, x in enumerate(lines) if x.startswith("main.cpp:")), len(lines))
    own = [x for x in lines[:at] if not x.startswith("In file included from")]
    if any("error" in x for x in own):
        return "\n".join(own)
    lost = re.search(r"main\.cpp:\d+:\d+: error: (?:‘|'|use of undeclared identifier ')(?:struct )?(\w+)", said)
    return f"Your code must define {lost.group(1)}, exactly as in the signature." if lost else said


@lru_cache(maxsize=24)
def _build(lang: str, files: tuple[tuple[str, str], ...]) -> tuple[tempfile.TemporaryDirectory[str], str | None]:
    """Compiles a Java or C++ program once. The same text is run many times while a problem is checked."""
    tmp = tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True)
    d = Path(tmp.name)
    for name, text in files:
        (d / name).write_text(text, encoding="utf-8")
    if lang == "java":
        tools = find_java()
        assert tools
        shutil.copy(HERE / "Runner.java", d)
        base = [tools[0], "-J-XX:TieredStopAtLevel=1", "-encoding", "UTF-8", "-nowarn", "-cp", ".", "-d", "."]
        steps = [[*base, *sorted(n for n, _ in files)], [*base, "Runner.java"]]
    else:
        cpp = find_cpp()
        assert cpp
        shutil.copy(HERE / "runner.h", d)
        units = sorted(n for n, _ in files if n.endswith(".cpp") and n != "solution.cpp")
        windows = ["-static", "-Wl,--stack,16777216"] if WINDOWS else []
        steps = [
            [
                cpp[0],
                *CPP_FLAGS,
                "-fdiagnostics-color=never",
                "-fmax-errors=5" if "clang" not in cpp[1] else "-ferror-limit=5",
                *units,
                *windows,
                "-o",
                "main.exe",
            ]
        ]
    for argv in steps:
        code, out, err = run_process(argv, cwd=d, timeout=90, env=clean_env())
        if code != 0:
            said = (err or out or "The compiler did not finish.").strip()
            return tmp, (_own_errors(said) if lang == "cpp" else said)[:3000]
    return tmp, None


def run_program(lang: str, source: str, *, start: bool = True, timeout: float = 10) -> tuple[str, str | None]:
    """(what a whole program prints, why it did not finish). With `start` off it is only compiled."""
    with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
        d = Path(tmp)
        if lang == "python":
            (d / "program.py").write_text(source, encoding="utf-8")
            try:
                compile(source, "program.py", "exec")
            except SyntaxError as e:
                return "", str(e)
            argv = [sys.executable, "-I", "program.py"]
        else:
            tools = find_java() if lang == "java" else find_cpp()
            if not tools:
                return "", f"{'Java' if lang == 'java' else 'A C++ compiler'} is not installed. Run the setup check."
            name = "program.cpp"
            if lang == "java":
                found = re.search(r"^public (?:\w+ )*?(?:class|record|interface|enum) (\w+)", source, re.M)
                name = f"{found.group(1) if found else 'Program'}.java"
            elif not re.search(r"\bint main\s*\(", source):
                source += "\nint main() {}\n"
            built, wrong = _build(lang, ((name, source),))
            if wrong:
                return "", wrong
            argv = [tools[1], "-cp", built.name, "Program"] if lang == "java" else [str(Path(built.name) / "main.exe")]
        if not start:
            return "", None
        code, out, err = run_process(_capped(argv, timeout), cwd=d, timeout=timeout, env=clean_env())
        return out.replace("\r\n", "\n"), None if code == 0 else "It ran out of time." if code is None else err[
            -1500:
        ].strip() or f"Exit code {code}."


def _write_files(files: dict[str, str], folder: Path) -> None:
    folder.mkdir(exist_ok=True)
    for name, text in files.items():
        _usable(name)
        (folder / name).write_text(text, encoding="utf-8")


OURS = ("Runner.java", "runner.h", "main.cpp")  # our own files beside a solution


def usable(name: str) -> bool:
    """A file name that works on every system and cannot replace a file of ours."""
    return (
        re.fullmatch(r"[A-Za-z]\w*\.(py|java|h|cpp)", name, re.A) is not None
        and name.lower() not in {x.lower() for x in OURS}
        and not re.match(r"(con|prn|aux|nul|com\d|lpt\d)\.", name, re.I)
    )


def _usable(name: str) -> None:
    if not usable(name):
        raise ValueError(f"{name} is not a usable file name.")


def run_solution(lang: str, source: str | dict[str, str], entry: dict[str, str], cases: list[dict[str, Any]], timeout: float) -> Outcome:
    """`entry` has `python` (function or class name), `java_class` and, for functions, `java_method`.
    A source with several files is a dict of file name to text, and `entry` then names the `python_file`."""
    with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
        d = Path(tmp)
        job, res = d / "job.json", d / "results.jsonl"
        sent = [{k: c[k] for k in ("args", "init", "calls") if k in c} for c in cases]
        if lang == "python":
            what: dict[str, Any] = {"source": source}
            if isinstance(source, dict):
                _write_files(source, d / "repo")
                what = {"repo": str(d / "repo"), "module": Path(entry["python_file"]).stem}
            job.write_text(json.dumps({**what, "entry": entry["python"], "cases": sent}), encoding="utf-8")
            argv = [sys.executable, "-I", str(HERE / "pyrun.py"), str(job), str(res)]
        else:
            tools = find_java() if lang == "java" else find_cpp()
            if not tools:
                return Outcome(fatal=f"{'Java' if lang == 'java' else 'A C++ compiler'} is not installed. Run the setup check.")
            many = isinstance(source, dict)
            files = (
                dict(source) if isinstance(source, dict) else {f"{entry['java_class']}.java" if lang == "java" else "solution.cpp": source}
            )
            for name in files:
                _usable(name)
            if lang == "cpp":
                files["main.cpp"] = _cpp_main(entry, entry["cpp_file"] if many else "solution.cpp", sent)
            job.write_text(
                json.dumps({"java_class": entry["java_class"], "java_method": entry.get("java_method"), "cases": sent}), encoding="utf-8"
            )
            built, wrong = _build(lang, tuple(sorted(files.items())))
            if wrong:
                return Outcome(fatal=wrong)
            argv = (
                [tools[1], "-Xss16m", "-Xmx1g", "-cp", built.name, "Runner", str(job), str(res)]
                if lang == "java"
                else [str(Path(built.name) / "main.exe"), str(job), str(res)]
            )
        code, _, err = run_process(_capped(argv, timeout), cwd=d, timeout=timeout + 5, env=clean_env())
        # Printed text may hold other line separators, so only a real newline ends a record.
        lines = [] if err == TOO_MUCH or not res.exists() else res.read_text(encoding="utf-8", errors="replace").split("\n")
        recs = []
        for line in filter(None, lines):
            try:
                recs.append(json.loads(line))
            except RecursionError:
                recs.append({"error": "Your answer is nested too deeply."})
            except ValueError:
                break
        if recs and "fatal" in recs[0]:
            return Outcome(fatal=recs[0]["fatal"])
        if err == TOO_MUCH:
            return Outcome([{"error": TOO_MUCH}])
        if code is None:
            return Outcome(recs, timed_out=True)
        if code != 0 and len(recs) < len(cases):
            said = _crash(code, err) if lang == "cpp" else err[-1500:].strip()
            if lang == "cpp":
                return Outcome([*recs, {"error": said}])
            return Outcome(recs, fatal=None if recs else (said or f"Your program stopped early, with exit code {code}."))
        return Outcome(recs)


def _crash(code: int, err: str) -> str:
    """C++ has no stack trace, so say what the system reported."""
    why = {
        -11: "bad memory access",
        -10: "bad memory access",
        0xC0000005: "bad memory access",
        0xC00000FD: "it ran out of stack",
        -8: "a division by zero",
        0xC0000094: "a division by zero",
    }
    note = re.search(r"Assertion '(.+?)' failed|assertion (.+?) failed", err)
    more = (
        f" A standard library check failed: {(note.group(1) or note.group(2))[:200]}."
        if note
        else f" {err.strip()[-300:]}"
        if err.strip()
        else ""
    )
    return f"Your program crashed: {why.get(code, f'exit code {code}')}.{more}"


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
    lang: str, source: str | dict[str, str], entry: dict[str, str], cases: list[dict[str, Any]], *, tol: float = 0.0, limit_ms: float = 2000
) -> Judged:
    """Cases carry `expected`. A case marked `large` must also finish inside `limit_ms`."""
    budget = max(4.0, sum(limit_ms if c.get("large") else 50 for c in cases) / 1000 * 1.5)
    out = run_solution(lang, source, entry, cases, budget)
    if out.fatal:
        return Judged(0, len(cases), [], fatal=out.fatal)
    rows, passed, slow = [], 0, False
    for i, c in enumerate(cases):
        r: dict[str, Any] = (
            out.results[i] if i < len(out.results) else {"error": NO_TIME if out.timed_out else "Your program stopped early."}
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

"""Runs one Python solution against cases in its own process: pyrun.py job.json results.jsonl

One JSON line is written per case, so a hang still shows which cases finished."""

import contextlib
import importlib
import io
import json
import os
import sys
import time
import traceback
import types


class Printed(io.StringIO):
    """Keeps the start of what a solution prints, however much that is."""

    def write(self, s):
        if self.tell() < 2000:
            super().write(s[:2000])
        return len(s)


def plain(x):
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, (set, frozenset)):
        raise TypeError("Your answer has a set in it, which has no order. Return a list.")
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, float) and (x != x or x in (float("inf"), float("-inf"))):
        return repr(x)
    if x is None or isinstance(x, (bool, int, float, str)):
        return x
    return repr(x)


def call(ns, entry, case):
    if "args" in case:
        return plain(ns[entry](*case["args"]))
    obj = ns[entry](*case["init"])
    return [plain(getattr(obj, name)(*args)) for name, args in case["calls"]]


REPO = ""


def describe(exc):
    where = ""
    for f in traceback.extract_tb(exc.__traceback__):
        if f.filename == "solution.py":
            where = f" (line {f.lineno})"
        elif REPO and f.filename.startswith(REPO):
            where = f" ({os.path.basename(f.filename)}, line {f.lineno})"
    return f"{type(exc).__name__}: {exc}{where}"


def main():
    global REPO
    with open(sys.argv[1], encoding="utf-8") as f:
        job = json.load(f)
    with open(sys.argv[2], "w", encoding="utf-8") as out:

        def emit(rec):
            out.write(json.dumps(rec) + "\n")
            out.flush()

        module = sys.modules["solution"] = types.ModuleType("solution")  # dataclasses look their module up
        ns = vars(module)
        try:
            with contextlib.redirect_stdout(Printed()):
                if "repo" in job:
                    REPO = job["repo"]
                    sys.path.insert(0, REPO)
                    ns = vars(importlib.import_module(job["module"]))
                else:
                    exec(compile(job["source"], "solution.py", "exec"), ns)
        except SyntaxError as e:
            name = f"{os.path.basename(e.filename)}, " if REPO and e.filename else ""
            return emit({"fatal": f"{type(e).__name__}: {e.msg} ({name}line {e.lineno})"})
        except Exception as e:
            return emit({"fatal": describe(e)})
        if job["entry"] not in ns:
            return emit({"fatal": f"Your file must define {job['entry']}."})
        for case in job["cases"]:
            buf, rec = Printed(), {}
            t0 = time.perf_counter()
            try:
                with contextlib.redirect_stdout(buf):
                    got = call(ns, job["entry"], case)
                rec["ms"] = (time.perf_counter() - t0) * 1000
                rec["got"] = got
            except Exception as e:
                rec["ms"] = (time.perf_counter() - t0) * 1000
                rec["error"] = describe(e)
            rec["stdout"] = buf.getvalue()[:2000]
            emit(rec)


main()

"""Builds the Mac app and uses it: python tests/mac_app.py [screenshot folder]

It changes the shell settings and the installed app of whoever runs it, so it runs only on a test machine (CI=true)."""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
if sys.platform != "darwin" or not os.environ.get("CI"):
    sys.exit("Only for a Mac test machine.")

from swei import cli, macapp, store  # noqa: E402

shots = Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()).resolve()
shots.mkdir(parents=True, exist_ok=True)
tmp = Path(tempfile.mkdtemp(prefix="swei-app-")).resolve()
RUN = [sys.executable, str(HERE.parent / "run.py")]


def sh(*cmd, **kw):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **{"timeout": 400, **kw})
    print("$", *cmd, "\n" + p.stdout + p.stderr, flush=True)
    return p


def until(what, fn, seconds=90):
    end = time.time() + seconds
    while time.time() < end:
        if fn():
            print("ok  ", what, flush=True)
            return
        time.sleep(0.3)
    sh("screencapture", "-x", shots / "failed-screen.png")
    raise SystemExit(f"FAIL {what}")


# An agent that only the user's own shell settings lead to, and settings that print and leave something running.
(tmp / "bin").mkdir()
said = json.dumps({"type": "result", "result": "What will you keep?"})
(tmp / "bin" / "claude").write_text(f"#!/bin/sh\ncat > /dev/null\necho '{said}'\n")
(tmp / "bin" / "claude").chmod(0o755)
settings = f'echo welcome\n(sleep 600 &)\nexport PATH="{tmp}/bin:{Path(sys.executable).parent}:$PATH"\n'
for name in (".zshrc", ".bash_profile"):
    with open(Path.home() / name, "a") as f:
        f.write("\n" + settings)
for name in ("QuoteSubstitution", "DashSubstitution", "PeriodSubstitution"):
    sh("defaults", "write", "-g", f"NSAutomatic{name}Enabled", "-bool", "true")

test = macapp.build(tmp / "Test.app", ["-D", "TESTING", str(HERE / "app_test.swift")])
running = subprocess.Popen(["open", "-n", "-W", "-a", str(test), "--env", f"SWEI_TEST_OUT={shots}"])
time.sleep(8)
front = f'tell application "System Events" to set frontmost of (first process whose name is "{macapp.NAME}") to true'
sh("osascript", "-e", front, timeout=60)
who = 'tell application "System Events" to get name of first process whose frontmost is true'
sh("osascript", "-e", who, timeout=60)
sh("screencapture", "-x", shots / "test-screen.png")
running.wait(timeout=500)
log = (shots / "log.txt").read_text() if (shots / "log.txt").exists() else "The app wrote nothing."
print(log, flush=True)
assert log.endswith("done") and "FAIL" not in log
code = "".join(t for s in store.sessions() for t in s["code"].values())
assert "# the last words" in code and code.count("x" * 70_000) == 1, f"Lost on closing: {code[:300]!r}"
print("ok   the last words are saved on closing")
assert cli._running(), "Closing the app stopped an interview."
print("ok   an interview goes on when the app is closed")
cli.main(["stop"])

# The real one, as a user gets it.
p = sh(sys.executable, HERE.parent / "install.py", "--app")
app = macapp.built()
assert app and "ok   Mac app" in p.stdout, "It was not installed."
assert sh("codesign", "--verify", "--strict", app).returncode == 0
(tmp / "q.txt").write_text("Find the highest price of the last minute.")
assert "Opened" in sh(*RUN, "start", "--question", tmp / "q.txt").stdout
info = store.read(cli._state())
until("the app shows the question it was started with", lambda: cli._call(info, "/api/home")["question"] == "")
time.sleep(2)
sh("screencapture", "-x", shots / "app-screen.png")
until("the app is running", lambda: subprocess.run(["pgrep", "-f", str(app)], capture_output=True).returncode == 0)
assert "Opened" in sh(*RUN, "start", "--question", tmp / "q.txt").stdout
until("an open app takes the next question", lambda: cli._call(info, "/api/home")["question"] == "")
sh("osascript", "-e", f'tell application "{app}" to quit', timeout=60)
until("quitting the app stops the program behind it", lambda: cli._running() is None)
until("the app is gone", lambda: subprocess.run(["pgrep", "-f", str(app)], capture_output=True).returncode != 0)
assert "Mac app: removed" in sh(sys.executable, HERE.parent / "install.py", "--remove").stdout and not app.exists()
print("ok   the app is removed")

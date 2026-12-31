"""Adds swe-interviewer to the coding agents on this computer: python3 install.py

It makes a link to this folder in each agent's skill folder, so `git pull` here updates all of them.
`python3 install.py --app` also builds a Mac app that shows the page in a window of its own.
`python3 install.py --remove` takes the links and the app away again. Nothing else is changed."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
NAME = "swe-interviewer"
# (agent, a folder that shows it is used here, its skill folder)
AGENTS = [
    ("Codex and other agents", HOME, os.path.join(HOME, ".agents", "skills")),
    ("Claude Code", os.path.join(HOME, ".claude"), os.path.join(HOME, ".claude", "skills")),
    ("Antigravity", os.path.join(HOME, ".gemini"), os.path.join(HOME, ".gemini", "config", "skills")),
]


def same(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def link(spot):
    if os.name == "nt":  # a junction needs no administrator rights
        subprocess.check_call(["cmd", "/c", "mklink", "/J", spot, HERE], stdout=subprocess.DEVNULL)
    else:
        os.symlink(HERE, spot, target_is_directory=True)


def is_link(spot):
    # On Windows islink() is false for a junction, but its real path is elsewhere.
    return os.path.islink(spot) or os.path.normcase(os.path.realpath(spot)) != os.path.normcase(
        os.path.join(os.path.realpath(os.path.dirname(spot)), os.path.basename(spot))
    )


def mac_app(wanted, remove):
    """False if an app was wanted and could not be made."""
    if sys.platform != "darwin":
        if wanted:
            print("FIX  --app works only on a Mac. Here the page opens in your browser.")
        return not wanted
    from swei import macapp

    if remove:
        gone = macapp.remove()
        if gone:
            print("ok   Mac app: removed %s" % gone)
        return True
    if not wanted and not macapp.ours():
        return True
    print("     Building the Mac app. This can take a minute.")
    try:
        print("ok   Mac app: %s. If it is open, quit it and open it again." % macapp.build())
    except macapp.CannotBuild as e:
        print("FIX  Mac app: %s" % e)
        return False
    return True


def main():
    remove = "--remove" in sys.argv[1:]
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True, errors="replace")
    failed = False
    for label, sign, folder in AGENTS:
        spot = os.path.join(folder, NAME)
        there = os.path.lexists(spot)
        if not os.path.isdir(sign):
            continue
        if os.path.lexists(spot):
            if not same(spot, HERE) and os.path.exists(spot):
                if is_link(spot):
                    print(
                        "FIX  %s: %s already leads to %s. Run install.py --remove there, or delete that link."
                        % (label, spot, os.path.realpath(spot))
                    )
                else:
                    print("FIX  %s: %s already exists and is something else. Move it away, then run this again." % (label, spot))
                failed = True
                continue
            if not is_link(spot):  # this folder itself was cloned there
                print("ok   %s: %s" % (label, "left in place, because it is not a link" if remove else "already there"))
                continue
            (os.rmdir if os.name == "nt" and not os.path.islink(spot) else os.unlink)(spot)
        if remove:
            print("ok   %s: %s" % (label, "removed" if there else "was not there"))
            continue
        if not os.path.isdir(folder):
            os.makedirs(folder)
        link(spot)
        print("ok   %s: added" % label)
    failed = not mac_app("--app" in sys.argv[1:], remove) or failed
    if failed or remove:
        return int(failed)
    print("\nChecking this computer:")
    code = subprocess.call([sys.executable, os.path.join(HERE, "run.py"), "doctor", "--quick"])
    if code:
        print("\nPut right what is marked FIX above. After that:")
    print(
        "\nStart a new session with your agent and ask for a mock interview, or run:\n  %s %s"
        % ("py" if os.name == "nt" else "python3", os.path.join(HERE, "run.py"))
    )
    return code


if __name__ == "__main__":
    sys.exit(main())

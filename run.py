"""Starts swe-interviewer: python3 run.py [start | stop | doctor | check]. Run with --help for the options.

This file must also run on an old Python, so that it can find a newer one or say what to install."""

import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def newer():
    for minor in range(16, 10, -1):
        found = shutil.which("python3.%d" % minor)
        if found:
            return [found]
        if os.name == "nt" and shutil.which("py") and not subprocess.call(["py", "-3.%d" % minor, "-c", ""], stderr=subprocess.DEVNULL):
            return ["py", "-3.%d" % minor]
    return None


def main():
    if sys.version_info < (3, 11):
        other = newer()
        if not other:
            sys.exit(
                "This needs Python 3.11 or newer, and only %d.%d was found. Get it from https://www.python.org/downloads/"
                % sys.version_info[:2]
            )
        return subprocess.call(other + [os.path.join(HERE, "run.py")] + sys.argv[1:])
    sys.path.insert(0, HERE)
    from swei.cli import main as run

    return run(sys.argv[1:] or ["start"])


if __name__ == "__main__":
    sys.exit(main())

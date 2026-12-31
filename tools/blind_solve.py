"""Has an agent solve problems from their wording alone, to find rules the wording leaves out.

    python tools/blind_solve.py --agent codex --lang java problem-id...

Prints pass or fail only. What went wrong goes to the file given by --notes, because it can spoil a problem."""

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from swei import agents, prepare  # noqa: E402
from swei.problems import SHIPPED, load_all  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("ids", nargs="*")
ap.add_argument("--agent", default="codex", choices=sorted(agents.KNOWN))
ap.add_argument("--model")
ap.add_argument("--effort", default="high")
ap.add_argument("--lang", default="java", choices=("java", "python"))
ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--notes", default="blind-notes.txt")
a = ap.parse_args()
agent = agents.KNOWN[a.agent](a.model)


def one(p):
    try:
        note = prepare.blind_solve(p, agent, a.lang, effort=a.effort)
    except agents.AgentError as e:
        return p.id, "no answer", str(e)
    return p.id, "FAIL" if note else "ok", note or ""


todo = [p for p in load_all(SHIPPED).values() if p.round != "design" and (not a.ids or p.id in a.ids)]
with ThreadPoolExecutor(a.jobs) as pool, open(a.notes, "a", encoding="utf-8") as notes:
    for pid, state, note in pool.map(one, todo):
        print(f"{state:<10}{a.lang:<8}{pid}", flush=True)
        if note:
            notes.write(f"{pid} {a.lang}: {note}\n\n")

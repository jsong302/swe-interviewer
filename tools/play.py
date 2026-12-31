"""Plays a whole interview with a real agent on both sides, to see whether questions and verdicts are sensible.

    python tools/play.py --agent claude --round live --who strong|stuck|wrong --out folder [--problem id]

The candidate is an agent playing a part. Transcripts contain solutions, so keep them out of the repo."""

import argparse
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
os.environ.setdefault("SWEI_HOME", tempfile.mkdtemp(prefix="swei-play-"))
from swei import agents, prompts  # noqa: E402
from swei.problems import SHIPPED, load_all  # noqa: E402
from swei.session import Session  # noqa: E402

WHO = {
    "strong": "You are an excellent senior engineer. You know the material below well. State costs and assumptions precisely, name awkward cases before you are asked, answer challenges directly, and correct yourself only for a reason.",
    "stuck": "You are a nervous mid-level engineer who does not know how to solve this well. You are honest about it. Your answers are vague and short, you guess at costs, and you miss awkward cases. Never sound expert.",
    "wrong": "You are very confident and often wrong. You state false things about costs and behaviour as facts, brush off challenges, and never check. You never admit doubt.",
}
ap = argparse.ArgumentParser()
ap.add_argument("--agent", choices=sorted(agents.KNOWN), required=True)
ap.add_argument("--player", choices=sorted(agents.KNOWN), default="claude")
ap.add_argument("--round", choices=("live", "review", "design", "assist"), required=True)
ap.add_argument("--who", choices=sorted(WHO), required=True)
ap.add_argument("--lang", default="python")
ap.add_argument("--problem")
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()

p = next(x for x in load_all(SHIPPED).values() if x.round == a.round and a.problem in (None, x.id))
player = agents.KNOWN[a.player]()
s = Session.start(a.round, a.lang, [p], agents.KNOWN[a.agent]())
waits = []


def settle(limit=150):
    end = time.time() + limit
    while time.time() < end:
        s.last_key = 0
        s.tick()
        if not s.pending and not s.busy and not s.held and not s.helping:
            return
        time.sleep(0.1)


def talk(ask="Reply to the interviewer's last message."):
    """The candidate says something, and we time the answer."""
    know = f"\n\nWHAT YOU KNOW\n{p.text('model.md')}" if a.who == "strong" else ""
    said = player.ask(
        f"Play a candidate in a typed coding interview. {WHO[a.who]} Write only the chat message, one to four sentences, no code.",
        f"PROBLEM\n{prompts.wording(p, s.d['stage'], a.lang)}{know}\n\nCONVERSATION\n{prompts.transcript(s.d)}\n\n{ask}",
    ).text
    t = time.time()
    s.act({"type": "message", "text": said})
    settle()
    waits.append(time.time() - t)


def code(text, action="submit"):
    s.act({"type": "code", "problem": p.id, "text": text})
    s.act({"type": action})
    settle()


ext = {"python": ".py", "java": ".java", "cpp": ".cpp"}[a.lang]
wrong = [
    f.read_text(encoding="utf-8")
    for f in sorted((p.path / "wrong").glob("*" + ext)) or sorted(f for f in (p.path / "wrong").glob("*") if f.is_file())
]
if a.round == "live":
    for stage in range(3 if a.who == "strong" else 2):
        talk()
        if a.who == "strong":
            talk()
            code(p.source("ref", a.lang), "run")
            code(p.source("ref", a.lang))
        elif a.who == "stuck":
            s.act({"type": "hint"})
            talk()
            code(p.source("simple", "python") if a.lang == "python" else p.data["starter"][a.lang])
            if s.d["stage"] == stage:
                s.act({"type": "hint"})
                talk()
                s.act({"type": "skip"})
        else:
            talk()
            code(p.data["starter"][a.lang])
            talk()
            if s.d["stage"] == stage:
                s.act({"type": "skip"})
    talk()
elif a.round == "review":
    talk("Say how you will go about finding the bug.")
    if a.who == "strong":
        code(p.source("ref", a.lang))
    else:
        code(wrong[0])
        talk()
        s.act({"type": "skip"})
    issues = p.data["review"]["issues"]
    if a.who == "strong":
        for x in issues:
            s.act({"type": "comment", "line": x["lines"][a.lang][0], "text": x["why"], "severity": x["severity"]})
    else:
        s.act(
            {
                "type": "comment",
                "line": 2,
                "text": "Could use a better variable name here."
                if a.who == "stuck"
                else "This is definitely slow, lists are always slower than tuples.",
                "severity": "must",
            }
        )
    s.act({"type": "send_review"})
    settle()
    talk()
elif a.round == "assist":
    names = ["README.md", *s.d["code"]]
    HOW = {
        "strong": "Ask the assistant for one precise change to one or two named files. Say what the rule is and what must not change.",
        "stuck": "Ask the assistant vaguely to fix everything.",
        "wrong": "Tell the assistant to make a change based on a false belief about the code.",
    }
    for i in range(3):
        talk()
        files = "\n\n".join(f"=== {n} ===\n{t}" for n, t in s.d["code"].items())
        wish = agents.ask_json(
            player,
            f"Play a candidate who steers an AI coding assistant. {WHO[a.who]} {HOW[a.who]} Reply with one JSON object.",
            f"README\n{p.text('repo/README.md')}\n\nTASKS\n{prompts.wording(p, 2, a.lang)}\n\nFILES\n{files}\n\nYou are on task {i + 1}."
            + (f"\n\nWHAT YOU KNOW\n{p.text('model.md')}" if a.who == "strong" else "")
            + f'\n\nKeys: "text" (the request) and "shared" (names from {names}).',
        )
        t = time.time()
        s.act({"type": "ask", "text": str(wish["text"]), "shared": wish["shared"] if a.who == "strong" else names[1:3]})
        settle(260)
        print(f"  assistant took {time.time() - t:.0f}s and proposed {[c['file'] for c in s.d['changes'] if c['state'] == 'open']}")
        for c in [c for c in s.d["changes"] if c["state"] == "open"]:
            s.act({"type": "decide", "id": c["id"], "accept": True})
        s.act({"type": "run" if a.who == "strong" else "submit"})
        settle()
        if a.who == "strong":
            talk("Say what you checked in the change before you accepted it, and answer the interviewer.")
    s.act({"type": "submit"})
    settle()
    talk()
else:
    for i in range(7):
        talk(
            "Ask what you need to know, or carry on with your design, and answer the last question."
            if i < 3
            else "Reply to the interviewer, then push the design forward."
        )
        if a.who == "strong" and i == 4:
            note = agents.ask_json(
                player,
                "You take structured notes. Reply with one JSON object.",
                f"Write short design notes for the candidate's own design.\n{p.text('model.md')}\nKeys, each a string: {prompts.SECTIONS}",
            )
            for k in prompts.SECTIONS:
                s.act({"type": "notes", "section": k, "text": str(note.get(k, ""))})

t = time.time()
s.act({"type": "end"})
while s.d["state"] != "done" or s.pending:
    time.sleep(0.2)
review_s = time.time() - t
r = s.d["report"]
lines = [m["text"] for m in s.d["chat"] if m["who"] == "interviewer" and not m["kind"]]
prepared = sum(m["kind"] == "prepared" for m in s.d["chat"])
a.out.mkdir(parents=True, exist_ok=True)
PRAISE = re.compile(r"\b(good|great|exactly|correct|nice|right)\b[.,!]", re.I)
name = f"{a.agent}-{a.round}-{a.who}-{p.id}"
(a.out / f"{name}.txt").write_text(
    f"{prompts.transcript(s.d)}\n\n{json.dumps(r, indent=1, ensure_ascii=False)}\n\nTUTOR\n{s.d['tutor']}\n", encoding="utf-8"
)
print(
    f"{name}: verdict {r['verdict']}; {len(lines)} agent lines, {prepared} prepared; words avg {sum(len(x.split()) for x in lines) / max(1, len(lines)):.0f} max {max((len(x.split()) for x in lines), default=0)}; "
    f"praise {sum(bool(PRAISE.search(x)) for x in lines)}; reply avg {sum(waits) / len(waits):.0f}s max {max(waits):.0f}s; review {review_s:.0f}s; "
    f"ratings {[(x['area'][:8], x['rating']) for x in r['ratings']]}; dropped {r['dropped']}; trouble {s.trouble or 'none'}"
)

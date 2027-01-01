"""Turns a finished session into a verdict. Tests and fixed rules decide what they can; the agent's
opinions count only when they quote the candidate."""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any

from . import prompts
from .agents import Agent, ask_json
from .problems import MANY, NAMES, Problem

VERDICTS = ["No", "Lean no", "Lean yes", "Yes"]
SCORE = {"strong": 1, "good": 0, "mixed": 0, "weak": -1}
SEEN = {"yes": 1.0, "partly": 0.5}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).translate(str.maketrans("‘’“”–—", "''\"\"--"))
    return re.sub(r"\s+", " ", s).strip().strip("\"'`.").lower()


def _given(d: dict[str, Any]) -> set[str]:
    """Lines of code that somebody else wrote."""
    return {norm(x) for text in [*d["given"].values(), *(c["text"] for c in d["changes"])] for x in text.splitlines()} - {""}


def own_words(d: dict[str, Any]) -> list[tuple[str, str]]:
    """(source, text) for everything the candidate wrote."""
    out = [(f"chat, {prompts.clock(m['at'])}", m["text"]) for m in d["chat"] if m["who"] == "you"]
    out += [(f"to the assistant, {prompts.clock(m['at'])}", m["text"]) for m in d["asks"] if m["who"] == "you"]
    out += [(f"comment on line {c['line']}", c["text"]) for c in d["comments"]]
    out += [(f"your input, {prompts.clock(o['at'])}", o.get("typed", o["text"])) for o in d["own"]]
    out += [(f"notes, {k}", v) for k, v in d["notes"].items()]
    # Starter code, the program to debug and the assistant's code are not the candidate's words.
    given = _given(d)
    for text in [*d["code"].values(), *(s["code"] for s in reversed(d["snapshots"]))]:
        out.append(("code", "\n".join("\0" if norm(x) in given else x for x in text.splitlines())))
    return out


def find_quote(d: dict[str, Any], quote: Any) -> str | None:
    """Where the quote comes from, or None if the candidate never wrote it."""
    q = norm(quote) if isinstance(quote, str) else ""
    if len(q) < 8:
        return None
    given = _given(d)
    # A line may have been changed in one place: the rest of it is still not theirs.
    return next((w for w, text in own_words(d) if q in norm(text) and not (w == "code" and any(q in g for g in given))), None)


def _finished(d: dict[str, Any], quote: Any) -> str | None:
    """With an assistant they answer for the finished code, whoever typed it."""
    q, given = norm(quote) if isinstance(quote, str) else "", {norm(x) for t in d["given"].values() for x in t.splitlines()}
    new = {n: norm("\n".join("\0" if norm(x) in given else x for x in t.splitlines())) for n, t in d["code"].items()}
    return next((f"the finished code, {n}" for n, t in new.items() if len(q) >= 8 and q in t and not any(q in g for g in given)), None)


def independence(d: dict[str, Any]) -> dict[str, Any]:
    n, skipped = len(d["hints"]), len(d["skipped"])
    if not n and not skipped:
        return {"area": "Independence", "rating": "strong", "finding": "You asked for no hints."}
    rating = "good" if n == 1 and not skipped else "mixed" if n <= 2 and not skipped else "weak"
    bits = [f"You asked for {n} hint{'s' * (n != 1)}."] if n else []
    bits += ["You moved on from " + " and ".join(f"stage {s + 1}" for s in d["skipped"]) + " without solving it."] if skipped else []
    return {"area": "Independence", "rating": rating, "finding": " ".join(bits)}


def clean(d: dict[str, Any], raw: dict[str, Any], problems: list[Problem]) -> dict[str, Any]:
    """Keeps only well-formed findings with a real quote."""
    lang, areas = NAMES[d["language"]], prompts.areas(d, problems)
    dropped, ratings, used = 0, [], set()
    for r in raw.get("ratings") or []:
        k = r.get("area")
        where = find_quote(d, r.get("quote")) or (
            _finished(d, r.get("quote")) if d["round"] == "assist" and k in prompts.CODE_AREAS else None
        )
        if k not in areas or r.get("rating") not in SCORE or k in used:
            continue
        if not where:
            dropped += 1
            continue
        used.add(k)
        name = areas[k].format(lang=lang)
        ratings.append(
            {
                "key": k,
                "area": name,
                "rating": r["rating"],
                "finding": str(r.get("finding", "")),
                "quote": r["quote"].strip(),
                "where": where,
            }
        )
    for k, name in areas.items():
        if k not in used:
            ratings.append(
                {"key": k, "area": name.format(lang=lang), "rating": None, "finding": "Not enough of your own words to judge this."}
            )

    def marks(items: Any, count: int, key: str) -> list[dict[str, Any]]:
        nonlocal dropped
        out: list[dict[str, Any]] = [{"seen": "no"} for _ in range(count)]
        for c in items or []:
            n, seen = c.get("n"), str(c.get(key, "no"))
            if (
                not isinstance(n, int)
                or not 0 <= n < count
                or seen not in SEEN
                and not (seen == "unreached" and key == "seen" and prompts.unreached(d, problems) is not None)
            ):
                continue
            if seen == "unreached":
                out[n] = {"seen": seen}
                continue
            where = find_quote(d, c.get("quote"))
            if where:
                out[n] = {"seen": seen, "quote": c["quote"].strip(), "where": where}
            else:
                dropped += 1
        return out

    points = [c | ({"of": p.id, "area": p.data["title"]} if p.round in MANY else {}) for p in problems for c in p.points(d["language"])]
    out = {
        "summary": str(raw.get("summary", "")),
        "ratings": ratings,
        "checklist": [{**p, **m} for p, m in zip(points, marks(raw.get("checklist"), len(points), "seen"))],
        "misses": [
            {"topic": str(m["topic"])[:80], "what": str(m["what"])} for m in raw.get("misses") or [] if m.get("topic") and m.get("what")
        ][:4],
        "fixed": [str(x) for x in raw.get("fixed") or []],
        "dropped": dropped,
    }
    if d["round"] == "review":
        issues = problems[0].data["review"]["issues"]
        out["issues"] = [
            {"title": x["title"], "why": x["why"], "severity": x["severity"], "lines": x["lines"][d["language"]], **m}
            for x, m in zip(issues, marks(raw.get("issues"), len(issues), "found"))
        ]
    return out


def _shares(d: dict[str, Any], rep: dict[str, Any]) -> list[float]:
    """How much of each short question they had, from 0 to 1. What ran decides about code; elsewhere the points count too."""
    out = []
    for f in d["finals"]:
        marks = [SEEN.get(c["seen"], 0.0) for c in rep["checklist"] if c.get("of") == f["problem"]]
        talked = sum(marks) / len(marks) if marks else 0.0
        out.append(talked if f["kind"] == "explain" else (0.7 if f["ok"] else 0.0) + 0.3 * talked)
    return out


def verdict(d: dict[str, Any], rep: dict[str, Any]) -> int | None:
    """0 to 3, or None when there is nothing trustworthy to judge."""
    if not d["tested"]:
        return None
    finals = d["finals"]
    if not finals and d["round"] != "design":
        return None
    solved = sum(f["ok"] for f in finals)
    if d["round"] == "test":  # the tests decide everything
        nearly = any(not f["ok"] and f["total"] and f["passed"] / f["total"] >= 0.8 for f in finals)
        return 3 if solved == len(finals) else 2 if solved and nearly else 1 if solved else 0
    about_code = [r for r in rep["ratings"] if r.get("key") in prompts.CODE_AREAS]
    others = [r for r in rep["ratings"] if r not in about_code]
    talk = sum(SCORE.get(r["rating"], 0) for r in others)
    # Clumsy code only adds to another weakness the reviewer found, and neat code never stands in for a missing answer.
    if any(r["rating"] == "weak" for r in about_code) and any(r["rating"] == "weak" and r.get("key") for r in others):
        talk -= 1
    adjust = 1 if talk >= 2 else -1 if talk <= -2 else 0
    if d["round"] == "live":
        v = min(3, solved)
        v = v + adjust if solved >= 2 or adjust < 0 else v
    elif d["round"] == "assist":  # finished code is not enough if the assistant did the thinking
        rated = {r.get("key"): r["rating"] for r in rep["ratings"]}
        weak = sum(rated.get(k) == "weak" for k in ("leading", "checking"))
        v = min(3, solved) - weak + (1 if talk >= 2 and solved == 2 else 0)
        v = min(v, 1) if weak == 2 else v
    elif d["round"] == "review":
        must = [SEEN.get(x["seen"], 0) for x in rep["issues"] if x["severity"] == "must"]
        every = [SEEN.get(x["seen"], 0) for x in rep["issues"]]
        share = sum(every) / len(every)
        fixed = bool(solved)
        enough = sum(must) >= min(len(must), 4)  # four serious ones in fifteen minutes will do
        v = 3 if fixed and enough and share >= 0.7 else 2 if fixed and share >= 0.5 else 1 if fixed or share >= 0.5 else 0
        v += min(0, adjust)
    elif d["round"] in MANY:
        share = round(math.fsum(had := _shares(d, rep)) / len(had), 9)  # the order of the questions must not matter
        v = 3 if share >= 0.75 else 2 if share >= 0.6 else 1 if share >= 0.35 else 0
        v += min(0, adjust)
    else:
        got = [SEEN.get(c["seen"], 0) for c in rep["checklist"]]
        share = sum(got) / len(got)
        v = 3 if share >= 0.8 else 2 if share >= 0.65 else 1 if share >= 0.35 else 0
        failures = [SEEN.get(c["seen"], 0) for c in rep["checklist"] if c["area"] == "failures"]
        v = min(v, 2) if not any(failures) else v
        v += min(0, adjust)
    if len(d["hints"]) >= 3:
        v -= 1
    return max(0, min(3, v))


def how_they_worked(d: dict[str, Any]) -> str:
    """Counted by code, so it needs no quotes."""
    took = [c for c in d["changes"] if c["state"] == "accepted"]
    tests = sorted([r["at"] for r in d["runs"]] + [r["at"] for r in d["submits"]] + [r["at"] for r in d["own"]])
    answers: dict[float, float] = {}  # changes proposed in one answer belong together
    for c in took:
        answers[c["at"]] = max(answers.get(c["at"], 0), c["at"] + c["took"])
    ends = sorted(answers.values())
    checked = sum(any(a <= t <= b for t in tests) for a, b in zip(ends, [*ends[1:], float("inf")]))
    n, no = sum(m["who"] == "you" for m in d["asks"]), sum(c["state"] == "rejected" for c in d["changes"])
    if not n:
        return "You did not use the assistant."
    out = f"{n} request{'s' * (n != 1)} to the assistant. You accepted {len(took)} of its changes and rejected {no}."
    return out + (f" You ran something after {checked} of the {len(ends)} times you accepted changes." if took else "")


def result_lines(d: dict[str, Any]) -> list[str]:
    out = []
    for f in d["finals"]:
        if d["round"] in MANY and f.get("reached") is False:
            continue
        if f.get("kind") == "explain":
            continue
        if f.get("kind") == "predict":
            out.append(
                f"{f['label']}: their answer about what it prints is {'right' if f['ok'] else 'wrong' if f['said'].strip() else 'missing'}."
            )
            continue
        what = (
            "passed every hidden test"
            if f["ok"]
            else f"passed {f['passed']} of {f['total']} hidden tests" + (", too slow on the large input" if f["slow"] else "")
        )
        best = " This was an earlier submission. The code shown was changed after it" if f.get("earlier") else ""
        t = f.get("time")
        theirs = "longer than the limit" if t and t["mine"] is None else f"{t['mine']:g} ms" if t else ""
        version = ", in the version that counted and not the final one," if t and t["earlier"] else ""
        took = (
            f" On the largest input, on this computer, their code{version} took {theirs} and the model answer {t['model']:g} ms."
            if t
            else ""
        )
        out.append(f"{f['label']}: {f['fatal'] and 'did not run' or what}.{took}{best and best + '.'}")
    return out


NOTHING: dict[str, Any] = {
    "summary": "This question is damaged, so there is no review.",
    **{k: [] for k in ("ratings", "checklist", "misses", "fixed")},
    "dropped": 0,
    "judged": True,
    "verdict": None,
}


def build(d: dict[str, Any], problems: list[Problem], agent: Agent | None, due: list[dict[str, Any]]) -> dict[str, Any]:
    judged = agent is not None
    if d["round"] in MANY:  # what they never opened stays closed
        problems = [p for i, p in enumerate(problems) if i in d["opened"]]
    if (
        judged
        and d["round"] in ("live", "design", "review", *MANY)
        and not any(m["who"] == "you" for m in d["chat"])
        and not d["comments"]
        and not any(d["notes"].values())
        and not d["snapshots"]
        and all(d["code"][k] == d["given"][k] for k in d["code"])
    ):
        raw: dict[str, Any] = {"summary": "You ended before saying or running anything, so there is nothing to review."}
    elif agent is None:
        raw = {
            "summary": "No AI has judged this session. "
            + (
                "Compare your notes with the model design."
                if d["round"] == "design"
                else "Compare what you said with the model answers."
                if d["round"] == "talk"
                else "Only the test results are certain."
            )
        }
    else:
        raw = ask_json(agent, prompts.REVIEWER, prompts.review_request(d, problems, result_lines(d), due), effort="medium", timeout=300)
    rep = clean(d, raw, problems)
    rep["fixed"] = [x for x in rep["fixed"] if x in {m["id"] for m in due}]
    if d["round"] != "test":
        rep["ratings"].append(independence(d))
    if d["round"] == "assist":
        rep["work"] = how_they_worked(d)
    rep["judged"] = judged  # without it, everything the agent would have found counts as missing
    if d["round"] == "assist" and not judged and not d["asks"]:  # there was no assistant to lead or to check
        rep["checklist"] = [c for c in rep["checklist"] if not prompts.ABOUT_ASSISTANT.search(c["point"])]
    v = verdict(d, rep) if judged or d["round"] == "test" else None  # in the timed test the hidden tests decide alone
    rep["verdict"] = None if v is None else VERDICTS[v]
    return rep

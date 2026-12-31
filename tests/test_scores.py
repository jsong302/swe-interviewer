"""Code quality, efficiency and edge cases: what is rated, what it may quote, and what the times say."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from conftest import until

from swei import prompts, review
from swei.problems import SHIPPED, Problem, load_all
from swei.session import Session

FIX = Path(__file__).parent / "fixtures" / "stale-quotes"
REF = (FIX / "ref.py").read_text(encoding="utf-8")
ALL = load_all(SHIPPED)


def one(round, **has):
    return next(p for p in ALL.values() if p.round == round and all(p.data.get(k) == v for k, v in has.items()))


def ended(agent, p, code, lang="python"):
    s = Session.start(p.round, lang, [p], agent)
    s.act({"type": "code", "problem": p.id, "text": code})
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done", 90)
    return s


def test_every_round_with_code_rates_it():
    for r in ("live", "test", "review", "assist"):
        assert {"quality", "efficiency"} <= prompts.areas({"round": r}, []).keys()
    assert not {"quality", "efficiency"} & prompts.areas({"round": "design"}, []).keys()
    talk, code = one("language", kind="explain"), one("language", kind="code")
    assert "quality" not in prompts.areas({"round": "language"}, [talk])
    assert "quality" in prompts.areas({"round": "language"}, [talk, code])


def test_the_reviewer_is_told_about_overflow_and_the_times(agent):
    s = Session.start("live", "python", [Problem(FIX)], agent)
    s.act({"type": "code", "problem": "stale-quotes", "text": REF})
    for n in (1, 2):
        s.act({"type": "submit"})
        until(lambda n=n: len(s.d["submits"]) == n and not s.busy)
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done", 60)
    asked = next(text for system, text in agent.asked if system.startswith("You review"))
    assert "too big for the number type" in asked and "O(n log n)" in asked
    assert "On the largest input, on this computer, their code took" in asked
    first, second, _ = s.view()["finals"]
    assert first["ok"] and first["time"] is None  # that stage has no large input
    assert second["ok"] and second["time"]["mine"] > 0 and second["time"]["model"] > 0


def test_the_timed_test_is_rated_on_edge_cases(agent):
    ended(agent, one("test"), "")
    asked = next(text for system, text in agent.asked if system.startswith("You review"))
    assert '"testing": Does the code handle the awkward cases' in asked and "largest input" not in asked


@pytest.mark.parametrize(
    "row,want",
    [
        ({"got": 1, "ms": 30}, 30),
        ({"got": 1, "ms": 9000, "late": True}, 9000),
        ({"error": "Ran out of time.", "late": True}, None),
        ({"got": 2, "ms": 9000, "late": True}, "nothing"),  # late and also wrong
        ({"error": "Your program stopped early."}, "nothing"),
    ],
)
def test_only_right_answers_are_compared(agent, row, want):
    p = one("test")
    s = Session.start("test", "python", [p], agent)
    s.d["code"][p.id] = "mine"
    fine = {"got": 1, "expected": 1, "error": None, "late": False, "ms": 7}
    s.cases = lambda p, stage: [{"large": True}]
    s._judge = lambda p, stage, code, cases: SimpleNamespace(cases=[fine | ({"got": None} | row if code == "mine" else {})])
    f = {"problem": p.id, "stage": 0, "ok": False, "slow": True}
    assert s._time(f) == (None if want == "nothing" else {"mine": want, "model": 7, "earlier": False})
    assert s._time(f | {"slow": False}) is None  # wrong answers are not compared


def test_a_failed_comparison_keeps_the_review(agent, monkeypatch):
    monkeypatch.setattr(Session, "_time", lambda self, f: 1 / 0)
    s = ended(agent, Problem(FIX), REF)
    assert s.d["finals"][0]["ok"] and s.d["finals"][0]["time"] is None and not s.trouble.startswith("The review failed: Zero")


def test_the_reviewer_hears_that_an_older_version_was_timed():
    f = {"label": "Stage 2", "ok": True, "slow": False, "fatal": None, "passed": 9, "total": 9}
    line = lambda earlier: review.result_lines({"round": "live", "finals": [f | {"time": {"mine": 5, "model": 4, "earlier": earlier}}]})[0]  # noqa: E731
    assert "not the final one, took 5 ms" in line(True) and "their code took 5 ms" in line(False)


def rated(**words):
    return {"ratings": [{"key": k, "area": k, "rating": w} for k, w in words.items()]}


@pytest.mark.parametrize("solved,want", [(1, 1), (2, 2), (3, 3)])
@pytest.mark.parametrize("word", ["weak", "strong"])
@pytest.mark.parametrize("hints", ["weak", "good", "strong"])
def test_the_two_code_scores_never_decide_alone(agent, solved, want, word, hints):
    s = Session.start("live", "python", [Problem(FIX)], agent)
    s.d["finals"] = [{"ok": i < solved} for i in range(3)]
    alone = {"area": "Independence", "rating": hints}  # counted by the program, so it has no key
    code = rated(quality=word, efficiency=word)["ratings"]
    assert review.verdict(s.d, {"ratings": [*code, alone]}) == review.verdict(s.d, {"ratings": [alone]}) == want


def test_clumsy_code_adds_to_another_weakness(agent):
    s = Session.start("live", "python", [Problem(FIX)], agent)
    s.d["finals"] = [{"ok": True}] * 3
    assert review.verdict(s.d, rated(explaining="weak")) == 3
    assert review.verdict(s.d, rated(explaining="weak", quality="weak", efficiency="weak")) == 2


def test_in_the_assisted_round_only_the_code_scores_may_quote_the_finished_code(agent):
    s = Session.start("assist", "python", [one("assist")], agent)
    name = next(iter(s.d["code"]))
    s.d["code"][name] += "\ntotal_by_client = build_totals(rows)\n"
    s.d["changes"] = [{"text": "total_by_client = build_totals(rows)"}]
    rate = lambda k, q: {"area": k, "rating": "good", "finding": "f", "quote": q}  # noqa: E731
    given = next(x for x in s.d["given"][name].splitlines() if len(x) > 20)
    s.d["code"][name] = s.d["code"][name].replace(given, given + "  # noted", 1)  # the rest of the line is still not theirs
    raw = {
        "ratings": [
            rate("quality", "total_by_client = build_totals(rows)"),
            rate("checking", "total_by_client = build_totals(rows)"),
            rate("efficiency", given),
        ]
    }
    got = {r["key"]: r["rating"] for r in review.clean(s.d, raw, s.problems)["ratings"]}
    assert got["quality"] == "good" and got["checking"] is None and got["efficiency"] is None

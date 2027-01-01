"""The discussion: four open questions about building software, and no code."""

import itertools
import json

import pytest
from conftest import until

from swei import prompts, review, server, store
from swei.problems import SHIPPED, TALKS, load_all
from swei.session import Refused, Session

FOUR = sorted((p for p in load_all(SHIPPED).values() if p.round == "talk"), key=lambda p: p.id)[:TALKS]


@pytest.fixture
def s(agent):
    return Session.start("talk", "python", FOUR, agent)


def go(s, i):
    s.act({"type": "problem", "index": i})


def end(s):
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")


def test_a_discussion_has_four_questions_about_different_subjects(agent):
    app = server.App(agent)
    for _ in range(20):
        got = app.spread("python", [])
        assert len({p.id for p in got}) == len({p.topics[0] for p in got}) == TALKS
    assert app.spread("python", FOUR[:1])[0] == FOUR[0]


def test_the_first_topic_in_the_file_is_the_subject():
    assert all(p.topics[0] == p.data["topics"][0] for p in load_all(SHIPPED).values())


def test_new_questions_come_first_even_when_the_subjects_repeat(agent, monkeypatch):
    app = server.App(agent)
    pool = app.choose("talk", "python", 10**6)
    one = [p for p in pool if p.topics[0] == "Software design"]
    monkeypatch.setattr(store, "seen", lambda: {p.id: 1.0 for p in pool if p not in one[:TALKS]})
    assert {p.id for p in app.spread("python", [])} == {p.id for p in one[:TALKS]}


def test_it_needs_no_tools_for_a_language_and_ends_with_the_answers(agent, monkeypatch):
    app = server.App(agent)

    def has(lang):
        raise Refused("No tools for this language.")

    monkeypatch.setattr(app, "has", has)
    app.start({"round": "talk", "language": "python", "problems": [FOUR[1].id]})
    s = app.session
    assert s.d["problems"][0] == FOUR[1].id and s.d["minutes"] == 30
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    assert [(a["kind"], a["shown"], a["code"]) for a in s.answers()] == [("explain", "", "")]


def test_only_opened_questions_reach_the_page_and_count_as_seen(s):
    go(s, 2)
    text = json.dumps(s.view())
    for p in FOUR:
        assert (json.dumps(p.data["prompt"])[1:-1] in text) == (p in (FOUR[0], FOUR[2]))
        for secret in [*p.data["hints"], *p.data["probes"], *(x["point"] for x in p.points("python"))]:
            assert json.dumps(secret)[1:-1] not in text
    end(s)
    assert set(store.seen()) == {FOUR[0].id, FOUR[2].id}


def test_nothing_can_be_run(s):
    for what in ("run", "submit"):
        with pytest.raises(Refused):
            s.act({"type": what})


def test_the_interviewer_and_the_reviewer_hear_of_no_language(s):
    for text in (prompts.turn(s.d, s.problem, "quiet", []), prompts.review_request(s.d, FOUR[:1], [], [])):
        assert "ROUND: discussion." in text and "Python" not in text.replace(FOUR[0].text("model.md"), "")
    assert set(prompts.areas(s.d, FOUR[:1])) == {"reasoning", "knowledge", "experience", "explaining", "pushback"}


def test_the_verdict_counts_what_was_said(s):
    def report(seen):
        points = [{"of": p.id, "area": "", "point": x["point"], "seen": seen} for p in FOUR for x in p.points("python")]
        s.d["finals"] = [{"problem": p.id, "kind": p.kind, "ok": False} for p in FOUR]
        return review.verdict(s.d, {"checklist": points, "ratings": []})

    assert [report(x) for x in ("yes", "partly", "no")] == [3, 1, 0]


def test_the_order_of_the_questions_does_not_change_the_verdict(s):
    def report(shares):
        points = [
            {"of": p.id, "area": "", "point": str(i), "seen": "yes" if i + 1 <= n else "partly" if i < n else "no"}
            for p, n in zip(FOUR, shares, strict=True)
            for i in range(5)
        ]
        s.d["finals"] = [{"problem": p.id, "kind": p.kind, "ok": False} for p in FOUR]
        return review.verdict(s.d, {"checklist": points, "ratings": []})

    for shares, want in (((3, 3.5, 2, 3.5), 2), ((4, 3.5, 3.5, 4), 3)):
        assert {report(x) for x in itertools.permutations(shares)} == {want}


def test_an_answer_after_going_back_belongs_to_the_question_on_screen(s):
    go(s, 1)
    go(s, 0)
    go(s, 1)
    go(s, 0)
    s.act({"type": "message", "text": "I would let them decide."})
    lines = [m["text"] for m in s.d["chat"]]
    assert sum(x.startswith("Back to question") for x in lines) == 1 and lines.index("I would let them decide.") > 0
    assert lines[lines.index("I would let them decide.") - 1] == f"Back to question 1 of 4: {FOUR[0].data['title']}"
    end(s)
    assert [a["mine"] for a in s.answers()] == ["I would let them decide.", ""]


def test_no_question_opens_in_the_second_after_the_time_is_up(s):
    s.d["elapsed"] = s.d["minutes"] * 60 + 0.2
    with pytest.raises(Refused):
        go(s, 2)
    assert s.d["over"] and s.d["opened"] == [0]


def test_what_is_left_open_counts_once_and_only_for_the_opened_subjects(monkeypatch):
    s = Session.start("talk", "python", FOUR, None)
    end(s)
    s.d["report"]["checklist"] = [{"of": FOUR[0].id, "point": "Names a cost"}] * 2
    s.act({"type": "self_review", "marks": [False, False]})
    due = store.due("talk")
    assert [m["topic"] for m in due] == ["Names a cost"] and due[0]["topics"] == sorted(FOUR[0].topics)


def test_an_agent_cannot_be_asked_for_a_new_one(agent):
    app = server.App(agent)
    for kind in ("generate", "paste"):
        with pytest.raises(Refused):
            app.post("/api/job", {"kind": kind, "round": "talk", "language": "python", "text": "x" * 50})

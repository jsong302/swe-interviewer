"""The round of six short questions about one language."""

import json
import time

import pytest
from conftest import until

from swei import review, server, store
from swei.problems import KINDS, SHIPPED, load_all
from swei.session import Refused, Session

MINE = sorted((p for p in load_all(SHIPPED).values() if p.round == "language" and p.langs == ["python"]), key=lambda p: p.id)
EXPLAIN, PREDICT, CODE = ([p for p in MINE if p.kind == k] for k in KINDS)
SIX = [EXPLAIN[0], PREDICT[0], CODE[0], EXPLAIN[1], PREDICT[1], CODE[1]]


@pytest.fixture
def s(agent):
    return Session.start("language", "python", SIX, agent)


def go(s, i):
    s.act({"type": "problem", "index": i})


def said(s, who="interviewer"):
    return [m["text"] for m in s.d["chat"] if m["who"] == who]


def end(s):
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")


def test_a_session_has_two_of_each_kind_in_the_chosen_language(agent):
    app = server.App(agent)
    for lang in ("python", "java", "cpp"):
        got = app.mixed(lang, [])
        assert [p.kind for p in got] == [*KINDS, *KINDS] and len({p.id for p in got}) == 6
        assert all(p.langs == [lang] for p in got)
    for p in (EXPLAIN[2], CODE[3]):
        got = app.mixed("python", [p])
        assert got[0] == p and len({x.id for x in got}) == 6 and sorted(x.kind for x in got) == sorted([*KINDS, *KINDS])


def test_only_opened_questions_reach_the_page_and_count_as_seen(s):
    assert said(s)[0] == EXPLAIN[0].data["opening"]
    go(s, 2)
    page = s.view()
    assert [len(p) > 1 for p in page["problems"]] == [True, False, True, False, False, False]
    text = json.dumps(page)
    for p in (PREDICT[0], EXPLAIN[1], CODE[1]):
        assert json.dumps(p.data["title"])[1:-1] not in text and p.data["about"] not in text
    end(s)
    assert set(store.seen()) == {EXPLAIN[0].id, CODE[0].id}
    assert [f.get("reached") for f in s.view()["finals"]] == [None, False, None, False, False, False]
    assert [a["kind"] for a in s.answers()] == ["explain", "code"]


def test_the_page_never_gets_the_answer_before_the_end(s):
    for i in range(6):
        go(s, i)
    text = json.dumps(s.view())
    for p in SIX:
        for secret in [*p.data["hints"], *p.data["probes"], *p.points("python")]:
            assert json.dumps(secret["point"] if isinstance(secret, dict) else secret)[1:-1] not in text
        if p.kind == "predict":
            assert json.dumps(p.data["output"])[1:-1] not in text
    with pytest.raises(Refused):
        s.answers()


def test_each_question_opens_once_and_has_its_own_hints(s):
    s.act({"type": "hint"})
    go(s, 1)
    s.act({"type": "hint"})
    go(s, 0)
    s.act({"type": "hint"})
    assert [h["text"] for h in s.d["hints"]] == [EXPLAIN[0].data["hints"][0], PREDICT[0].data["hints"][0], EXPLAIN[0].data["hints"][1]]
    assert said(s).count(EXPLAIN[0].data["opening"]) == 1


def test_only_code_can_be_run(s):
    for i in (0, 1):
        go(s, i)
        for what in ("run", "submit"):
            with pytest.raises(Refused):
                s.act({"type": what})
    go(s, 2)
    s.act({"type": "code", "problem": CODE[0].id, "text": CODE[0].source("ref", "python")})
    s.act({"type": "submit"})
    with pytest.raises(Refused):  # the result belongs to this question
        go(s, 3)
    until(lambda: s.d["submits"] and not s.busy)
    assert s.d["submits"][0]["ok"]


def test_a_prediction_is_compared_without_the_blank_ends(s):
    for i, extra in ((1, " \n\n"), (4, "nonsense")):
        go(s, i)
        s.act({"type": "code", "problem": SIX[i].id, "text": SIX[i].data["output"].rstrip("\n") + extra})
    end(s)
    finals = s.view()["finals"]
    assert [finals[i]["ok"] for i in (1, 4)] == [True, False]
    assert finals[4]["output"] == PREDICT[1].data["output"] and finals[4]["said"].endswith("nonsense")


def test_when_the_time_is_up_closed_questions_stay_closed(s):
    go(s, 1)
    s.d["over"] = True
    go(s, 0)
    with pytest.raises(Refused):
        go(s, 2)
    assert s.d["opened"] == [0, 1] and s.d["current"] == 0


def report(s, seen, ok):
    points = [{"of": p.id, "area": "", "point": x["point"], "seen": seen} for p in SIX for x in p.points("python")]
    s.d["finals"] = [{"problem": p.id, "kind": p.kind, "ok": ok and p.kind != "explain"} for p in SIX]
    return review.verdict(s.d, {"checklist": points, "ratings": []})


def test_the_verdict_counts_results_and_what_was_said(s):
    assert report(s, "yes", True) == 3
    assert report(s, "partly", True) == 2
    assert report(s, "no", True) == 1
    assert report(s, "no", False) == 0


def test_an_agent_cannot_be_asked_for_a_new_one(agent):
    app = server.App(agent)
    for kind in ("generate", "paste"):
        with pytest.raises(Refused):
            app.post("/api/job", {"kind": kind, "round": "language", "language": "python", "text": "x" * 50})


def test_quitting_the_mac_app_stops_the_program_only_when_nothing_is_running(agent):
    app = server.App(agent)
    app.start({"round": "language", "language": "python"})
    assert app.post("/api/quit", {"idle": True}) == {"ok": False}
    end(app.session)
    assert not app.stopping.is_set()
    assert app.post("/api/quit", {"idle": True}) == {"ok": True}
    assert app.stopping.wait(5)


def test_a_review_that_is_still_being_written_is_not_cut_off(agent):
    agent.delay = 2
    app = server.App(agent)
    app.start({"round": "language", "language": "python"})
    app.session.act({"type": "end"})
    assert app.post("/api/quit", {"idle": True}) == {"ok": False}
    until(lambda: app.session.d["state"] == "done")
    time.sleep(0.6)
    assert not app.stopping.is_set()


def test_the_question_bank_knows_how_each_question_went(s, agent):
    app = server.App(agent)
    go(s, 1)
    s.act({"type": "code", "problem": SIX[1].id, "text": SIX[1].data["output"]})
    last = {p["id"]: p["last"] for p in app.home()["problems"]}
    assert last[SIX[1].id]["result"] == "Unfinished" and last[SIX[2].id] is None
    end(s)
    last = {p["id"]: p["last"] for p in app.home()["problems"]}
    assert (last[SIX[1].id]["result"], last[SIX[1].id]["good"], last[SIX[1].id]["language"]) == ("Solved", True, "python")
    assert last[SIX[0].id]["result"] in ("Done", f"0 of {len(SIX[0].points('python'))} points") and last[SIX[2].id] is None

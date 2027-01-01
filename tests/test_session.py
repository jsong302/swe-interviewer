import json
import threading
from pathlib import Path

import pytest
from conftest import until

from swei import prompts, review, session, store
from swei.agents import AgentError
from swei.problems import SHIPPED, Problem, load_all
from swei.session import Refused, Session, _mark

FIX = Path(__file__).parent / "fixtures" / "stale-quotes"
REF = (FIX / "ref.py").read_text(encoding="utf-8")


class Clock:
    t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def s(agent, clock):
    return Session.start("live", "python", [Problem(FIX)], agent, now=clock)


def said(s, who="interviewer"):
    return [m["text"] for m in s.d["chat"] if m["who"] == who]


def submit(s, code):
    s.act({"type": "code", "problem": "stale-quotes", "text": code})
    n = len(s.d["submits"])
    s.act({"type": "submit"})
    until(lambda: len(s.d["submits"]) > n and not s.busy)
    with s.lock:  # until the page has been told
        pass


def test_opening_question_is_instant_and_needs_no_agent(s, agent):
    assert said(s) == ["What do you need to remember for each symbol?"]
    assert not agent.asked


def test_stages_advance_on_hidden_tests_and_a_wrong_answer_does_not(s):
    submit(s, REF.replace("<= self.max_age", "< self.max_age"))
    assert s.d["stage"] == 0 and "not passed, some answers are wrong" in said(s, "system")[-1]
    submit(s, REF)
    assert s.d["stage"] == 1 and said(s)[-1] == "Before you write it: what will each call cost?"


def test_slow_answer_is_named_as_slow(s):
    submit(s, REF)
    submit(s, (FIX / "simple.py").read_text(encoding="utf-8"))
    assert "too slow" in said(s, "system")[-1]


def test_page_never_receives_hints_followups_or_solutions(s, agent):
    s.act({"type": "message", "text": "A map from symbol to time"})
    until(lambda: not s.pending)
    page = json.dumps(s.view())
    p = Problem(FIX)
    for secret in [*p.stages[0]["hints"], *p.stages[0]["probes"], *p.data["checklist"], p.stages[1]["prompt"], "Model answer"]:
        assert json.dumps(secret)[1:-1] not in page
    with pytest.raises(Refused):
        s.answers()


def test_interviewer_never_receives_solution_hints_or_checklist(s, agent):
    s.act({"type": "message", "text": "A map from symbol to time"})
    until(lambda: agent.asked)
    sent = "".join(agent.asked[-1])
    p = Problem(FIX)
    for secret in [*p.stages[0]["hints"], *p.data["checklist"], "Model answer", "self.seen.pop"]:
        assert secret not in sent


def test_hints_come_in_order_and_are_counted(s):
    s.act({"type": "hint"})
    s.act({"type": "hint"})
    assert said(s)[1:] == Problem(FIX).stages[0]["hints"][:2]
    assert s.view()["hintsUsed"] == 2


def test_quiet_question_waits_for_a_pause_in_typing(s, clock, agent):
    agent.delay = 0.3
    clock.t += 241
    s.act({"type": "typing"})
    s.tick()
    assert len(said(s)) == 1  # typing now, so not even asked
    clock.t += 5
    s.tick()
    s.act({"type": "typing"})
    until(lambda: s.held)
    s.tick()
    assert len(said(s)) == 1  # typing again before the reply came
    clock.t += 5
    s.tick()
    assert len(said(s)) == 2


def test_unasked_question_is_dropped_when_the_candidate_moves_on(s, clock, agent):
    clock.t += 300
    agent.delay = 0.3
    s.tick()
    s.act({"type": "run"})
    until(lambda: not s.busy)
    until(lambda: not s.pending)
    assert len(said(s)) <= 2 and s.held is None


def test_a_reply_to_your_message_survives_running_code(s, agent):
    agent.delay = 0.4
    s.act({"type": "message", "text": "Is time ever repeated?"})
    s.act({"type": "run"})
    until(lambda: agent.says in said(s))


def test_replies_with_code_are_replaced(s, agent):
    agent.says = "Try this:\n```python\nself.seen.pop(symbol)\n```"
    s.act({"type": "message", "text": "What next?"})
    until(lambda: not s.pending)
    assert "```" not in "".join(said(s)) and len(said(s)) == 2 and len(agent.asked) == 2


def test_interview_goes_on_when_the_agent_fails(s, agent):
    agent.says = AgentError("Not signed in.")
    s.act({"type": "message", "text": "A map."})
    until(lambda: not s.pending)
    assert len(said(s)) == 2 and s.view()["trouble"] == "Not signed in."


def test_time_runs_out_and_locks_the_work(s, clock):
    clock.t += 45 * 60 + 1
    s.tick()
    assert s.view()["over"] and s.view()["left"] == 0
    clock.t += session.LATE + 1
    with pytest.raises(Refused):
        s.act({"type": "code", "problem": "stale-quotes", "text": "x"})


def test_clock_pauses_for_replies_only_in_system_design(agent, clock, tmp_path):
    f = tmp_path / "d"
    f.mkdir()
    (f / "problem.json").write_text(
        json.dumps(
            {
                "id": "d",
                "round": "design",
                "title": "T",
                "topics": ["x"],
                "prompt": "P",
                "opening": "O?",
                "facts": [],
                "probes": [],
                "hints": ["h"],
                "checklist": [],
            }
        ),
        encoding="utf-8",
    )
    d = Session.start("design", "python", [Problem(f)], agent, now=clock)
    agent.delay = 0.3
    d.act({"type": "message", "text": "How many clients?"})
    left = d.view()["left"]
    clock.t += 30
    assert d.view()["left"] == left and not d.view()["ticking"]
    until(lambda: not d.pending)
    clock.t += 10
    assert d.view()["left"] == left - 10


def reviewed(**over):
    base = {
        "summary": "ok",
        "ratings": [
            {"area": "explaining", "rating": "strong", "finding": "f", "quote": "a map from symbol to time"},
            {"area": "pushback", "rating": "weak", "finding": "f", "quote": "I never said this at all"},
        ],
        "checklist": [{"n": 0, "seen": "yes", "quote": "What do you need to remember"}],
        "misses": [{"topic": "Ordering", "what": "w"}],
    }
    return json.dumps(base | over)


def test_invented_quotes_and_the_interviewers_words_are_removed(s, agent):
    s.act({"type": "message", "text": "A map from symbol to time, I think"})
    until(lambda: not s.pending)
    agent.says = lambda system, _: reviewed() if system.startswith("You review") else "Next?"
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    r = {x["area"]: x for x in s.d["report"]["ratings"]}
    assert r["Explaining"]["rating"] == "strong" and r["Response to pushback"]["rating"] is None
    assert s.d["report"]["checklist"][0]["seen"] == "no" and s.d["report"]["dropped"] == 2
    assert s.d["report"]["verdict"] == "No"  # talk cannot rescue code that never passed
    assert [m["topic"] for m in store.due("live")] == ["Ordering"]
    assert s.answers()[0]["code"] == REF


def test_starter_code_is_not_the_candidates_words(s):
    assert review.find_quote(s.d, "def onQuote(self, symbol, time):") is None


def test_unsubmitted_code_still_counts_at_the_end(s, agent):
    submit(s, REF)
    submit(s, REF)
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    assert [f["ok"] for f in s.d["finals"]] == [True, True, True]


def test_failed_review_keeps_the_test_results_and_can_be_retried(s, agent):
    submit(s, REF)
    agent.says = AgentError("Limit reached.")
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    assert s.d["finals"][0]["ok"] and s.view()["trouble"] == "Limit reached."
    agent.says = lambda system, _: reviewed() if system.startswith("You review") else "Next?"
    s.act({"type": "retry_review"})
    until(lambda: s.d["state"] == "done")
    assert s.d["report"]["summary"] == "ok"


@pytest.mark.parametrize(
    "solved,hints,talk,want", [(3, 0, 0, 3), (3, 3, 0, 2), (2, 0, 0, 2), (2, 0, -2, 1), (2, 0, 2, 3), (1, 0, 2, 1), (0, 0, 2, 0)]
)
def test_live_verdict_rules(s, solved, hints, talk, want):
    s.d["finals"] = [{"ok": i < solved} for i in range(3)]
    s.d["hints"] = [{}] * hints
    word = "strong" if talk > 0 else "weak" if talk < 0 else "good"
    assert review.verdict(s.d, {"ratings": [{"rating": word}] * 2}) == want


@pytest.mark.parametrize(("marks", "want"), [("yyyyy", 3), ("yyyyn", 3), ("yyynn", 2), ("yyyy", 3), ("yyyn", 2)])
def test_four_serious_issues_are_enough_for_the_best_review(s, marks, want):
    s.d.update(round="review", finals=[{"ok": True}], hints=[])
    assert (
        review.verdict(s.d, {"ratings": [], "issues": [{"severity": "must", "seen": "yes" if m == "y" else "no"} for m in marks]}) == want
    )


def test_untested_question_gets_no_verdict(s):
    s.d["tested"] = False
    assert review.verdict(s.d, {"ratings": []}) is None


def test_past_misses_reach_the_next_interviewer(s, agent):
    store.record_misses("old", "live", ["market data"], ["Ordering after an update"], [])
    s.act({"type": "message", "text": "Hello there"})
    until(lambda: agent.asked)
    assert "Ordering after an update" in agent.asked[-1][1]


def test_session_file_can_be_resumed_with_the_clock_where_it_was(s, clock, agent):
    clock.t += 600
    s.save()
    d = store.session(s.d["id"])
    clock.t += 9999
    again = session.Session(d, [Problem(FIX)], agent, now=clock)
    assert again.view()["left"] == 35 * 60


def test_own_input_runs_and_counts_as_evidence(s):
    s.act({"type": "code", "problem": "stale-quotes", "text": REF})
    s.act({"type": "try", "text": 'new StaleQuotes(500)\nonQuote("A", 0)\nstale(501)'})
    until(lambda: s.d["own"] and not s.busy)
    assert s.d["own"][0]["result"].endswith('stale(501)  →  ["A"]')
    assert review.find_quote(s.d, 'onQuote("A", 0)').startswith("your input")


@pytest.mark.parametrize("text", ["", "stale(1)", "new StaleQuotes(500)\nstale(now)", "new StaleQuotes(500)\nhello"])
def test_unreadable_own_input_is_explained(s, text):
    with pytest.raises(Refused, match="Type|Start|Use|Write"):
        s.act({"type": "try", "text": text})


def test_a_failed_example_names_the_first_wrong_call(s):
    s.act({"type": "code", "problem": "stale-quotes", "text": REF.replace("out.append(s)", "out.append(s + '!')")})
    s.act({"type": "run"})
    rows = until(lambda: s.d["runs"] and s.d["runs"][-1]["rows"])
    bad = [r for r in rows if not r["ok"]]
    assert bad and all(", stale(" in r["call"] and r["expected"] != r["got"] for r in bad)


@pytest.mark.parametrize("round_", ["live", "test"])
def test_without_an_agent_only_the_timed_test_gets_a_verdict(clock, round_):
    s = Session.start(round_, "python", [Problem(FIX)], None, now=clock)
    if round_ == "live":
        s.act({"type": "message", "text": "I will keep them ordered by time."})
        assert s.d["chat"][-1]["kind"] == "prepared"
    else:
        s.d["code"]["stale-quotes"] = REF
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    rep = s.d["report"]
    assert not rep["judged"] and (rep["verdict"] in review.VERDICTS if round_ == "test" else rep["verdict"] is None)


def test_own_review_brings_open_points_back_and_the_agent_can_follow(clock, agent):
    s = Session.start("live", "python", [Problem(FIX)], None, now=clock)
    s.act({"type": "message", "text": "I will keep them ordered by time."})
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    n = len(s.d["report"]["checklist"])
    with pytest.raises(Refused):
        s.act({"type": "self_review", "marks": [True]})
    s.act({"type": "self_review", "marks": [True] * (n - 1) + [False]})
    assert len(store.due("live")) == 1 and s.view()["self"][-1] is False
    assert s.answers()[0]["mine"] == s.d["code"]["stale-quotes"]
    with pytest.raises(Refused, match="No agent"):
        s.act({"type": "retry_review"})
    s.agent, agent.says = agent, json.dumps({"summary": "Fine.", "ratings": [], "checklist": [], "misses": []})
    assert s.view()["canReview"]
    s.act({"type": "retry_review"})
    until(lambda: s.d["state"] == "done")
    assert s.d["report"]["judged"] and s.d["report"]["verdict"] and not store.due("live") and s.d["self"] is None


def test_a_submission_still_being_judged_counts_when_the_interview_ends(s, monkeypatch):
    real, go = s._result, threading.Event()
    monkeypatch.setattr(s, "_result", lambda *a: (go.wait(20), real(*a))[1])
    s.act({"type": "code", "problem": "stale-quotes", "text": REF})
    s.act({"type": "submit"})
    s.act({"type": "code", "problem": "stale-quotes", "text": "broken("})
    s.act({"type": "end"})
    assert s.view()["busy"] == "review"
    go.set()
    until(lambda: s.d["state"] == "done")
    assert s.d["finals"][0]["ok"]


def test_an_answer_does_not_follow_into_the_next_stage(s, agent):
    agent.says, agent.delay = "An answer about stage one.", 3
    s.act({"type": "message", "text": "What about ties?"})
    s.act({"type": "skip"})
    until(lambda: s.pending is None)
    assert "An answer about stage one." not in said(s) and s.d["stage"] == 1


def test_quotes_from_the_example_or_the_starter_do_not_count(s):
    start = s.d["given"]["stale-quotes"]
    line = max(start.splitlines(), key=len)
    s.d["code"]["stale-quotes"] = start.replace(line, line + "  # keeps the newest quote first")
    assert review.find_quote(s.d, line) is None
    assert review.find_quote(s.d, "keeps the newest quote first")
    shown = prompts.show_case(s.problem.data["entry"], s.problem.stages[0]["examples"][0])
    text = "\n".join(x.split("→")[0].strip() for x in shown.splitlines())
    s.act({"type": "try", "text": text})
    until(lambda: s.d["own"])
    assert review.find_quote(s.d, text.splitlines()[-1]) is None


def test_the_last_keystrokes_arrive_after_the_clock_but_nothing_later(s, clock):
    clock.t += 45 * 60 + 1
    s.act({"type": "code", "problem": "stale-quotes", "text": "last = 1"})
    assert s.d["over"] and s.d["code"]["stale-quotes"] == "last = 1"
    with pytest.raises(Refused):
        s.act({"type": "submit"})
    clock.t += 10
    with pytest.raises(Refused):
        s.act({"type": "code", "problem": "stale-quotes", "text": "too late"})


def test_a_damaged_question_still_ends(s, monkeypatch):
    monkeypatch.setattr(review, "clean", lambda *a: 1 / 0)
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    assert s.view()["report"]["verdict"] is None


def test_prepared_questions_do_not_change_the_problem(clock):
    p = Problem(FIX)
    before = json.dumps(p.data)
    s = Session.start("live", "python", [p], None, now=clock)
    for _ in range(4):
        s.act({"type": "message", "text": "Go on"})
    assert json.dumps(p.data) == before and len(set(said(s))) == len(said(s))


def test_a_failed_ai_review_keeps_what_the_candidate_left_open(clock, agent):
    s = Session.start("live", "python", [Problem(FIX)], None, now=clock)
    s.act({"type": "message", "text": "I will keep them ordered by time."})
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    s.act({"type": "self_review", "marks": [False] * len(s.d["report"]["checklist"])})
    n = len(store.due("live"))
    s.agent, agent.says = agent, AgentError("Not signed in.")
    s.act({"type": "retry_review"})
    until(lambda: s.d["state"] == "done")
    assert n and len(store.due("live")) == n and s.d["self"]


def test_a_stage_that_was_never_shown_is_not_held_against_them(s, agent):
    n = len(s.problem.data["checklist"])
    marks = [{"n": i, "seen": "unreached"} for i in range(n)]
    agent.says = lambda system, _: json.dumps({"summary": "Short.", "checklist": marks}) if system == prompts.REVIEWER else "PASS"
    s.act({"type": "message", "text": "A map from symbol to time, I think"})
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    asked = next(p for system, p in agent.asked if system == prompts.REVIEWER)
    assert "never saw stage 2 or later" in asked and s.d["report"]["checklist"][0]["seen"] == "unreached"
    s.d["stage"] = 2  # every stage was shown, so nothing can be waved through
    assert review.clean(s.d, {"checklist": marks}, s.problems)["checklist"][0]["seen"] == "no"


def test_results_say_when_the_code_has_changed_since(s):
    s.act({"type": "code", "problem": "stale-quotes", "text": REF})
    s.act({"type": "run"})
    until(lambda: s.d["runs"] and not s.busy)
    assert not s.view()["problems"][0]["run"]["stale"]
    s.act({"type": "code", "problem": "stale-quotes", "text": REF + "# x"})
    assert s.view()["problems"][0]["run"]["stale"]


def test_a_topic_missed_twice_is_due_once():
    store.record_misses("a", "live", [], ["Ordering", "Costs"], [])
    store.record_misses("b", "live", [], ["ordering"], [])
    store.record_misses("c", "test", [], ["Ordering"], [])
    assert sorted((m["session"], m["topic"]) for m in store.due()) == [("a", "Costs"), ("b", "ordering"), ("c", "Ordering")]


def test_moving_on_unsolved_does_not_assume_a_working_answer(s):
    s.act({"type": "skip"})
    assert s.d["stage"] == 1 and s.d["chat"][-1]["text"].startswith("Leave the last stage as it is")
    assert s.d["chat"][-1]["text"] != s.problem.stages[1]["opening"]


def test_half_an_emoji_does_not_stop_later_saves(s):
    s.act({"type": "message", "text": "one \ud800 half"})
    s.act({"type": "code", "problem": "stale-quotes", "text": "x = '\ud83d'"})
    assert store.session(s.d["id"])["code"]["stale-quotes"] == "x = '?'"
    until(lambda: not list(store.folder("sessions").glob(".tmp-*")))  # the interviewer may be saving too


def test_only_the_tab_opened_last_can_write(s):
    s.act({"type": "here", "tab": "one"})
    s.act({"type": "here", "tab": "two"})
    assert s.view()["tab"] == "two"
    with pytest.raises(Refused, match="another tab"):
        s.act({"type": "code", "tab": "one", "problem": "stale-quotes", "text": "old"})
    s.act({"type": "code", "tab": "two", "problem": "stale-quotes", "text": "new"})
    assert s.d["code"]["stale-quotes"] == "new"


def test_what_is_typed_after_the_best_submission_cannot_make_it_worse(s):
    half = {"problem": "stale-quotes", "stage": 0, "at": 1, "ok": False, "passed": 60, "total": 90, "slow": False, "fatal": None}
    s.d["submits"] = [{**half, "passed": 10}, half]
    s.d["code"]["stale-quotes"] = "junk("
    f = s._finals()[0]
    assert (f["passed"], f["earlier"]) == (60, True)
    s.d["finals"] = [f]
    assert "earlier submission" in review.result_lines(s.d)[0]
    s.d["code"]["stale-quotes"] = REF
    assert s._finals()[0]["ok"] and not s._finals()[0].get("earlier")


def test_a_file_that_is_too_long_is_refused_and_not_cut(s):
    with pytest.raises(Refused, match="too long"):
        s.act({"type": "code", "problem": "stale-quotes", "text": "x" * 200_001})


def test_a_failed_grading_run_is_never_a_verdict(s, monkeypatch):
    s.d["round"] = "test"
    monkeypatch.setattr(s, "_result", lambda *a: 1 / 0)
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    assert s.d["report"]["verdict"] is None and s.d["finals"][0]["trouble"].startswith("ZeroDivisionError")
    assert review.verdict({**s.d, "finals": [], "tested": True}, s.d["report"]) is None


def test_a_pass_that_was_edited_afterwards_is_named_as_earlier(s):
    submit(s, REF)
    s.d.update(round="test", stage=0)
    assert not s._finals()[0].get("earlier")
    s.d["code"]["stale-quotes"] = "broken("
    assert s._finals()[0]["ok"] and s._finals()[0]["earlier"]


def test_a_save_waiting_for_the_lock_does_not_beat_a_new_tab(s):
    import threading

    s.act({"type": "here", "tab": "one"})
    out = []

    def old():
        try:
            s.act({"type": "code", "tab": "one", "problem": "stale-quotes", "text": "old"})
        except Refused as e:
            out.append(str(e))

    with s.lock:
        t = threading.Thread(target=old)
        t.start()
        t.join(0.2)
        s.act({"type": "here", "tab": "two"})
        s.act({"type": "code", "tab": "two", "problem": "stale-quotes", "text": "new"})
    t.join(5)
    assert out and s.d["code"]["stale-quotes"] == "new"


def alone(round_, lang="python"):
    p = next(p for p in load_all(SHIPPED).values() if p.round == round_)
    return Session.start(round_, lang, [p], None)


def test_a_timed_test_without_an_agent_has_a_verdict_and_no_made_up_marks():
    s = alone("test")
    s.d["code"][s.problem.id] = s.problem.source("ref", "python")
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done", 60)
    rep = s.view()["report"]
    assert rep["verdict"] == "Yes" and rep["judged"] is False and not s.d["tutor"]
    assert "Only the test results" in rep["summary"]


def test_a_point_ticked_in_a_later_session_is_no_longer_due():
    for ticked in (False, True):
        s = alone("design")
        s.act({"type": "end"})
        until(lambda s=s: s.d["state"] == "done")
        n = len(s.d["report"]["checklist"])
        s.act({"type": "self_review", "marks": [True] * n, "draft": True})
        assert s.view()["self"] == [True] * n and len(store.due()) == (n if ticked else 0)
        s.act({"type": "self_review", "marks": [ticked] * n})
        assert len(store.due()) == (0 if ticked else n)


def test_without_an_agent_nothing_talks_about_one():
    s = alone("design")
    assert s.view()["problems"][0]["facts"][0]["answer"]
    for p in (p for p in load_all(SHIPPED).values() if p.round == "assist"):
        s = Session.start("assist", "python", [p], None)
        for _ in range(8):
            s._fallback("message")
        assert "assistant" not in "".join(said(s)) and said(s)[0][0].isupper()
        rep = review.build(s.d, [p], None, [])
        assert len(rep["checklist"]) >= 3 and "assistant" not in json.dumps(rep["checklist"])


def test_facts_are_only_shown_when_nobody_can_answer(agent):
    p = next(p for p in load_all(SHIPPED).values() if p.round == "design")
    assert "facts" not in Session.start("design", "python", [p], agent).view()["problems"][0]


def test_the_code_that_counted_is_the_code_shown(s):
    s.d["round"] = "test"
    s.act({"type": "code", "problem": "stale-quotes", "text": REF})
    s._snapshot("submit")
    s.d["submits"] = [
        {"problem": "stale-quotes", "stage": 0, "ok": True, "passed": 9, "total": 9, "slow": False, "fatal": None, "code": _mark(REF)}
    ]
    s.act({"type": "code", "problem": "stale-quotes", "text": "junk"})
    s.d["finals"], s.d["state"] = s._finals(), "done"
    assert s.answers()[0]["mine"] == REF


def test_locked_tests_say_only_how_they_ended_until_the_debrief(s):
    submit(s, REF.replace("<= self.max_age", "< self.max_age"))
    item = s.view()["problems"][0]
    shown = [t["name"] for t in item["tests"]]
    assert len(shown) == 5 and len(item["run"]["rows"]) == 5 and len(item["run"]["locked"]) == 5
    assert all(set(x) == {"name", "state"} for x in item["run"]["locked"])
    assert "failed" in {x["state"] for x in item["run"]["locked"]}
    with pytest.raises(Refused):
        s.tests(0)
    p, page = s.problem, json.dumps(s.view())
    read = {prompts.show_case(p.data["entry"], c, "python", p.answering) for c in p.open_cases(0)}
    for c in s._hidden(p, 0)[:60]:
        text = prompts.show_case(p.data["entry"], c, "python", p.answering)
        assert text in read or json.dumps(text) not in page
    s.act({"type": "end"})
    until(lambda: s.d["state"] == "done")
    every = s.tests(0)
    assert every["ran"] and [g["name"] for g in every["groups"]][:5] == shown and len(every["groups"]) == 10
    assert sum(len(g["cases"]) for g in every["groups"]) == s.d["finals"][0]["total"]
    bad = next(c for g in every["groups"][5:] for c in g["cases"] if c["state"] == "failed")
    assert bad["expected"] != bad["got"] and bad["call"] and bad["text"]
    later = s.tests(1)  # a stage they never saw
    assert not later["ran"] and later["groups"][0]["cases"][0]["state"] == "not run"
    with pytest.raises(Refused):
        s.tests(99)


def test_running_shows_the_locked_tests_only_in_the_timed_test(s, agent, clock):
    s.act({"type": "run"})
    until(lambda: s.d["runs"] and not s.busy)
    assert s.d["runs"][-1]["locked"] == []
    p = next(x for x in load_all(SHIPPED).values() if x.round == "test")
    t = Session.start("test", "python", [p], agent, now=clock)
    t.act({"type": "code", "problem": p.id, "text": p.source("ref", "python")})
    t.act({"type": "run"})
    until(lambda: t.d["runs"] and not t.busy, 60)
    assert {x["state"] for x in t.d["runs"][-1]["locked"]} == {"passed"}


def test_a_program_that_stops_leaves_the_later_tests_undone():
    rows = [{"ok": True, "late": False, "error": None}]
    assert session._state(rows, 1) == "passed" and session._state(rows, 2) == "not run"
    assert session._state([*rows, {"ok": False, "late": False, "error": "Ran out of time."}], 9) == "slow"
    assert session._state([{"ok": False, "late": False, "error": "KeyError"}], 1) == "crashed"


def test_the_special_cases_are_not_all_behind_one_locked_test(agent, clock):
    p = next(x for x in load_all(SHIPPED).values() if x.round == "live" and len(x.stages[0].get("edge", [])) > 3)
    s = Session.start("live", "python", [p], agent, now=clock)
    read, hidden = p.open_cases(0), s._hidden(p, 0)
    assert not any(all(a.get(k) == b.get(k) for k in ("args", "init", "calls")) for a in read for b in hidden)
    edge = [str({k: c[k] for k in ("args", "init", "calls") if k in c}) for c in p.stages[0]["edge"]]
    hidden = [str({k: c[k] for k in ("args", "init", "calls") if k in c}) for c in s._hidden(p, 0)]
    where = [i for i, c in enumerate(hidden) if c in edge]
    assert len(where) >= len(edge) and max(where) > len(hidden) // 4


def test_a_program_that_breaks_on_a_hidden_case_keeps_the_open_results(s, monkeypatch):
    real = s._judge

    def judge(p, stage, code, cases):
        return real(p, stage, code, cases) if len(cases) == 5 else session.runner.Judged(0, len(cases), [], "Your code printed too much.")

    monkeypatch.setattr(s, "_judge", judge)
    submit(s, REF)
    run = s.view()["problems"][0]["run"]
    assert run["fatal"] is None and [r["ok"] for r in run["rows"]] == [True] * 5
    assert {x["state"] for x in run["locked"]} == {"crashed"}
    assert not s.d["submits"][-1]["ok"]


def test_a_test_that_never_ran_keeps_its_place(s):
    shown = s._shown(s.problem, 0)
    assert s._rows(shown, []) == [None] * 5
    old = {"problem": s.problem.id, "stage": 0, "code": "", "rows": [], "fatal": None, "at": 1}
    s.d["runs"].append(old)  # from before there were locked tests
    assert s.view()["problems"][0]["run"] is None

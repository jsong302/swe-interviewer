"""The AI-assisted round, on the first shipped problem of its kind."""

import pytest
from conftest import until

from swei import prompts, review, session
from swei.problems import SHIPPED, load_all
from swei.session import Refused, Session

P = next(p for p in load_all(SHIPPED).values() if p.round == "assist")
FIRST = sorted(P.files("repo", "python"))[0]


class Clock:
    t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def s(agent, clock):
    return Session.start("assist", "python", [P], agent, now=clock)


def change(name, text):
    return f"Done as asked.\n\n=== FILE {name} ===\n{text}\n=== END ===\n\nI assumed nothing else."


def ask(s, agent, says, shared=(FIRST,), text="Please add the check we spoke about"):
    agent.says = lambda system, prompt: says if system == prompts.ASSISTANT else "PASS"
    n = len(s.d["asks"])
    s.act({"type": "ask", "text": text, "shared": list(shared)})
    until(lambda: len(s.d["asks"]) == n + 2)
    return [c for c in s.d["changes"] if c["state"] == "open"]


def test_assistant_sees_only_shared_files_and_no_answers(s, agent):
    ask(s, agent, "Hello.")
    seen = next(p for system, p in agent.asked if system == prompts.ASSISTANT)
    for name, text in s.d["code"].items():
        assert (text.strip() in seen) == (name == FIRST), name
    assert P.text("repo/README.md").strip() not in seen
    assert not any(h in seen for h in P.data["hints"])


def test_interviewer_sees_the_exchange_but_not_the_answers(s, agent):
    ask(s, agent, change(FIRST, "x = 1"))
    s.act({"type": "message", "text": "I will check the limit rule first."})
    seen = until(lambda: next((p for system, p in agent.asked if system == prompts.INTERVIEWER), None))
    assert "Please add the check" in seen and "+ x = 1" in seen
    assert not any(x in seen for x in [*P.data["hints"], *P.data["checklist"]])


def test_a_change_waits_for_a_decision(s, agent, clock):
    before = s.d["code"][FIRST]
    (c,) = ask(s, agent, change(FIRST, "x = 1"))
    assert s.d["code"][FIRST] == before
    assert "===" not in s.d["asks"][-1]["text"] and "I assumed nothing else." in s.d["asks"][-1]["text"]
    clock.t += 12
    s.act({"type": "decide", "id": c["id"], "accept": True})
    assert s.d["code"][FIRST] == "x = 1\n" and c["took"] == 12
    with pytest.raises(Refused):
        s.act({"type": "decide", "id": c["id"], "accept": False})
    (c,) = ask(s, agent, change(FIRST, "x = 2"))
    s.act({"type": "decide", "id": c["id"], "accept": False})
    assert s.d["code"][FIRST] == "x = 1\n"


def test_a_change_to_an_edited_file_is_refused(s, agent):
    (c,) = ask(s, agent, change(FIRST, "x = 1"))
    s.act({"type": "code", "problem": FIRST, "text": "mine"})
    with pytest.raises(Refused, match="has changed since"):
        s.act({"type": "decide", "id": c["id"], "accept": True})
    assert s.d["code"][FIRST] == "mine"


@pytest.mark.parametrize("name", ["journal.txt", "Runner.java", ".env", "OTHER"])
def test_files_not_shared_and_odd_names_are_left_out(s, agent, name):
    name = sorted(s.d["code"])[1] if name == "OTHER" else name
    assert not ask(s, agent, change(name, "x = 1"))
    assert "left out" in s.d["asks"][-1]["text"]


def test_a_new_file_can_be_added(s, agent):
    (c,) = ask(s, agent, change("helper_rules.py", "x = 1"))
    s.act({"type": "decide", "id": c["id"], "accept": True})
    assert s.d["code"]["helper_rules.py"] == "x = 1\n"


def test_assistant_can_be_stopped(s, agent):
    agent.delay = 20
    s.act({"type": "ask", "text": "Explain this file", "shared": []})
    with pytest.raises(Refused):
        s.act({"type": "ask", "text": "And this", "shared": []})
    s.act({"type": "stop_assistant"})
    assert until(lambda: s.helping is None and s.d["asks"][-1]["text"]) == "Stopped."


def test_every_task_is_judged_on_submit(s, agent):
    agent.says = "PASS"
    s.act({"type": "submit"})
    until(lambda: len(s.d["submits"]) == 3 and not s.busy, 60)
    assert not any(x["ok"] for x in s.d["submits"])
    s.d["code"] = P.files("fixed", "python")
    s.act({"type": "submit"})
    until(lambda: len(s.d["submits"]) == 6 and not s.busy, 60)
    assert s.view()["passed"] == [True] * 3


def test_the_assistants_code_is_not_the_candidates(s, agent):
    (c,) = ask(s, agent, change(FIRST, "total_open = compute_total_open_quantity()"))
    s.act({"type": "decide", "id": c["id"], "accept": True})
    s.act({"type": "code", "problem": FIRST, "text": c["text"] + "my_own_line = check_every_rule()\n"})
    assert review.find_quote(s.d, "total_open = compute_total_open_quantity()") is None
    assert review.find_quote(s.d, "my_own_line = check_every_rule()") == "code"
    assert review.find_quote(s.d, "add the check we spoke about").startswith("to the assistant")


@pytest.mark.parametrize(
    "solved,leading,checking,want",
    [(3, "good", "good", 3), (3, "weak", "good", 2), (3, "weak", "weak", 1), (2, "strong", "strong", 3), (1, "good", "good", 1), (0, "strong", "strong", 0)],
)  # fmt: skip
def test_finished_code_is_not_enough_if_the_assistant_led(s, solved, leading, checking, want):
    s.d["finals"] = [{"ok": i < solved, "passed": 0, "total": 9} for i in range(3)]
    rep = {"ratings": [{"key": "leading", "rating": leading}, {"key": "checking", "rating": checking}]}
    assert review.verdict(s.d, rep) == want


def test_how_they_worked_counts_runs_between_accepts(s):
    s.d["asks"] = [{"who": "you", "at": 1, "text": "", "shared": []}] * 2
    s.d["changes"] = [
        {"state": "accepted", "at": 10, "took": 5},
        {"state": "accepted", "at": 10, "took": 6},
        {"state": "accepted", "at": 30, "took": 5},
        {"state": "rejected", "at": 50, "took": 1},
    ]
    s.d["runs"] = [{"at": 20}]
    said = review.how_they_worked(s.d)
    assert "2 requests" in said and "accepted 3 of its changes and rejected 1" in said and "after 1 of the 2 times" in said


def test_diffs_mark_gaps():
    old = "\n".join(str(i) for i in range(30))
    d = session.small_diff(old, old.replace("\n3\n", "\nx\n").replace("\n25\n", "\ny\n"))
    assert ["-", "3"] in d and ["+", "y"] in d and d.count(["@", ""]) == 1


@pytest.mark.parametrize(
    "name,text",
    [("extra.py", "import os\n"), ("util.test.py", "x = 1\n"), ("os.py", "x = 1\n"), (FIRST.upper().replace(".PY", ".py"), "x = 1\n")],
)
def test_unusable_or_unsafe_files_are_left_out(s, agent, name, text):
    assert ask(s, agent, change(name, text)) == [] and "left out" in s.d["asks"][-1]["text"]


def test_a_new_file_may_use_the_others(s, agent):
    [c] = ask(s, agent, change("extra.py", f"import {FIRST[:-3]}\n"))
    s.act({"type": "decide", "id": c["id"], "accept": True})
    assert "extra.py" in s.d["code"]


def test_the_page_opens_a_file_that_exists(agent):
    for lang in P.langs:
        item = Session.start("assist", lang, [P], agent).view()["problems"][0]
        assert item["file"] in item["files"]


def test_without_an_agent_the_prepared_questions_are_used():
    s = Session.start("assist", "python", [P], None)
    s.act({"type": "message", "text": "I will read the README first."})
    assert s.d["chat"][-1]["text"] in P.data["probes"]

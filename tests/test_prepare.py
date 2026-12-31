"""Turning an agent's files into a problem, with a scripted agent in place of a real one."""

from pathlib import Path

import pytest
from conftest import FakeAgent

from swei import prepare, prompts, runner
from swei.problems import SHIPPED, Problem, ProblemError, load_all

FIX = Path(__file__).parent / "fixtures" / "stale-quotes"
ASSIST = next(p for p in load_all(SHIPPED).values() if p.round == "assist")
needs_java = pytest.mark.skipif(runner.java_version() is None, reason="no JDK")


def test_only_the_wanted_languages_are_shown():
    text = prepare.as_text(FIX, ["python", "cpp"])
    assert "=== ref.cpp ===" in text and "=== ref.py ===" in text and "=== problem.json ===" in text
    assert "Ref.java" not in text


def test_files_of_every_round_survive_the_trip(tmp_path):
    langs = [x for x in ASSIST.langs if x != "cpp"]
    prepare.save_files(prepare.as_text(ASSIST.path, langs), tmp_path)
    p = Problem(tmp_path)
    for lang in langs:
        assert {n: t.strip() for n, t in p.files("repo", lang).items()} == {n: t.strip() for n, t in ASSIST.files("repo", lang).items()}
    assert p.text("repo/README.md") and list(tmp_path.glob("wrong/*/stage")) and list(tmp_path.glob("slow/*/stage"))


@pytest.mark.parametrize("name", ["../evil.py", "/tmp/evil.py", "repo/python/../../evil.py", "notes.txt", "wrong/a/b/c.py"])
def test_names_outside_the_contract_are_ignored(tmp_path, name):
    with pytest.raises(ProblemError):
        prepare.save_files(f"=== {name} ===\nx = 1\n", tmp_path / "in")
    assert not list(tmp_path.rglob("evil.py"))


def test_code_that_reaches_out_is_refused(tmp_path):
    with pytest.raises(ProblemError, match="refused"):
        prepare.save_files("=== ref.py ===\nimport os\n", tmp_path)
    with pytest.raises(ProblemError, match="refused"):  # a file of the repo cannot stand in for a standard module
        prepare.save_files("=== repo/python/os.py ===\nx = 1\n=== repo/python/desk.py ===\nimport os\n", tmp_path)


@needs_java
def test_a_whole_preparation(monkeypatch):
    monkeypatch.setattr("swei.check.AGREE_CASES", 60)
    agent, job = FakeAgent(), prepare.Job("paste")
    files = prepare.as_text(FIX, ["python", "java"])
    broken = files.replace("if now - t <= self.max_age", "if now - t < self.max_age", 1)
    sent = iter([broken, files])
    agent.says = lambda system, prompt: (
        f"```python\n{Problem(FIX).source('ref', 'python')}\n```" if system == prepare.SOLVER else next(sent)
    )
    prepare.make(job, agent, round_="live", lang="python", partner="java", wording="Which quotes are old?", origin="pasted")
    assert job.state == "ready", job.reason
    p = prepare.library()[job.result["problem"]]
    assert p.langs == ["python", "java"] and p.data["origin"] == "pasted"
    writer = [q for s, q in agent.asked if s == prepare.WRITER]
    assert len(writer) == 2 and "A check failed" in writer[1]
    solver = next(q for s, q in agent.asked if s == prepare.SOLVER)
    assert Problem(FIX).data["stages"][0]["hints"][0] not in solver and prompts.wording(p, 2, "python") in solver

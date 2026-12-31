import shutil
from pathlib import Path

import pytest

from swei import runner
from swei.check import check
from swei.problems import Problem, ProblemError

FIX = Path(__file__).parent / "fixtures" / "stale-quotes"
needs_java = pytest.mark.skipif(runner.java_version() is None, reason="no JDK")


@pytest.fixture
def copy(tmp_path):
    return Problem(Path(shutil.copytree(FIX, tmp_path / "p")))


@needs_java
def test_good_problem_passes():
    seen = []
    check(Problem(FIX), lambda s, st: seen.append((s, st)), count=300)
    assert [s for _, s in seen] == ["running", "done"] * 4


@needs_java
@pytest.mark.parametrize(
    "name,old,new,why",
    [
        ("Ref.java", "<= maxAge", "< maxAge", "java reference disagrees"),
        ("simple.py", "> self.max_age", ">= self.max_age", "simple solution"),
        ("wrong/boundary.py", "< self.max_age", "<= self.max_age", "do not catch"),
        ("model.md", "Removing", "", None),
    ],
)
def test_each_gate_catches_its_fault(copy, name, old, new, why):
    f = copy.path / name
    f.write_text(f.read_text().replace(old, new))
    if why is None:
        return check(copy, count=50)
    with pytest.raises(ProblemError, match=why):
        check(copy, count=300)


@needs_java
def test_fast_answer_posing_as_slow_is_caught(copy):
    (copy.path / "slow.py").write_text("# stage: 2\n" + (copy.path / "ref.py").read_text())
    with pytest.raises(ProblemError, match="inside the time limit"):
        check(copy, count=50)

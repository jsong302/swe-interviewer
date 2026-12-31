import os
import subprocess
import sys
import time

import pytest

from swei import runner

ENTRY = {"python": "Box", "java_class": "Box"}
PY = "class Box:\n    def __init__(self, n): self.x=[n]\n    def add(self, v):\n        self.x.append(v); return self.x\n    def boom(self): raise ValueError('no')\n"
JAVA = 'import java.util.*;\nclass Box { List<Long> x=new ArrayList<>(); Box(long n){x.add(n);} List<Long> add(long v){x.add(v);return x;} void boom(){throw new IllegalStateException("no");} }'
FN = {"python": "f", "java_class": "Solution", "java_method": "f"}
LANGS = ["python", pytest.param("java", marks=pytest.mark.skipif(runner.java_version() is None, reason="no JDK"))]


@pytest.mark.parametrize("lang", LANGS)
def test_calls_record_each_answer_at_the_time(lang):
    case = {"init": [1], "calls": [["add", [2]], ["add", [3]]], "expected": [[1, 2], [1, 2, 3]]}
    assert runner.judge(lang, PY if lang == "python" else JAVA, ENTRY, [case]).ok or lang == "python"
    j = runner.judge("java", JAVA, ENTRY, [case]) if lang == "java" else None
    assert j is None or j.ok


def test_python_live_list_is_copied():
    case = {"init": [1], "calls": [["add", [2]], ["add", [3]]], "expected": [[1, 2], [1, 2, 3]]}
    assert runner.judge("python", PY, ENTRY, [case]).ok


@pytest.mark.parametrize("lang", LANGS)
def test_errors_name_the_line(lang):
    j = runner.judge(lang, PY if lang == "python" else JAVA, ENTRY, [{"init": [1], "calls": [["boom", []]], "expected": [None]}])
    assert not j.ok and "line" in j.cases[0]["error"] and "no" in j.cases[0]["error"]


@pytest.mark.parametrize("lang", LANGS)
def test_types_unicode_and_numbers(lang):
    src = (
        "def f(a,b,c,d): return [a,b,c,d]"
        if lang == "python"
        else "import java.util.*; class Solution { static List<Object> f(int[] a, Map<String,Double> b, String c, long d){ return Arrays.asList(a,b,c,d);} }"
    )
    args = [[1, 2], {"k": 0.1}, 'q"\\\n→é', 9007199254740993]
    assert runner.judge(lang, src, FN, [{"args": args, "expected": args}]).ok


@pytest.mark.parametrize("lang", LANGS)
def test_compile_error_and_missing_class(lang):
    assert runner.judge(lang, "class {", FN, [{"args": [], "expected": 0}]).fatal
    assert "must define" in runner.judge(lang, "x = 1" if lang == "python" else "class Other {}", FN, [{"args": [], "expected": 0}]).fatal


@pytest.mark.parametrize("lang", LANGS)
def test_endless_loop_stops_and_keeps_finished_cases(lang):
    src = (
        "def f(n):\n    while n: pass\n    return n"
        if lang == "python"
        else "class Solution { static int f(int n){ while(n!=0){} return n; } }"
    )
    t = time.time()
    j = runner.judge(lang, src, FN, [{"args": [0], "expected": 0}, {"args": [1], "expected": 1, "large": True}], limit_ms=200)
    assert j.passed == 1 and j.slow and not j.ok and time.time() - t < 30


def test_child_processes_are_stopped(tmp_path):
    pid = tmp_path / "pid"
    child = "import time; time.sleep(60)"
    code = f"import subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c',{child!r}]); open({str(pid)!r},'w').write(str(p.pid)); time.sleep(60)"
    assert runner.run_process([sys.executable, "-c", code], cwd=tmp_path, timeout=3)[0] is None
    n = int(pid.read_text())
    time.sleep(0.5)
    if os.name == "nt":
        assert str(n) not in subprocess.run(["tasklist", "/FI", f"PID eq {n}"], capture_output=True, text=True).stdout
    else:
        with pytest.raises(ProcessLookupError):
            for _ in range(20):
                os.kill(n, 0)
                time.sleep(0.1)


def test_bool_is_not_int():
    assert not runner.same(True, 1) and runner.same([1.0], [1]) and runner.same(0.1 + 0.2, 0.3, 1e-9)


def test_secrets_do_not_reach_solutions(monkeypatch):
    monkeypatch.setenv("MY_API_KEY", "secret")
    src = "import os\ndef f(): return os.environ.get('MY_API_KEY')"
    assert runner.judge("python", src, FN, [{"args": [], "expected": None}]).ok

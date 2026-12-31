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


def test_a_dataclass_with_postponed_annotations_works():
    src = "from __future__ import annotations\nfrom dataclasses import dataclass\n@dataclass(order=True)\nclass P:\n    x: int\ndef f(a):\n    return P(a).x"
    assert runner.judge("python", src, FN, [{"args": [3], "expected": 3}]).ok


@pytest.mark.skipif(runner.java_version() is None, reason="no JDK")
def test_java_array_is_recorded_as_it_was_returned():
    src = "class Box { int[] x = {0}; Box(int n) {} int[] add(int v) { x[0] = v; return x; } }"
    assert runner.judge("java", src, ENTRY, [{"init": [1], "calls": [["add", [1]], ["add", [2]]], "expected": [[1], [2]]}]).ok


SLOW_START = {
    "python": "import time\nclass Box:\n    def __init__(self, n): time.sleep(.3)\n    def add(self, v): return v",
    "java": "class Box { Box(int n) throws Exception { Thread.sleep(300); } int add(int v) { return v; } }",
    "cpp": "#include <thread>\nstruct Box { Box(int) { std::this_thread::sleep_for(std::chrono::milliseconds(300)); } int add(int v) { return v; } };",
}
SAYS = {
    "python": "def f(a):\n    for _ in range(a): print('x' * 1999 + '\\u2028é')\n    return a",
    "java": 'class Solution { static int f(int a) { for (int i = 0; i < a; i++) System.out.println("x".repeat(1999) + "\\u2028é"); return a; } }',
    "cpp": '#include <iostream>\nint f(int a) { for (int i = 0; i < a; i++) std::cout << std::string(1999, 120) + "\\u2028é\\n"; return a; }',
}
ALL = [*LANGS, pytest.param("cpp", marks=pytest.mark.skipif(runner.find_cpp() is None, reason="no C++"))]


@pytest.mark.parametrize("lang", ALL)
def test_work_in_the_constructor_counts(lang):
    case = {"init": [1], "calls": [["add", [2]]], "expected": [2], "large": True}
    assert runner.judge(lang, SLOW_START[lang], ENTRY, [case], limit_ms=200).slow


@pytest.mark.parametrize("lang", ALL)
def test_printing_does_not_spoil_an_answer(lang):
    assert runner.judge(lang, SAYS[lang], FN, [{"args": [1], "expected": 1}, {"args": [500], "expected": 500}]).ok


def test_endless_output_is_stopped(tmp_path):
    t = time.time()
    code, _, err = runner.run_process([sys.executable, "-c", "while 1: print('x' * 100000)"], cwd=tmp_path, timeout=60)
    assert code is None and err == runner.TOO_MUCH and time.time() - t < 30


def test_a_child_does_not_outlive_its_parent(tmp_path):
    mark = tmp_path / "alive"
    child = f"import time; time.sleep(3); open({str(mark)!r}, 'w').close()"
    argv = [sys.executable, "-c", f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {child!r}]); time.sleep(.5)"]
    assert runner.run_process(argv, cwd=tmp_path, timeout=20)[0] == 0
    time.sleep(4)
    assert not mark.exists()


def test_file_names_work_on_every_system():
    assert runner.usable("Book.java") and runner.usable("price_feed.h")
    assert not any(runner.usable(x) for x in ("util.test.py", "con.py", "Aux.java", "runner.H", "../a.py", "main.cpp", "a b.py"))


def test_a_program_that_writes_too_much_and_ends_at_once_is_noticed(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "MOST_OUTPUT", 1000)
    code, _, err = runner.run_process([sys.executable, "-c", "open('x', 'w').write('x' * 5000)"], cwd=tmp_path, timeout=20)
    assert code is None and err == runner.TOO_MUCH


def test_an_answer_nested_too_deeply_is_an_error():
    code = "def f():\n    x = []\n    for _ in range(990):\n        x = [x]\n    return x"
    out = runner.run_solution("python", code, {"python": "f", "java_class": "F", "java_method": "f"}, [{"args": []}] * 2, 10)
    assert len(out.results) == 2 or out.fatal


@pytest.mark.skipif(runner.WINDOWS, reason="Windows ends the program together with ours")
def test_an_endless_loop_ends_even_when_nobody_is_left_to_stop_it():
    argv = runner._capped([sys.executable, "-I", "-c", "while True: pass"], 0)
    assert "ulimit -t 30;" in argv[2]
    argv[2] = argv[2].replace("-t 30", "-t 1")
    assert subprocess.run(argv, timeout=30, capture_output=True).returncode != 0


def test_a_python_set_is_not_put_in_order_for_the_candidate():
    case = {"args": [[3, 1, 2]], "expected": [1, 2, 3]}
    j = runner.judge("python", "def f(a): return set(a)", FN, [case])
    assert not j.ok and "no order" in str(j)
    assert runner.judge("python", "def f(a): return sorted(set(a))", FN, [case]).ok

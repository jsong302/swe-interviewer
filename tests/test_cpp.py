"""The C++ runner works out parameter types from the solution, so these cover the shapes code comes in."""

import pytest

from swei import runner

pytestmark = pytest.mark.skipif(runner.find_cpp() is None, reason="no C++20 compiler")

BOOK = """#include <cstdio>
#include <iostream>
#include <map>
#include <optional>
#include <string>
#include <vector>
using namespace std;
struct Json {};  // our own names must not clash with a candidate's
class Book {
    long long n = 0;
    map<string, long long> m;
public:
    explicit Book(long long start) : n(start) {}
    Book(long long s, const string& name, vector<int> v) : n(s) { m[name] = v.size(); }
    void add(const string& s, long long q) { m[s] += q; cout << "add " << s << "\\n"; printf("p\\n"); }
    optional<long long> get(string_view s) const { auto i = m.find(string(s)); if (i == m.end()) return nullopt; return i->second; }
    vector<pair<string, long long>> all() noexcept { return {m.begin(), m.end()}; }
    const map<string, long long>& live() const { return m; }
    double half(int x) { return x / 2.0; }
    int at(int i) { vector<int> v(3); return v[i]; }
    void bad() { throw runtime_error("no good"); }
private:
    int hidden() { return 1; }
};"""
ENTRY = {"java_class": "Book"}
FN = {"java_class": "T", "java_method": "total"}


def run(source, entry, *cases, timeout=5):
    return runner.run_solution("cpp", source, entry, list(cases), timeout)


def calls(*c, init=(1,)):
    return {"init": list(init), "calls": [list(x) for x in c]}


def test_types_text_and_output():
    odd = 'né\n"q\U0001f600'
    a, b = run(
        BOOK,
        ENTRY,
        calls(["add", [odd, 5]], ["get", [odd]], ["get", ["x"]], ["all", []], ["live", []], ["half", [3]]),
        calls(["live", []], ["add", ["z", 1]], ["live", []], init=(3, "k", [1, 2])),
    ).results
    assert a["got"] == [None, 5, None, [[odd, 5]], {odd: 5}, 1.5]
    assert a["stdout"] == f"add {odd}\np\n" and b["stdout"] == "add z\np\n"
    assert b["got"] == [{"k": 2}, None, {"k": 2, "z": 1}], "a returned reference is recorded as it was at the time"


def test_mistakes_are_named_and_a_crash_keeps_earlier_cases():
    r = run(
        BOOK,
        ENTRY,
        calls(["bad", []]),
        calls(["missing", []]),
        calls(["hidden", []]),
        calls(["all", []], init=()),
        calls(["add", ["x"]]),
        calls(["add", ["x", 1.5]]),
        calls(["at", [7]]),
        calls(["all", []]),
    ).results
    said = [x["error"] for x in r]
    assert said[0] == "std::runtime_error: no good"
    assert "define one public missing" in said[1] and "define one public hidden" in said[2]
    assert "constructor with 0 parameters" in said[3] and "add must take 1 parameter" in said[4]
    assert "does not fit" in said[5]
    assert "crashed" in said[6] and len(r) == 7


def test_functions_take_vectors_by_reference():
    code = "#include <vector>\nusing namespace std;\nlong long total(vector<int>& a, const vector<vector<int>>& b) { long long s = 0; for (int x : a) s += x; for (auto& r : b) for (int x : r) s += x; return s; }"
    assert run(code, FN, {"args": [[1, 2], [[3], [4]]]}).results[0]["got"] == 10


def test_endless_loop_stops_after_finished_cases():
    out = run("int total(int a) { volatile int x = a; while (x) {} return 7; }", FN, {"args": [0]}, {"args": [1]}, timeout=1)
    assert out.timed_out and [r["got"] for r in out.results] == [7]


def test_compile_errors_speak_only_of_the_candidates_code():
    out = run("int total(int a) {\n    return b\n}", FN, {"args": [1]})
    assert "solution.cpp:2" in out.fatal and "main.cpp" not in out.fatal and "swei" not in out.fatal
    assert run("int totl(int a) { return 1; }", FN, {"args": [1]}).fatal == "Your code must define total, exactly as in the signature."


def test_several_files():
    repo = {
        "book.h": '#pragma once\n#include "util.h"\nstruct Book { int f(int x); };',
        "book.cpp": '#include "book.h"\nint Book::f(int x) { return twice(x); }',
        "util.h": "#pragma once\ninline int twice(int x) { return 2 * x; }",
    }
    out = run(repo, {**ENTRY, "cpp_file": "book.h"}, calls(["f", [4]], init=()))
    assert out.results[0]["got"] == [8]

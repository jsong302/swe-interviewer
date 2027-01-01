import pytest

from swei.codefilter import java_problems, python_problems
from swei.problems import SHIPPED

GOOD_PY = "from collections import deque\nimport heapq\n\nclass A:\n    def __init__(self):\n        self.q = deque()\n"
GOOD_JAVA = 'import java.util.*;\nimport java.util.concurrent.atomic.AtomicLong;\nimport static java.util.stream.Collectors.toList;\nclass A { String s = "File Runtime"; long t = System.nanoTime(); }'


def test_ordinary_code_passes():
    assert python_problems(GOOD_PY) == [] and java_problems(GOOD_JAVA) == []


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "from subprocess import run",
        "open('x')",
        "eval('1')",
        "().__class__.__bases__",
        "import json\njson.codecs.sys.modules",
        "__builtins__",
        "getattr(1, 'x')",
        "from random import _os",
        "from logging import FileHandler",
        "from logging import FileHandler as F",
        "import logging.handlers",
        "from json import codecs",
        "import json\njson.codecs.open('x')",
        "import socket",
        "def f(:",
    ],
)
def test_python_reaching_out_is_refused(code):
    assert python_problems(code)


@pytest.mark.parametrize(
    "code",
    ["import java.io.*;", "import java.net.Socket;", "import java.nio.file.Files;", "class A { void f() { Runtime.getRuntime(); } }", "class A { void f() { System.exit(1); } }",
     "class A { java.io.File f; }", "class A { Object o = getClass(); }", "class A { void f() { new ProcessBuilder(); } }", "class A { int \\u0066; }", "class A { void f() { System . getenv(); } }"],
)  # fmt: skip
def test_java_reaching_out_is_refused(code):
    assert java_problems(code)


def test_shipped_problems_would_pass_the_same_filter():
    from swei.codefilter import problems_in

    for f in SHIPPED.rglob("*"):
        if f.suffix in (".py", ".java") and f.stem.lower() not in ("snippet", "program"):  # these are only shown
            local = {x.stem for x in f.parent.glob("*.py")} if f.parent.name == "python" else set()
            for base in ("repo", "fixed"):
                local |= {x.stem for x in (f.parents[1].parent / base / "python").glob("*.py")} if f.parent.name == "python" else set()
                local |= {x.stem for x in (f.parents[2].parent / base / "python").glob("*.py")} if f.parent.name == "python" else set()
            # This question is about the Python feature that is usually built with these, and people have read its code.
            fine = {"it uses getattr", "it uses setattr", "it uses __dict__"} if "checked-order-fields" in f.parts else set()
            assert set(problems_in(f.name, f.read_text(encoding="utf-8"), local)) <= fine, f


def test_logging_is_allowed_but_not_to_files():
    assert python_problems("import logging\nlogging.getLogger('x').info('hi')") == []
    assert python_problems("import logging\nlogging.FileHandler('x')")
    assert java_problems("import java.util.logging.Logger;\nimport java.io.IOException;\nclass A {}") == []
    assert java_problems("import java.util.logging.*;\nclass A { Object o = new FileHandler(); }")


def test_cpp_filter():
    from swei.codefilter import cpp_problems

    fine = '#pragma once\n#include <map>\n#include "book.h"\nstruct A { std::map<int, int> open; void remove(int k) { open.erase(k); } };  // system("x")\n'
    assert cpp_problems(fine, {"book.h"}) == []
    for bad in (
        "#include <fstream>\n",
        "#include <unistd.h>\n",
        '#include "/etc/passwd"\n',
        "#define A system\n",
        'int f() { return std::system("ls"); }',
        'int f() { return std::remove("a.txt"); }',
        'auto f = fopen("a", "w");',
        "sys\\\ntem(0);",
        "extern int x;",
    ):
        assert cpp_problems(bad), bad

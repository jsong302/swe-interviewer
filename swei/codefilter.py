"""Refuses agent-written code that reaches for files, the network or other programs.

A filter, not a sandbox: it stops accidents and obvious abuse, and a determined author could get past it."""

from __future__ import annotations

import ast
import importlib
import re
import sys
from collections.abc import Iterable
from functools import cache
from pathlib import Path
from types import ModuleType

PY_MODULES = set(
    "__future__ abc array bisect collections contextlib copy dataclasses datetime decimal enum fractions functools heapq itertools "
    "json logging math numbers operator queue random re statistics string textwrap threading time types typing uuid".split()
)
PY_NAMES = set(
    "open exec eval compile input breakpoint globals locals vars getattr setattr delattr help memoryview __import__ __builtins__ __loader__ __spec__".split()
)
PY_DUNDER = set(
    "__init__ __name__ __post_init__ __repr__ __str__ __eq__ __ne__ __lt__ __le__ __gt__ __ge__ __hash__ __len__ __iter__ __next__ __contains__ "
    "__getitem__ __setitem__ __delitem__ __enter__ __exit__ __call__ __bool__ __add__ __sub__ __mul__ __neg__ __slots__ __doc__".split()
)
JAVA_IMPORT = re.compile(
    r"^java\.io\.(Unchecked)?IOException$|^java\.(util(\.(function|stream|concurrent|regex|logging)(\.(atomic|locks))?)?|math|time(\.\w+)?|text)\.(\*|[A-Z]\w*)(\.\w+|\.\*)?$"
)
JAVA_BANNED = re.compile(
    r"\b(Runtime|Process|ProcessBuilder|ProcessHandle|ClassLoader|SecurityManager|ServiceLoader|Scanner|Class|Module|ModuleLayer|MethodHandles?|"
    r"File|Files|Path|Paths|Socket|ServerSocket|URL|URI|HttpClient|Unsafe|InheritableThreadLocal|native|sun|jdk|javax|com|org|reflect|getClass|FileHandler|SocketHandler|LogManager)\b"
)
JAVA_SYSTEM = re.compile(
    r"\bSystem\s*\.\s*(?!(out|err|nanoTime|currentTimeMillis|arraycopy|identityHashCode|lineSeparator|Logger|getLogger)\b)\w+"
)
JAVA_LITERALS = re.compile(r'"""[\s\S]*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'|//[^\n]*|/\*[\s\S]*?\*/')


@cache
def _reached() -> set[str]:
    """What must not be taken from an allowed module: the ways to files and programs, and every other module it happens to hold."""
    out = set(
        "FileHandler basicConfig handlers modules gi_frame f_globals f_builtins tb_frame cr_frame ag_frame sys os builtins _sys _os io _io".split()
    )
    for m in PY_MODULES:
        held = vars(importlib.import_module(m)).items()
        out |= {k for k, v in held if isinstance(v, ModuleType) and v.__name__.split(".")[0] not in PY_MODULES}
    return out


def python_problems(source: str, local: set[str] = frozenset()) -> list[str]:  # type: ignore[assignment]
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as e:
        return [f"it does not parse ({e})"]
    bad = []
    for n in ast.walk(tree):
        mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or "."] if isinstance(n, ast.ImportFrom) else []
        bad += [f"it imports {m}" for m in mods if m.split(".")[0] not in PY_MODULES and m not in local]
        name = n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else None
        if isinstance(n, ast.Name) and name in PY_NAMES or name and name.startswith("__") and name.endswith("__") and name not in PY_DUNDER:
            bad.append(f"it uses {name}")
        if isinstance(n, ast.Attribute) and name in _reached():
            bad.append(f"it uses {name}")
        if isinstance(n, ast.ImportFrom) and n.module not in local:
            bad += [f"it imports {a.name}" for a in n.names if a.name in _reached() | PY_NAMES | {"*"}]
        if isinstance(n, ast.Import):
            bad += [f"it imports {a.name}" for a in n.names if set(a.name.split(".")[1:]) & _reached()]
    return bad


def java_problems(source: str) -> list[str]:
    if "\\u" in source:
        return ["it hides characters with \\u"]
    code = JAVA_LITERALS.sub(' "" ', source)
    bad = []
    for m in re.finditer(r"\bimport\s+(?:static\s+)?([\w.*\s]+);", code):
        name = re.sub(r"\s", "", m.group(1))
        if not JAVA_IMPORT.match(name):
            bad.append(f"it imports {name}")
    body = re.sub(r"\bimport\s[^;]*;", "", code)
    bad += [f"it uses {m.group(0)}" for m in JAVA_BANNED.finditer(body)]
    bad += ["it uses " + "".join(m.group(0).split()) for m in JAVA_SYSTEM.finditer(body)]
    bad += [f"it names {m.group(0)} directly" for m in re.finditer(r"\bjava\s*\.\s*(?!util\b|math\b|time\b|text\b)\w+", body)]
    return bad


CPP_HEADERS = set(
    "algorithm any array atomic bit bitset cassert cctype charconv chrono climits cmath compare concepts condition_variable cstddef cstdint cstdio cstdlib "
    "cstring deque exception format forward_list functional initializer_list iomanip ios iostream iterator limits list map memory mutex numbers numeric "
    "optional ostream queue random ranges ratio semaphore set shared_mutex span sstream stack stdexcept string string_view thread tuple type_traits "
    "typeinfo unordered_map unordered_set utility valarray variant vector version".split()
)
# Only what the allowed headers can reach. Names such as open, remove and signal are ordinary in trading code.
CPP_BANNED = re.compile(
    r"\b(system|_?popen|exec[lv]p?e?|v?fork|_exit|quick_exit|atexit|getenv|setenv|putenv|_?f(re|d)?open|FILE|tmpfile|tmpnam|rdbuf|f?scanf|getchar|cin|"
    r"[io]?fstream|filebuf|filesystem|asm|syscall|dlopen|dlsym|mmap|extern|swei|__(?!FILE__|LINE__)\w+)\b|\b(remove|rename)\s*\(\s*\"\""
)
CPP_LITERALS = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'|//[^\n]*|/\*[\s\S]*?\*/')


def cpp_problems(source: str, local: set[str] = frozenset()) -> list[str]:  # type: ignore[assignment]
    if re.search(r'\\\r?\n|\\u|\?\?[=/\'()!<>-]|%:|\bu?8?[LuU]?R"', source):
        return ["it uses spellings that hide code"]
    bad, rest = [], []
    for line in source.splitlines():
        m = re.match(r"\s*#\s*(.*)", line)
        if not m:
            rest.append(line)
            continue
        inc = re.match(r'include\s*(?:<([\w.]+)>|"([\w.]+)")\s*(//.*)?$', m.group(1))
        if inc and (inc.group(1) in CPP_HEADERS or inc.group(2) in local) or re.match(r"pragma once\s*$", m.group(1)):
            continue
        bad.append(f"it uses #{m.group(1)[:60]}")
    code = CPP_LITERALS.sub(' "" ', "\n".join(rest))
    return bad + [f"it uses {m.group(0)}" for m in CPP_BANNED.finditer(code)]


def own_modules(names: Iterable[str]) -> set[str]:
    """What a program of several files may import: its own modules and headers."""
    return {Path(n).stem if n.endswith(".py") else Path(n).name for n in names} - set(sys.stdlib_module_names)


def problems_in(name: str, source: str, local: set[str] = frozenset()) -> list[str]:  # type: ignore[assignment]
    """`local` names the program's own modules, for a program of several files."""
    return (
        python_problems(source, local - {"sys", "os"})
        if name.endswith(".py")
        else java_problems(source)
        if name.endswith(".java")
        else cpp_problems(source, local)
        if name.endswith((".h", ".cpp"))
        else []
    )

"""Refuses agent-written code that reaches for files, the network or other programs.

A filter, not a sandbox: it stops accidents and obvious abuse, and a determined author could get past it."""

from __future__ import annotations

import ast
import re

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


def python_problems(source: str) -> list[str]:
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as e:
        return [f"it does not parse ({e})"]
    bad = []
    for n in ast.walk(tree):
        mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or "."] if isinstance(n, ast.ImportFrom) else []
        bad += [f"it imports {m}" for m in mods if m.split(".")[0] not in PY_MODULES]
        name = n.id if isinstance(n, ast.Name) else n.attr if isinstance(n, ast.Attribute) else None
        if isinstance(n, ast.Name) and name in PY_NAMES or name and name.startswith("__") and name.endswith("__") and name not in PY_DUNDER:
            bad.append(f"it uses {name}")
        if isinstance(n, ast.Attribute) and name in (
            "FileHandler",
            "basicConfig",
            "handlers",
            "modules",
            "gi_frame",
            "f_globals",
            "f_builtins",
            "tb_frame",
            "cr_frame",
            "sys",
            "os",
        ):
            bad.append(f"it uses {name}")
        if isinstance(n, ast.ImportFrom):
            bad += [f"it imports {a.name}" for a in n.names if a.name in ("sys", "os", "builtins", "_sys", "_os") or a.name == "*"]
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


def problems_in(name: str, source: str) -> list[str]:
    return python_problems(source) if name.endswith(".py") else java_problems(source) if name.endswith(".java") else []

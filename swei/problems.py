"""Loads problems and builds their tests. The format is described in docs/PROBLEMS.md."""

from __future__ import annotations

import difflib
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from typing import Any

from . import runner

SHIPPED = Path(__file__).parent.parent / "problems"
ROUNDS = {
    "live": "Live coding",
    "test": "Timed online test",
    "review": "Debug and code review",
    "design": "System design",
    "assist": "AI-assisted coding",
    "language": "Language questions",
    "talk": "Discussion",
}
KINDS = ("explain", "predict", "code")  # of language questions
MANY = ("language", "talk")  # rounds of several short questions, each opened when the candidate gets to it
NO_CODE = ("design", "talk")  # rounds without a programming language
TALKS = 4  # questions in a discussion
NEW = tuple(r for r in ROUNDS if r not in MANY)  # rounds that an agent may write a question for
MINUTES = {"live": 45, "test": 75, "review": 30, "design": 45, "assist": 60, "language": 20, "talk": 30}
LANGS = ("python", "java", "cpp")
NAMES = {"python": "Python", "java": "Java", "cpp": "C++"}
FILES = {"python": ("py",), "java": ("java",), "cpp": ("h", "cpp")}


def lang_of(name: str) -> str:
    """The language of a file, or an empty string."""
    return next((k for k, v in FILES.items() if name.rpartition(".")[2] in v), "")


RANDOM_CASES = 200
# What a candidate can filter by. Broad on purpose: a topic must not say how to solve a problem.
TOPICS = (
    "Java", "Python", "C++",
    "Data structures", "Algorithms", "Object-oriented design", "Performance", "Concurrency", "Networking", "Databases and storage",
    "Distributed systems", "System design", "Debugging", "Code review", "Large codebases", "Parsing text", "Numbers and rounding",
    "Software design", "Testing and delivery", "Security", "Working in a team",
)  # fmt: skip
USUAL = {
    "live": "Data structures",
    "test": "Algorithms",
    "review": "Debugging",
    "design": "System design",
    "assist": "Large codebases",
    "talk": "Software design",
}  # a language question is about its language
OPEN = 5  # tests of each stage that the candidate can read
OPEN_SEED = 10**9 + 7  # no session draws its hidden cases with this one


class ProblemError(Exception):
    """The problem itself is broken. The message must not reveal the solution; `detail` may, and is
    only for whoever writes the problem."""

    def __init__(self, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.detail = detail


@dataclass
class Problem:
    path: Path
    _cases: dict[Any, list[dict[str, Any]]] = field(default_factory=dict, repr=False, compare=False)
    _open: dict[tuple[int, str], list[dict[str, Any]]] = field(default_factory=dict, repr=False, compare=False)

    @cached_property
    def data(self) -> dict[str, Any]:
        return json.loads((self.path / "problem.json").read_text(encoding="utf-8"))

    @property
    def id(self) -> str:
        return self.data["id"]

    @property
    def round(self) -> str:
        return self.data["round"]

    @property
    def kind(self) -> str:
        """Of a short question: explain, predict (what a program prints) or code. Empty in the other rounds."""
        return self.data["kind"] if self.round == "language" else "explain" if self.round == "talk" else ""

    @property
    def spoken(self) -> bool:
        """Whether the opening question, hints and follow-ups belong to the whole problem and not to a stage."""
        return self.round in ("design", "assist", *MANY)

    @property
    def stages(self) -> list[dict[str, Any]]:
        return self.data.get("stages", [])

    @property
    def topics(self) -> list[str]:
        """Programming concepts, the main one first. A question from before there was a fixed list gets the usual one of its round."""
        return [t for t in self.data.get("topics") or [] if t in TOPICS] or [USUAL.get(self.round) or NAMES[self.langs[0]]]

    @property
    def tol(self) -> float:
        return float(self.data.get("tol", 0))

    def text(self, name: str) -> str:
        p = self.path / name
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def points(self, lang: str) -> list[dict[str, str]]:
        """The checklist, without what does not apply to this language."""
        all_ = [c if isinstance(c, dict) else {"point": c} for c in self.data["checklist"]]
        return [{"area": c.get("area", ""), "point": self.local(c["point"], lang)} for c in all_ if lang in (c.get("languages") or LANGS)]

    def local(self, text: str, lang: str) -> str:
        """Our own wording with the names and values of one language."""
        null = {"python": "`None`", "java": "null", "cpp": "`std::nullopt`"}[lang]
        text = re.sub(r"\bnull \(`None` in Python\)", null, text)
        text = re.sub(r"(`\w+`(?: and `\w+`)*) \((`\w+`(?: and `\w+`)*) in Python\)", r"\2" if lang == "python" else r"\1", text)
        text = re.sub(r"(`[a-z]+(?:_[a-z]+)+`) / (`[a-z]+[A-Z]\w*`)", r"\1" if lang == "python" else r"\2", text)
        if lang == "java" or self.round in ("language", *NO_CODE):
            return text
        names = {"true": "True", "false": "False", "null": "None", **self._renamed} if lang == "python" else {"null": "std::nullopt"}
        own = lambda m: re.sub(r"\b[a-z]\w*", lambda w: names.get(w[0], w[0]), m[0]) if m[0][0] == "`" else null  # noqa: E731
        return re.sub(r"`[^`\n]+`|\bnull\b", own, text)

    @cached_property
    def answering(self) -> set[str]:
        """The methods that return something. For the others an example shows no result."""
        given = {m for s in self.stages for m in re.findall(r"(\w+)\([^)]*\) -> (?!None)", s.get("signatures", {}).get("python", ""))}
        if self.round == "language" and self.langs != ["python"]:
            text = "\n".join(x for s in self.stages for x in s.get("signatures", {}).values())
            return {name for kind, name in re.findall(r"([\w>\]]+)[&*]? (\w+)\(", text) if kind != "void"}
        code = self.files("repo", "python").get(self.entry_file("python"), "") if self.round == "assist" else ""
        return given | set(re.findall(r"def (\w+)\([^)]*\) -> (?!None)", code))

    @cached_property
    def _renamed(self) -> dict[str, str]:
        """Names that the Python code writes with underscores and the other languages do not."""
        shown = [s.get("signatures", {}).get("python", "") for s in self.stages] + [str(self.data.get("starter", {}).get("python", ""))]
        shown += [t for _, t in (self.data.get("review") or {}).get("diff", {}).get("python", [])]
        shown += [self.source("broken", "python"), *self.files("repo", "python").values()]
        words = set(re.findall(r"\b[a-z]\w*", "\n".join(shown)))
        camel = {re.sub(r"_(\w)", lambda m: m[1].upper(), w): w for w in words if "_" in w}
        return {k: w for k, w in camel.items() if k not in words}

    def source(self, stem: str, lang: str) -> str:
        """ref, simple, slow, broken, change or fixed in a language. Java files are capitalised."""
        return self.text(f"{stem.capitalize()}.java" if lang == "java" else f"{stem}.{FILES[lang][-1]}")

    @property
    def langs(self) -> list[str]:
        """The languages it can be answered in."""
        return self.data.get("languages") or [x for x in LANGS if self.round in NO_CODE or self.reference(x)]

    def files(self, folder: str, lang: str) -> dict[str, str]:
        """The files of a multi-file problem: folder is repo, fixed, or an overlay such as wrong/name."""
        return {f.name: f.read_text(encoding="utf-8") for f in sorted((self.path / folder / lang).glob("*")) if lang_of(f.name) == lang}

    def entry_file(self, lang: str) -> str:
        """The file of a multi-file problem that defines what the tests call."""
        e = self.data["entry"]
        return f"{e['java_class']}.java" if lang == "java" else e[{"python": "python_file", "cpp": "cpp_file"}[lang]]

    def changes(self, lang: str) -> str:
        """What the finished repo changes, as a diff."""
        return diff_files(self.files("repo", lang), self.files("fixed", lang))

    @property
    def judge_lang(self) -> str:
        """The language whose reference gives the expected answers."""
        return "python" if self.round != "language" else self.langs[0]

    def shown(self, lang: str) -> str:
        """The code on screen of a question to explain or to predict."""
        return (
            self.source({"predict": "program", "explain": "snippet"}[self.kind], lang)
            if self.round == "language" and self.kind != "code"
            else ""
        )

    def reference(self, lang: str) -> str | dict[str, str]:
        return self.files("fixed", lang) if self.round == "assist" else self.source("ref", lang)

    def limit_ms(self, lang: str) -> float:
        return float(self.data.get("limit_ms", {}).get(lang, 2000))

    def public(self) -> dict[str, Any]:
        """What the page may know before the interview starts."""
        d = self.data
        return {
            "id": d["id"],
            "round": d["round"],
            "title": d["title"],
            "about": d.get("about") or first_sentence(d.get("prompt") or d["stages"][0]["prompt"]),
            "topics": self.topics,
            "languages": self.langs,
            "origin": d.get("origin", "shipped"),
            "label": d.get("label", ""),
            "classic": d.get("classic") is True,
        }

    def cases(self, stage: int, *, seed: int = 1, count: int = RANDOM_CASES, large: bool = True) -> list[dict[str, Any]]:
        key = (stage, seed, count, large)
        if key not in self._cases:
            self._cases[key] = self._make(*key)
        return self._cases[key]

    def open_cases(self, stage: int, lang: str = "python") -> list[dict[str, Any]]:
        """What the candidate may read during the interview: the examples, then ordinary cases up to OPEN in all."""
        if (stage, lang) not in self._open:
            ex = self.stages[stage]["examples"]
            more = [] if self.round == "assist" or self.data.get("untested") else self._ordinary(stage, lang, OPEN - len(ex))
            self._open[stage, lang] = [*ex, *more]
        return self._open[stage, lang]

    def _ordinary(self, stage: int, lang: str, n: int) -> list[dict[str, Any]]:
        """Short random cases with different answers. When there is a bug to find, only cases that do not show it."""
        s = self.stages[stage]
        try:
            drawn = self.cases(stage, seed=OPEN_SEED, count=60, large=False)[len(s["examples"]) + len(s.get("edge", [])) :]
            if self.round == "review":
                j = runner.judge(lang, self.source("broken", lang), self.data["entry"], drawn, tol=self.tol)
                drawn = [r["case"] for r in j.cases if r["ok"]]
        except (ProblemError, OSError):
            return []
        size = min(len(str(c)) for c in s["examples"])
        known, out = {str(c["expected"]) for c in [*s["examples"], *s.get("edge", [])] if "expected" in c}, []
        for c in sorted(drawn, key=lambda c: (len(str(c)) < size, len(str(c)))):
            if len(out) < n and str(c["expected"]) not in known:
                known.add(str(c["expected"]))
                out.append(c)
        return out

    def _make(self, stage: int, seed: int, count: int, large: bool) -> list[dict[str, Any]]:
        """Examples, then random cases, then a large timed one, each with `expected` from the reference."""
        ex = [dict(c, example=True) for c in self.stages[stage]["examples"]]
        edge = [dict(c) for c in self.stages[stage].get("edge", [])]
        drawn = make_cases(self.path / "gen.py", stage + 1, seed, count, False)
        if len(drawn) < count:
            raise ProblemError("The test-case maker did not make a case every time it was asked.")
        big = [dict(c, large=True) for c in make_cases(self.path / "gen.py", stage + 1, seed, 1, True)] if large else []
        todo = edge + drawn + big
        out = runner.run_solution(self.judge_lang, self.reference(self.judge_lang), self.data["entry"], todo, 60)
        if out.fatal or len(out.results) != len(todo) or any("error" in r for r in out.results):
            raise ProblemError("The reference solution did not finish every test case.")
        for c, r in zip(todo, out.results):
            if "expected" in c and not runner.same(r["got"], c["expected"], self.tol):
                raise ProblemError("The reference solution disagrees with a fixed test case.")
            c["expected"] = r["got"]
        return ex + todo


def diff_files(old: dict[str, str], new: dict[str, str]) -> str:
    return "\n".join(
        x for n in sorted(new) for x in difflib.unified_diff(old.get(n, "").splitlines(), new[n].splitlines(), n, n, lineterm="", n=2)
    )


def make_cases(gen: Path, stage: int, seed: int, count: int, large: bool) -> list[dict[str, Any]]:
    with tempfile.TemporaryDirectory(prefix="swei-", ignore_cleanup_errors=True) as tmp:
        out = Path(tmp) / "cases.jsonl"
        argv = [
            sys.executable,
            "-I",
            str(runner.HERE / "genrun.py"),
            str(gen.resolve()),
            str(stage),
            str(seed),
            str(count),
            "1" if large else "0",
            str(out),
        ]
        code, _, err = runner.run_process(argv, cwd=Path(tmp), timeout=60, env=runner.clean_env())
        if code != 0:
            raise ProblemError("The test-case maker failed.", err.strip()[-1500:] or "It ran out of time.")
        return [json.loads(x) for x in out.read_text(encoding="utf-8").split("\n") if x]


def first_sentence(text: str) -> str:
    s = re.split(r"(?<=[.?!])\s", text.strip().replace("`", ""), maxsplit=1)[0]
    return s if len(s) <= 160 else s[:157].rstrip() + "..."


def load_all(*roots: Path) -> dict[str, Problem]:
    found: dict[str, Problem] = {}
    for root in roots:
        for f in sorted(root.glob("*/problem.json")) if root.exists() else []:
            p = Problem(f.parent)
            try:
                about = p.public()  # one unreadable problem must not stop the page
                if all(isinstance(x, str) for x in (about["id"], about["title"], about["label"], about["about"])):
                    found[about["id"]] = p
            except (ValueError, LookupError, TypeError, AttributeError):
                continue
    return found


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50] or "question"

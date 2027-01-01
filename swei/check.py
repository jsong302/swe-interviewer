"""Proves a problem before anyone attempts it. Failure reasons never reveal the solution."""

from __future__ import annotations

import ast
import os
import re
import sys
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

from . import codefilter, runner
from .problems import KINDS, LANGS, MANY, NO_CODE, ROUNDS, Problem, ProblemError, lang_of
from .session import Session

AGREE_CASES = 2000
Report = Callable[[str, str], None]


def _need(ok: Any, why: str, detail: str = "") -> None:
    if not ok:
        raise ProblemError(why, detail)


def _stage_of(source: str) -> int:
    m = re.match(r"\s*(?:#|//)\s*stage:\s*(\d)", source)
    _need(m, "A planted wrong answer does not say which stage it fails.")
    return int(m.group(1)) - 1  # type: ignore[union-attr]


def _texts(v: Any, least: int, why: str) -> None:
    _need(isinstance(v, list) and len(v) >= least and all(isinstance(x, str) and x.strip() for x in v), why)


def _words(*values: Any) -> None:
    _need(all(isinstance(v, str) for v in values), "A field that should be a text is something else.")


def check_shape(p: Problem) -> None:
    """Everything needed to hold the interview and finish it is there and can be shown."""
    _parts(p)
    for lang, source in (p.data.get("starter") or {}).items() if p.round not in NO_CODE else ():
        why = codefilter.problems_in({"python": "x.py", "java": "X.java", "cpp": "x.cpp"}[lang], source)
        _need(not why, "The starter code was refused.", f"{lang}: {why[:1]}")
    Session.rehearse(p)


def _parts(p: Problem) -> None:
    d = p.data
    _need(d.get("round") in ROUNDS, "The round is not one we know.")
    _need(isinstance(d.get("title"), str) and d["title"].strip(), "It needs a title.")
    _need(isinstance(d.get("classic", False), bool), "The classic mark must be true or false.")
    _texts(d.get("topics"), 1, "It needs topics, each a short text.")
    _need(len(p.text("model.md")) > 400, "The model answer is missing or too short.")
    _need(len(d.get("checklist", [])) >= 3, "The review checklist needs at least three points.")
    for c in d["checklist"]:
        _words(c.get("point") if isinstance(c, dict) else c, c.get("area", "any") if isinstance(c, dict) else "any")
        _need(not isinstance(c, dict) or set(c.get("languages") or LANGS) <= set(LANGS), "A checklist point names an unknown language.")
    if p.spoken:
        _words(d.get("opening"))
        _texts(d.get("hints"), 1, "A hint is not a text.")
    if p.round == "design":
        _words(d.get("prompt"), *(x["ask"] for x in d.get("probes", [])))
        for k, n in (("opening", 1), ("prompt", 1), ("facts", 8), ("probes", 6), ("hints", 4), ("numbers", 3), ("checklist", 10)):
            _need(len(d.get(k, [])) >= n, f"The design question needs more in '{k}'.")
        return
    if p.round == "language":
        _need(d.get("kind") in KINDS, "The kind of question is not one we know.")
        _need(len(p.langs) == 1 and p.langs[0] in LANGS, "A language question is about one language.")
    if p.round in MANY:
        _need(len(d["hints"]) >= 2 and len(d.get("probes") or []) >= 3, "It needs two hints and three follow-ups.")
        _texts(d["probes"], 3, "A follow-up is not a text.")
        if p.kind != "code":
            _words(d.get("prompt"), d.get("output", ""))
            _need(d.get("prompt"), "The question is missing.")
            _need(p.kind == "explain" or p.shown(p.langs[0]) and d.get("output"), "The program or what it prints is missing.")
            return
        _need(len(p.stages) == 1, "It needs exactly one stage.")
    _need(p.stages, "It has no stages.")
    for entry in (d["entry"], (d.get("review") or {}).get("entry", {})):
        _need(
            all(re.fullmatch(r"[A-Za-z_]\w*(\.(py|java|h|cpp))?", str(v), re.A) for v in entry.values() if v),
            "An entry name is not a plain name.",
        )
    if p.round == "review":
        r = d.get("review") or {}
        _need(len(r.get("issues", [])) >= 3, "The change needs at least three planted problems.")
        _need(r.get("title") and r.get("context"), "The change to review is not described.")
        _words(r["title"], r["context"], *(x[k] for x in r["issues"] for k in ("title", "why")))
        for lang in p.langs:
            _need(p.source("broken", lang), f"The {lang} program to debug is missing.")
            _words(r.get("file", {}).get(lang), *(x for line in r.get("diff", {}).get(lang, []) for x in line))
            _need(r.get("diff", {}).get(lang) and r.get("file", {}).get(lang), f"The {lang} change is missing.")
    _need(p.round == "language" or "python" in p.langs and len(p.langs) > 1, "It needs Python and at least one other language.")
    if p.round == "assist":
        _need(
            d.get("opening") and len(d.get("hints", [])) >= 4 and len(d.get("probes", [])) >= 4,
            "It needs an opening question, four hints and four follow-ups.",
        )
    _need(p.round not in ("live", "assist") or len(p.stages) == 3, "This round needs three stages.")
    for s in p.stages:
        _need(s.get("prompt") and s.get("title"), "A stage has no wording.")
        _words(s["prompt"], s["title"], s.get("opening", ""), *s.get("signatures", {}).values(), *s.get("probes", []))
        _need(len(s.get("examples", [])) >= 2, "A stage needs at least two examples.")
        _texts(s.get("hints", []), 0, "A hint is not a text.")
        _need(
            p.round in ("test", "assist", "language") or (s.get("opening") and len(s.get("hints", [])) >= 3 and s.get("probes")),
            "A stage needs an opening question, three hints and follow-ups.",
        )


def _first(j: runner.Judged) -> str:
    bad = min((r for r in j.cases if not r["ok"]), key=lambda r: len(str(r["case"])), default=None)
    return f"case {bad['case']} gave {bad['got']} {bad['error'] or ''}"[:2000] if bad else ""


def _refs_agree(p: Problem, count: int) -> None:
    for i in range(len(p.stages)):
        cases = p.cases(i, seed=7, count=count)
        small = [c for c in cases if not c.get("large")]
        _need(len({str(c["expected"]) for c in small[-count:]}) > 5, f"Stage {i + 1}: the random tests almost all have the same answer.")
        for lang in p.langs:
            j = runner.judge(lang, p.reference(lang), p.data["entry"], cases, tol=p.tol, limit_ms=p.limit_ms(lang) / 2)
            _need(j.fatal is None, f"Stage {i + 1}: the {lang} reference does not run.", str(j.fatal))
            _need(not j.slow, f"Stage {i + 1}: the {lang} reference is too close to the time limit.")
            _need(j.ok, f"Stage {i + 1}: the {lang} reference disagrees on {j.total - j.passed} of {j.total} cases.", _first(j))
        j = runner.judge(p.judge_lang, p.source("simple", p.judge_lang), p.data["entry"], small, tol=p.tol)
        _need(j.ok, f"Stage {i + 1}: the simple solution does not agree with the references.", j.fatal or _first(j))


def _is_slow(p: Problem, name: str, lang: str, code: str | dict[str, str], cases: list[dict[str, Any]]) -> None:
    j = runner.judge(lang, code, p.data["entry"], cases, tol=p.tol, limit_ms=p.limit_ms(lang))
    small = [r for r in j.cases if not r["large"]]
    _need(j.fatal is None, "A slow answer does not run.", f"{name}: {j.fatal}")
    _need(all("got" in r and r["error"] is None or r["ok"] for r in small), "A slow answer stopped early.", f"{name}: {_first(j)}")
    _need(all(r["ok"] for r in small), "The slow answer is wrong, not just slow.", f"{name}: {_first(j)}")
    _need(j.slow, "A slow answer finishes inside the time limit.", name)


def _together(jobs: list[Callable[[], None]]) -> None:
    """Untimed runs only: running them side by side would spoil a time limit."""
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for done in [pool.submit(j) for j in jobs]:
            done.result()


def _wrong_fail(p: Problem) -> None:
    wrong = [f for f in sorted((p.path / "wrong").glob("*")) if lang_of(f.name)]
    _need(len(wrong) >= 3, "It needs at least three planted wrong answers.")
    jobs = []
    for f in wrong:
        src = f.read_text(encoding="utf-8")
        jobs += _must_fail(p, f.name, lang_of(f.name), _stage_of(src), src)
    _together(jobs)


def _must_fail(p: Problem, name: str, lang: str, i: int, code: str | dict[str, str]) -> list[Callable[[], None]]:
    def one(seed: int) -> None:
        j = runner.judge(lang, code, p.data["entry"], p.cases(i, seed=seed, large=False), tol=p.tol)
        _need(j.fatal is None, "A planted wrong answer does not run.", f"{name}: {j.fatal}")
        _need(not j.ok, "The hidden tests do not catch a planted wrong answer.", f"{name}, stage {i + 1}, seed {seed}")

    for seed in (1, 2, 3):  # must fail whichever seed a session draws
        p.cases(i, seed=seed, large=False)
    return [partial(one, seed) for seed in (1, 2, 3)]


def _overlays(p: Problem, kind: str) -> list[tuple[str, str, int, dict[str, str]]]:
    """(name, language, stage, whole program) for each folder of changes laid over the fixed files."""
    out = []
    for f in sorted((p.path / kind).glob("*/stage")):
        for lang in p.langs:
            part = p.files(f"{kind}/{f.parent.name}", lang)
            if part:
                out.append(
                    (
                        f"{kind}/{f.parent.name} ({lang})",
                        lang,
                        int(f.read_text(encoding="utf-8").strip()) - 1,
                        p.files("fixed", lang) | part,
                    )
                )
    return out


def _assist(p: Problem) -> None:
    readme = p.text("repo/README.md")
    _need(len(readme) > 600, "The repo needs a README that states its rules.")
    for lang in p.langs:
        repo, fixed = p.files("repo", lang), p.files("fixed", lang)
        _need(5 <= len(repo) <= (14 if lang == "cpp" else 9), f"The {lang} repo has too few or too many files.")
        _need(repo.keys() <= fixed.keys(), f"The fixed {lang} repo is missing a file.")
        if lang == "python":
            _need(not {Path(n).stem for n in fixed} & sys.stdlib_module_names, "A Python file has the name of a standard module.")
        shown = p.stages[0]["examples"]
        j = runner.judge(lang, repo, p.data["entry"], shown, tol=p.tol)
        _need(j.fatal is None, f"The {lang} repo does not run.", str(j.fatal))
        bad = sum(not r["ok"] for r in j.cases)
        _need(bad >= 2 and j.passed >= 1, f"In {lang}, at least two visible tests should fail and at least one should pass.")
        for i in (1, 2):
            _need(
                not runner.judge(lang, repo, p.data["entry"], p.cases(i), tol=p.tol, limit_ms=p.limit_ms(lang)).ok,
                f"Task {i + 1} is already done in the {lang} repo.",
            )
    wrong, slow = _overlays(p, "wrong"), _overlays(p, "slow")
    _need(
        len({w[0].split(" ")[0] for w in wrong}) >= 3 and {w[1] for w in wrong} == set(p.langs),
        "It needs at least three planted wrong answers, covering every language.",
    )
    _need({w[1] for w in slow} == set(p.langs), "It needs a slow answer in every language.")
    _together([j for name, lang, i, files in wrong for j in _must_fail(p, name, lang, i, files)])
    for name, lang, i, files in slow:
        _is_slow(p, name, lang, files, p.cases(i))


def _language(p: Problem) -> None:
    lang = p.langs[0]
    if p.kind == "explain":
        if p.shown(lang):
            wrong = runner.run_program(lang, p.shown(lang), start=False)[1]
            _need(not wrong, "The code on screen does not compile.", str(wrong))
    elif p.kind == "predict":
        for _ in range(3):  # the same every time
            out, wrong = runner.run_program(lang, p.shown(lang))
            _need(not wrong, "The program does not finish.", str(wrong))
            _need(out.rstrip("\n") == p.data["output"].rstrip("\n"), "The program does not print what the answer says.", out[:1000])
    else:
        j = runner.judge(lang, p.data["starter"][lang], p.data["entry"], p.cases(0), tol=p.tol, limit_ms=p.limit_ms(lang))
        _need(j.fatal is None and not j.ok, "The code to start from does not run, or already passes.", str(j.fatal))


def _slow_fails(p: Problem) -> None:
    slow = [f for f in sorted(p.path.glob("[sS]low*")) if lang_of(f.name)]
    _need(
        {lang_of(f.name) for f in slow} == set(p.langs) or p.round != "test" and not p.data.get("limit_ms"),
        "It needs a slow answer in every language, to prove its time limit.",
    )
    for f in slow:
        src = f.read_text(encoding="utf-8")
        i, lang = _stage_of(src), lang_of(f.name)
        cases = p.cases(i)
        _need(any(c.get("large") for c in cases), f"Stage {i + 1} has no large test.")
        _is_slow(p, f.name, lang, src, cases)


def _debug(p: Problem) -> None:
    for lang in p.langs:
        broken = p.source("broken", lang)
        _need(broken, f"The {lang} program to debug is missing.")
        cases = p.cases(0)
        j = runner.judge(lang, broken, p.data["entry"], cases, tol=p.tol, limit_ms=p.limit_ms(lang))
        _need(j.fatal is None, f"The {lang} program to debug does not run.")
        _need(any(not r["ok"] for r in j.cases if r["case"].get("example")), f"No visible example fails in {lang}.")
        _need(j.passed > 0, f"The {lang} program fails everything, so the bug is too obvious.")


def _review(p: Problem) -> None:
    r = p.data.get("review") or {}
    _need(len(r.get("issues", [])) >= 3, "The change needs at least three planted problems.")
    for lang in p.langs:
        lines = r.get("diff", {}).get(lang, [])
        _need(lines, f"The {lang} change is missing.")
        after = "\n".join(t for m, t in lines if m != "-")
        change, fixed = p.source("change", lang), p.source("fixed", lang)
        _need(
            all(t.strip() in change for m, t in lines if m != "-" and t.strip()),
            f"The {lang} change on screen is not the code that was tested.",
        )
        _need(after and fixed, f"The corrected {lang} code is missing.")
        for issue in r["issues"]:
            _need(
                issue.get("severity") in ("must", "should") and issue.get("title") and issue.get("why"),
                "A planted problem is not described.",
            )
            _need(
                all(1 <= n <= len(lines) for n in issue["lines"][lang]) and issue["lines"][lang],
                "A planted problem points at a line that does not exist.",
            )
            if "case" not in issue:
                _need(issue.get("argument"), "A planted problem has neither a failing case nor an argument.")
                continue
            c = [issue["case"]]
            good = runner.judge(lang, fixed, r["entry"], c, tol=p.tol, limit_ms=p.limit_ms(lang))
            bad = runner.judge(lang, change, r["entry"], c, tol=p.tol, limit_ms=p.limit_ms(lang))
            _need(
                good.ok,
                f"The corrected {lang} code fails the case for a planted problem.",
                f"{issue['title']}: {good.fatal or good.cases}"[:1500],
            )
            _need(
                bad.fatal is None and not bad.ok,
                f"The {lang} change passes the case meant to show a problem.",
                f"{issue['title']}: {bad.fatal or bad.cases}"[:1500],
            )
        _need(sum("case" in x for x in r["issues"]) >= 2, "At least two planted problems need a failing case.")


def _arith(expr: str) -> float:
    ops = {
        ast.Add: lambda a, b: a + b,
        ast.Sub: lambda a, b: a - b,
        ast.Mult: lambda a, b: a * b,
        ast.Div: lambda a, b: a / b,
        ast.Pow: lambda a, b: a**b,
    }

    def go(n: ast.AST) -> float:
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](go(n.left), go(n.right))
        raise ProblemError("An estimate is not plain arithmetic.")

    return go(ast.parse(expr, mode="eval").body)


def _design(p: Problem) -> None:
    for n in p.data["numbers"]:
        _need(abs(_arith(n["expr"]) - n["value"]) <= 0.01 * abs(n["value"]), "An estimate in the model answer is wrong.")
    areas = {c["area"] for c in p.data["checklist"]}
    _need({"requirements", "numbers", "design", "failures", "trade-offs"} <= areas, "The checklist does not cover all five areas.")


def check(p: Problem, report: Report = lambda step, state: None, *, count: int | None = None) -> None:
    """Raises ProblemError at the first failed check. `report(step, state)` drives the page."""
    steps: list[tuple[str, Callable[[], None]]] = [("Check it is complete", lambda: check_shape(p))]
    if p.round == "design":
        steps.append(("Check the arithmetic", lambda: _design(p)))
    elif p.round == "talk":
        pass  # nothing in it can be run
    elif p.round == "language" and p.kind != "code":
        steps.append(("Run the code on screen", lambda: _language(p)))
    else:
        steps.append(("Check that all solutions agree", lambda: _refs_agree(p, count or AGREE_CASES)))
        if p.round == "assist":
            steps.append(("Check the bugs, the wrong answers and the slow ones", lambda: _assist(p)))
        else:
            steps.append(("Check that wrong answers fail", lambda: _wrong_fail(p)))
        if p.round in ("live", "test"):
            steps.append(("Check that slow answers fail", lambda: _slow_fails(p)))
        elif p.round == "language":
            steps.append(("Check the code to start from", lambda: _language(p)))
        elif p.round == "review":
            steps += [("Check the bug shows up", lambda: _debug(p)), ("Check each planted problem", lambda: _review(p))]
    for name, fn in steps:
        report(name, "running")
        try:
            fn()
        except ProblemError:
            report(name, "failed")
            raise
        except (KeyError, TypeError, IndexError, ValueError, AttributeError, SyntaxError) as e:
            report(name, "failed")
            raise ProblemError(f"{name}: the problem files are malformed.", f"{type(e).__name__}: {e}") from e
        report(name, "done")

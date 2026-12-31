"""Proves a problem before anyone attempts it. Failure reasons never reveal the solution."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from typing import Any

from . import runner
from .problems import LANGS, ROUNDS, Problem, ProblemError

AGREE_CASES = 2000
Report = Callable[[str, str], None]


def _need(ok: Any, why: str, detail: str = "") -> None:
    if not ok:
        raise ProblemError(why, detail)


def _stage_of(source: str) -> int:
    m = re.match(r"\s*(?:#|//)\s*stage:\s*(\d)", source)
    _need(m, "A planted wrong answer does not say which stage it fails.")
    return int(m.group(1)) - 1  # type: ignore[union-attr]


def check_shape(p: Problem) -> None:
    d = p.data
    _need(d.get("round") in ROUNDS, "The round is not one of the four.")
    _need(d.get("title") and d.get("topics"), "It needs a title and topics.")
    _need(len(p.text("model.md")) > 400, "The model answer is missing or too short.")
    _need(len(d.get("checklist", [])) >= 3, "The review checklist needs at least three points.")
    if p.round == "design":
        for k, n in (("opening", 1), ("prompt", 1), ("facts", 8), ("probes", 6), ("hints", 4), ("numbers", 3), ("checklist", 10)):
            _need(len(d.get(k, [])) >= n, f"The design question needs more in '{k}'.")
        return
    _need(p.stages, "It has no stages.")
    _need(p.round != "live" or len(p.stages) == 3, "Live coding needs three stages.")
    for s in p.stages:
        _need(s.get("prompt") and s.get("title"), "A stage has no wording.")
        _need(len(s.get("examples", [])) >= 2, "A stage needs at least two examples.")
        _need(
            p.round == "test" or (s.get("opening") and len(s.get("hints", [])) >= 3 and s.get("probes")),
            "A stage needs an opening question, three hints and follow-ups.",
        )


def _first(j: runner.Judged) -> str:
    bad = min((r for r in j.cases if not r["ok"]), key=lambda r: len(str(r["case"])), default=None)
    return f"case {bad['case']} gave {bad['got']} {bad['error'] or ''}"[:2000] if bad else ""


def _refs_agree(p: Problem, count: int) -> None:
    for i in range(len(p.stages)):
        cases = p.cases(i, seed=7, count=count)
        small = [c for c in cases if not c.get("large")]
        _need(len({str(c["expected"]) for c in small}) > 5, f"Stage {i + 1}: the random tests almost all have the same answer.")
        for lang in LANGS:
            j = runner.judge(lang, p.source("ref", lang), p.data["entry"], cases, tol=p.tol, limit_ms=p.limit_ms(lang) / 2)
            _need(j.fatal is None, f"Stage {i + 1}: the {lang} reference does not run.", str(j.fatal))
            _need(not j.slow, f"Stage {i + 1}: the {lang} reference is too close to the time limit.")
            _need(j.ok, f"Stage {i + 1}: the {lang} reference disagrees on {j.total - j.passed} of {j.total} cases.", _first(j))
        j = runner.judge("python", p.source("simple", "python"), p.data["entry"], small, tol=p.tol)
        _need(j.ok, f"Stage {i + 1}: the simple solution does not agree with the references.", j.fatal or _first(j))


def _wrong_fail(p: Problem) -> None:
    wrong = [f for f in sorted((p.path / "wrong").glob("*")) if f.suffix in (".py", ".java")]
    _need(len(wrong) >= 3, "It needs at least three planted wrong answers.")
    for f in wrong:
        src = f.read_text(encoding="utf-8")
        i = _stage_of(src)
        for seed in (1, 2, 3):  # must fail whichever seed a session draws
            j = runner.judge("python" if f.suffix == ".py" else "java", src, p.data["entry"], p.cases(i, seed=seed, large=False), tol=p.tol)
            _need(j.fatal is None, "A planted wrong answer does not run.", f"{f.name}: {j.fatal}")
            _need(not j.ok, "The hidden tests do not catch a planted wrong answer.", f"{f.name}, stage {i + 1}, seed {seed}")


def _slow_fails(p: Problem) -> None:
    slow = sorted(p.path.glob("slow*.py")) + sorted(p.path.glob("Slow*.java"))
    _need(slow or not p.data.get("limit_ms"), "It sets a time limit but has no slow answer to test it.")
    for f in slow:
        src = f.read_text(encoding="utf-8")
        i, lang = _stage_of(src), "python" if f.suffix == ".py" else "java"
        cases = p.cases(i)
        _need(any(c.get("large") for c in cases), f"Stage {i + 1} has no large test.")
        j = runner.judge(lang, src, p.data["entry"], cases, tol=p.tol, limit_ms=p.limit_ms(lang))
        _need(j.fatal is None and all(r["ok"] for r in j.cases if not r["large"]), "The slow answer is wrong, not just slow.")
        _need(j.slow, "A slow answer finishes inside the time limit.")


def _debug(p: Problem) -> None:
    for lang in LANGS:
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
    for lang in LANGS:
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


def check(p: Problem, report: Report = lambda step, state: None, *, count: int = AGREE_CASES) -> None:
    """Raises ProblemError at the first failed check. `report(step, state)` drives the page."""
    steps: list[tuple[str, Callable[[], None]]] = [("Check it is complete", lambda: check_shape(p))]
    if p.round == "design":
        steps.append(("Check the arithmetic", lambda: _design(p)))
    else:
        steps.append(("Check that all solutions agree", lambda: _refs_agree(p, count)))
        steps.append(("Check that wrong answers fail", lambda: _wrong_fail(p)))
        if p.round != "review":
            steps.append(("Check that slow answers fail", lambda: _slow_fails(p)))
        else:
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
            raise ProblemError(f"{name}: the problem files are malformed ({type(e).__name__}: {e}).") from e
        report(name, "done")

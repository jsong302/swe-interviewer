"""What we promise about the built-in problems. `run.py check` proves each one; this only looks at the set."""

import re
from collections import Counter

from swei import codefilter
from swei.check import check_shape
from swei.problems import KINDS, LANGS, OPEN, SHIPPED, TOPICS, load_all


def test_every_round_has_enough_problems_in_every_language():
    found = load_all(SHIPPED)
    assert len(found) == len([p for p in SHIPPED.iterdir() if p.is_dir()])
    assert Counter(p.round for p in found.values()) == {
        "test": 24,
        "live": 18,
        "review": 12,
        "design": 12,
        "assist": 10,
        "language": 60,
        "talk": 36,
    }
    short = [(p.kind, *p.langs) for p in found.values() if p.round == "language"]
    assert Counter(short) == {(k, lang): n for k, n in zip(KINDS, (7, 6, 7), strict=True) for lang in LANGS}
    for p in found.values():
        assert p.round in ("design", "language") or set(p.langs) == set(LANGS), p.id
        assert not p.data.get("untested"), p.id


def test_every_problem_can_be_shown():
    for p in load_all(SHIPPED).values():
        check_shape(p)


def test_files_of_the_repo_pass_the_filter_for_the_assistant():
    for p in load_all(SHIPPED).values():
        for lang in p.langs if p.round == "assist" else ():
            for folder in ("repo", "fixed"):
                files = p.files(folder, lang)
                for name, text in files.items():
                    assert codefilter.problems_in(name, text, codefilter.own_modules(files)) == [], (p.id, name)


def test_the_time_limits_in_the_wording_are_the_real_ones():
    names, found = {"Python": "python", "Java": "java", "C++": "cpp"}, 0
    for p in load_all(SHIPPED).values():
        for s in p.stages if p.round != "design" else ():
            for n, name in re.findall(r"([\d.]+) seconds? in (Python|Java|C\+\+)", s["prompt"]):
                assert float(n) * 1000 == p.limit_ms(names[name]), (p.id, name)
                found += 1
    assert found


def test_every_stage_has_enough_different_tests_to_read():
    for p in load_all(SHIPPED).values():
        for i in range(len(p.stages)) if p.round not in ("design", "assist") and p.kind in ("", "code") else ():
            shown = p.open_cases(i, p.langs[0])
            assert len(shown) == OPEN == len({str({k: c.get(k) for k in ("init", "calls", "args")}) for c in shown}), (p.id, i)


def test_every_problem_has_known_topics_and_a_short_description():
    found = load_all(SHIPPED).values()
    for p in found:
        assert (p.round != "language") + 1 <= len(p.data["topics"]) <= 5 and set(p.data["topics"]) <= set(TOPICS), p.id
        assert 30 < len(p.data["about"]) <= 110 and p.data["about"].endswith("."), p.id
    assert len({p.data["about"] for p in found}) == len(found)
    assert {t for p in found for t in p.data["topics"]} == set(TOPICS)

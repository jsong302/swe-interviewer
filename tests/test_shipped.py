"""What we promise about the built-in problems. `run.py check` proves each one; this only looks at the set."""

from collections import Counter

from swei import codefilter
from swei.check import check_shape
from swei.problems import LANGS, ROUNDS, SHIPPED, load_all


def test_every_round_has_six_problems_in_every_language():
    found = load_all(SHIPPED)
    assert len(found) == len([p for p in SHIPPED.iterdir() if p.is_dir()])
    assert Counter(p.round for p in found.values()) == dict.fromkeys(ROUNDS, 6)
    for p in found.values():
        assert p.round == "design" or set(p.langs) == set(LANGS), p.id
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

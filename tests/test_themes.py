"""The colours of the page, in light and in dark."""

import re

import pytest

from swei import server, store

CSS = (server.STATIC / "app.css").read_text(encoding="utf-8")
LIGHT, AUTO, DARK = (dict(re.findall(r"--(\w+):(#\w+)", block)) for block in re.findall(r":root[^{]*\{([^}]*)\}", CSS))


def rgb(c):
    c = c[1:] if len(c) == 7 else "".join(x * 2 for x in c[1:])
    return [int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)]


def mix(a, b, share):
    return [x * share + y * (1 - share) for x, y in zip(a, b)]


def contrast(a, b):
    light = [
        sum(w * (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for w, x in zip((0.2126, 0.7152, 0.0722), c)) for c in (a, b)
    ]
    return (max(light) + 0.05) / (min(light) + 0.05)


def test_dark_is_the_same_both_ways_and_nothing_is_missing():
    assert AUTO == DARK and set(DARK) == set(LIGHT)
    used = set(re.findall(r"var\(--(\w+)\)", CSS + (server.STATIC / "app.js").read_text(encoding="utf-8")))
    assert used - {"r"} <= set(LIGHT)


@pytest.mark.parametrize("t", [LIGHT, DARK], ids=["light", "dark"])
def test_text_can_be_read(t):
    c = {k: rgb(x) for k, x in t.items()}
    pairs = [(a, b) for a in ("ink", "mut") for b in ("panel", "edit", "soft")] + [("ink", "sunk"), ("ink", "add"), ("ink", "del")]
    pairs += [("headink", "head"), ("headmut", "head"), ("selink", "sel"), ("selink", "selcode"), ("goink", "go"), ("goink", "go2")]
    pairs += [("ok", "panel"), ("ok", "add"), ("bad", "panel"), ("bad", "del"), *((f"k{i}", "edit") for i in range(1, 6))]
    assert not [(a, b, round(contrast(c[a], c[b]), 1)) for a, b in pairs if contrast(c[a], c[b]) < 4.5]
    for i in range(1, 7):
        r = c[f"c{i}"]
        assert contrast(mix(r, c["ink"], 0.7), mix(r, c["panel"], 0.16)) >= 4.5, i
        assert contrast(r, c["panel"]) >= 3 and contrast(c["mut"], mix(r, c["panel"], 0.11)) >= 4.5, i


def test_the_choices_of_the_start_page_are_kept(agent):
    app = server.App(agent)
    app.post("/api/settings", {"theme": "dark"})
    app.post("/api/settings", {"language": "cpp", "theme": "pink"})
    assert store.settings() == {"theme": "dark", "language": "cpp"} == app.home()["settings"]
    app.post("/api/settings", {"theme": ""})
    assert store.settings()["theme"] == ""

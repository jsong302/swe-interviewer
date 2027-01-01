"""Drives the real page with a fake agent, one round per process:

    uv run --with playwright python tests/browser.py live|test|review|design|assist|offline|paste|tabs|agents [screenshot folder]

Set CHROME to a browser binary if Playwright's own is not installed, or BROWSER to webkit for the engine of Safari and the Mac app."""

import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
os.environ["SWEI_HOME"] = tempfile.mkdtemp(prefix="swei-browser-")
os.environ.setdefault("FAKE_DELAY", "0.3")

from playwright.sync_api import expect, sync_playwright  # noqa: E402

expect.set_options(timeout=15_000)  # a busy computer is slow, not wrong

from swei import agents, server, store  # noqa: E402
from swei.problems import SHIPPED, load_all  # noqa: E402

round_, shots = sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else None
command = f'"{Path(sys.executable).as_posix()}" "{(HERE / "fake_agent.py").as_posix()}"'
if os.name == "nt":
    command = command.replace('"', "")
if round_ == "offline":
    agents.KNOWN.clear()  # nothing is installed
if round_ == "agents":

    class Fake(agents.Custom):
        key, label, checked, can_search, sign_in = "claude", "Claude Code", True, True, "claude auth login"

        def __init__(self, model=None):
            super().__init__(command)
            self.label = "Claude Code"

        def parse(self, out):
            if signed_out:
                raise agents.AgentError("Failed to authenticate: OAuth session expired and could not be refreshed")
            return super().parse(out)

    signed_out = [1]
    agents.KNOWN["claude"] = Fake
    agents.Codex.available = agents.Antigravity.available = lambda self: False
app = server.App(None if round_ == "offline" else agents.pick("claude") if round_ == "agents" else agents.Custom(command))
web = server.serve(app)
url = f"http://127.0.0.1:{web.server_address[1]}/#{app.key}"
OVERFLOW = "document.documentElement.scrollWidth - document.documentElement.clientWidth"

with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("BROWSER", "chromium")).launch(executable_path=os.environ.get("CHROME"))
    pg = b.new_page(
        color_scheme=os.environ.get("COLOURS", "light"), viewport={"width": 1440, "height": 860}, device_scale_factor=2 if shots else 1
    )
    errors, outside = [], []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("request", lambda r: outside.append(r.url) if "127.0.0.1" not in r.url and not r.url.startswith("data:") else None)
    pg.set_default_timeout(20000)

    def shot(name):
        assert pg.evaluate(OVERFLOW) <= 0, f"{name} is wider than the window"
        if shots:
            shots.mkdir(parents=True, exist_ok=True)
            pg.screenshot(path=shots / f"{name}.png")

    def click(name, exact=True):
        pg.get_by_role("button", name=name, exact=exact).first.click()

    def type_code(text):
        pg.locator(".cm-content").click()
        pg.keyboard.press("ControlOrMeta+a")
        pg.keyboard.insert_text(text)

    def say(text):
        pg.get_by_label("Message to the interviewer").fill(text)
        pg.keyboard.press("Enter")

    def finish(name="End interview"):
        click(name)
        pg.locator("dialog").get_by_role("button", name=name, exact=True).click()
        expect(pg.get_by_role("button", name="Show model answer")).to_be_visible(timeout=60000)

    lang = "java" if app.java and round_ in ("live", "review", "assist", "offline") else "python"
    known = {p.round: p for p in load_all(SHIPPED).values()}
    pg.goto(url)
    expect(pg.get_by_role("heading", name="What are you practising today?")).to_be_visible()
    if app.java:
        pg.get_by_role("radio", name="Java" if lang == "java" else "Python", exact=True).click()
    shot("start")

    def begin(name):
        click(name, exact=False)
        expect(pg.locator(".clock")).to_be_visible()

    if round_ == "agents":
        expect(pg.get_by_text("Claude Code is not signed in. Run this in a terminal: claude auth login")).to_be_visible()
        shot("agents-signed-out")
        pg.route("**/api/check", lambda r: r.abort())
        click("Check again")  # no answer is not a good answer
        expect(pg.get_by_text("is not signed in")).to_have_count(0)
        expect(pg.get_by_role("button", name="Check again")).to_be_visible()
        expect(pg.get_by_text("Claude Code is ready.")).to_have_count(0)
        pg.unroute("**/api/check")
        errors.clear()
        signed_out.clear()
        click("Check again")
        expect(pg.get_by_text("Claude Code is ready.")).to_be_visible()
        expect(pg.get_by_text("is not signed in")).to_have_count(0)
        assert pg.locator("#agent option:disabled").all_inner_texts() == ["Codex (not found)", "Antigravity (not found)"]
        click("Add an agent")
        expect(pg.locator("dialog")).to_contain_text("codex login")
        shot("agents-add")
        agents.Codex.available = lambda self: True
        click("Look again")
        expect(pg.get_by_text("Found. Choose it at the top.")).to_be_visible()
        assert pg.locator("#agent option:disabled").all_inner_texts() == ["Antigravity (not found)"]

    elif round_ == "live":
        begin("Start 45-minute")
        p = app.session.problem
        click("Run tests")
        expect(pg.locator(".score.bad")).to_be_visible(timeout=60000)
        for i in range(3):
            say(f"Stage {i + 1}: each call only touches the oldest entries, so it is cheap.")
            expect(pg.locator(".chat .y")).to_have_count(i + 1)
            if i == 0:
                click("Ask for a hint")
                expect(pg.locator(".hint")).to_have_count(1)
                type_code(p.source("ref", lang))
                expect(pg.locator(".tab .mut")).to_have_text("Saved")
                click("Run tests")
                expect(pg.locator(".score")).to_have_text("5 of 5 open tests passed", timeout=60000)
                expect(pg.locator(".tname")).to_have_count(10)
                pg.get_by_role("tab", name="Test 4, passed").click()
                expect(pg.locator(".tdetail .calls")).to_contain_text(p.open_cases(0)[3]["calls"][0][0])
                pg.get_by_role("tab", name="Test 7, locked, not run").click()
                expect(pg.locator(".tdetail")).to_contain_text("This test is locked")
                shot("live-tests")
                pg.get_by_role("tab", name="Try your own input").click()
                click("Run it")
                expect(pg.locator(".own .ex")).to_be_visible()
                shot("live")
                pg.reload()  # everything survives a refresh
                expect(pg.locator(".hint")).to_have_count(1)
            click("Submit stage")
            expect(pg.get_by_text(f"Stage {i + 1} passed the hidden tests")).to_be_visible(timeout=60000)
        expect(pg.get_by_role("button", name="Submit stage")).to_be_disabled()
        finish()
        expect(pg.get_by_role("heading", name="Yes", exact=True)).to_be_visible()
        assert "words nobody ever wrote" not in pg.inner_text("#app")
        expect(pg.locator(".chat .i")).to_have_count(1, timeout=20000)
        pg.get_by_label("Your answer").fill("That the oldest is always first.")
        pg.keyboard.press("Enter")
        expect(pg.locator(".chat .i")).to_have_count(2)
        shot("debrief")
        click("Show model answer")
        expect(pg.get_by_role("heading", name="Model answer: ")).to_be_visible()
        click("Save and close")
        expect(pg.get_by_text("Ordering after an update")).to_be_visible()
        store.record_misses("20200101-000000-aaaaaa", "live", [], ["First old point", "Second old point"], [])
        store.record_misses("20200101-000001-bbbbbb", "design", [], ["A design point"], [])
        pg.reload()
        expect(pg.get_by_text("A design point")).to_be_visible()
        expect(pg.get_by_text("First old point")).to_be_hidden()
        shot("work-on-next")
        pg.get_by_role("button", name="Done: A design point").click()
        expect(pg.get_by_text("A design point")).to_have_count(0)
        assert store.due("design") == []
        pg.get_by_role("button", name="Practise Live coding").click()
        expect(pg.get_by_role("radio", name="Live coding", exact=False)).to_have_attribute("aria-checked", "true")

    elif round_ == "test":
        pg.get_by_role("radio", name="Timed online test", exact=False).click()
        begin("Start 75-minute")
        a, z = app.session.problems
        type_code(a.source("ref", lang))
        pg.get_by_role("tab").nth(1).click()  # leaves before the autosave has run
        expect(pg.get_by_role("heading", name=z.data["title"])).to_be_visible()
        assert app.session.d["code"][a.id] == a.source("ref", lang)
        pg.get_by_role("tab").nth(0).click()
        click("Run tests")
        expect(pg.locator(".score")).to_have_text("10 of 10 passed", timeout=60000)
        click("Submit")
        expect(pg.get_by_text("Submitted. You can submit again")).to_be_visible(timeout=60000)
        assert "hidden tests." not in pg.inner_text("#app")
        shot("test")
        finish("Finish test")
        expect(pg.locator(".sc .ok")).to_have_count(1)
        expect(pg.get_by_text(re.compile(r"^Largest input: your code (under )?[\d.]+ m?s, model answer"))).to_have_count(1)
        for i, state in ((0, "passed"), (1, "failed|crashed")):  # solved, and never touched
            pg.get_by_text("See every test, also the locked ones").nth(i).click()
            every = pg.locator(".every").nth(i)
            every.get_by_role("tab", name=re.compile(f"^Test 7, ({state})$")).click(timeout=60000)
            expect(every.locator(".case dl").first).to_contain_text("Expected")
            shot(f"every-test-{i}")

    elif round_ == "review":
        pg.get_by_role("radio", name="Debug and code review", exact=False).click()
        begin("Start 30-minute")
        p = app.session.problem
        click("Run tests")
        expect(pg.locator(".score")).to_contain_text("passed", timeout=60000)
        shot("review-run")
        pg.get_by_role("tab", name=re.compile("^Test 5")).click()
        app.session._say("system", "Something new was said.")  # keeps open what was open
        expect(pg.get_by_text("Something new was said.")).to_be_visible()
        expect(pg.locator(".thead b")).to_have_text("Test 5")
        click("Submit fix")
        expect(pg.get_by_text("You submitted: not passed")).to_be_visible(timeout=60000)
        expect(pg.get_by_role("tab", name=re.compile("locked, (failed|crashed)")).first).to_be_visible()
        shot("review-locked")
        type_code(p.source("ref", lang))
        expect(pg.get_by_text("This is from before your last change.").first).to_be_visible()
        app.session._say("system", "An update before the change is saved.")
        expect(pg.get_by_text("An update before the change is saved.")).to_be_visible()
        pg.get_by_role("tab", name="Try your own input").click()
        expect(pg.locator(".score")).to_contain_text("before your last change")
        last = app.session.d["runs"][-1]  # as when the first example never ends
        app.session.d["runs"].append({**last, "at": last["at"] + 1, "rows": last["rows"][:1], "locked": []})
        app.session._say("system", "Another update")
        expect(pg.locator(".score")).to_contain_text("of 5 open tests passed")
        pg.get_by_role("tab", name="Tests", exact=True).click()
        pg.get_by_role("tab", name="Test 2, not run").click()
        expect(pg.get_by_text("Your program stopped before this test.")).to_be_visible()
        click("Submit fix")
        expect(pg.get_by_text("Part 2 of 2")).to_be_visible(timeout=60000)
        for i, text in ((2, "This fails when nothing traded in the window."), (6, "This gets slower through the day.")):
            pg.locator(".dl").nth(i).click()
            pg.locator(".note textarea").fill(text)
            if i == 2:
                app.session._say("system", "Something else happened")  # an update must not lose the draft
                expect(pg.get_by_text("Something else happened")).to_be_visible()
                assert pg.locator(".note textarea").input_value() == text
            click("Must fix" if i == 2 else "Should fix")
            expect(pg.locator(".note", has_text=text)).to_be_visible()
        say("The empty window first, because it stops the price feed.")
        shot("review")
        pg.locator(".dl").nth(7).click()
        expect(pg.locator(".note textarea")).to_have_value("")  # not the text of the comment before
        pg.locator(".note textarea").fill("A comment I forgot to add")
        pg.reload()
        expect(pg.locator(".note textarea")).to_have_value("A comment I forgot to add")
        click("Submit review")
        expect(pg.locator("dialog")).to_contain_text("Your comment on line 8 has not been added yet")
        click("Submit without it")
        expect(pg.get_by_text("You submitted your review with 2 comments")).to_be_visible()
        finish()
        shot("review-debrief")

    elif round_ == "tabs":
        pg.get_by_role("radio", name="Live coding", exact=False).focus()
        pg.keyboard.press("ArrowDown")
        pg.keyboard.press("Enter")
        expect(pg.get_by_role("radio", name="Timed online test", exact=False)).to_be_focused()
        expect(pg.get_by_role("radio", name="Timed online test", exact=False)).to_have_attribute("aria-checked", "true")
        pg.get_by_role("radio", name="Live coding", exact=False).click()
        paper = "getComputedStyle(document.querySelector('main > *')).backgroundColor"
        light = pg.evaluate(paper)
        pg.get_by_label("Colours").select_option("Dark")
        dark = pg.evaluate(paper)
        pg.reload()
        expect(pg.get_by_label("Colours")).to_have_value("dark")
        assert pg.evaluate(paper) == dark != light
        shot("dark")
        pg.get_by_label("Colours").select_option("Automatic colours")
        assert pg.evaluate(paper) == light
        pg.emulate_media(color_scheme="dark")
        assert pg.evaluate(paper) == dark
        pg.emulate_media(color_scheme="light")
        click("Question bank")
        every, rows = load_all(SHIPPED), pg.locator(".bank tbody tr")
        expect(rows).to_have_count(len(every))
        pg.get_by_label("Topic", exact=True).select_option("Algorithms")
        expect(rows).to_have_count(sum("Algorithms" in p.data["topics"] for p in every.values()))
        pg.get_by_label("Search the questions").fill("price RIPPLE")
        expect(rows).to_have_count(1)
        expect(pg.locator(".panel")).to_contain_text(every["price-ripple"].data["about"])
        pg.get_by_label("Search the questions").fill("no such question")
        click("Show all questions")
        expect(rows).to_have_count(len(every))
        expect(pg.get_by_label("Topic", exact=True)).to_have_value("")
        pg.get_by_label("Classic or not").select_option("classic")
        expect(rows).to_have_count(sum(p.data.get("classic") is True for p in every.values()))
        expect(rows.first).to_contain_text("Classic")
        pg.get_by_label("Classic or not").select_option("")
        click("Sort by time")
        expect(rows.first).to_contain_text("20 min")
        click("Sort by question")
        rows.first.get_by_role("button").focus()
        pg.keyboard.press("ArrowDown")
        expect(rows.nth(1).get_by_role("button")).to_be_focused()
        expect(pg.locator(".panel h1")).to_have_text(rows.nth(1).get_by_role("button").inner_text())
        pg.get_by_label("Language", exact=True).select_option("Python")
        expect(rows).to_have_count(sum(p.round == "design" or "python" in p.langs for p in every.values()))
        rows.filter(has_text="Open order exposure").click()
        shot("bank")
        click("Start in Python")
        expect(pg.get_by_text("Part 1 of 2")).to_be_visible()
        assert app.session.problem.id == "open-order-exposure"
        finish()
        click("Save and close")
        expect(rows.filter(has_text="Open order exposure").locator(".res1")).to_be_visible()
        expect(pg.get_by_role("button", name="Open review")).to_have_count(1)
        shot("bank-after")
        click("Practise")
        pg.get_by_role("radio", name="Live coding", exact=False).click()
        begin("Start 45-minute")
        pg.get_by_label("Message to the interviewer").fill("half a thought \ud800")
        type_code("# from the first tab")
        expect(pg.locator(".tab .mut").last).to_have_text("Saved")
        pg.reload()
        expect(pg.get_by_label("Message to the interviewer")).to_have_value(
            re.compile("^half a thought .$")
        )  # Safari keeps the half as it is
        pg.get_by_label("Message to the interviewer").press("Enter")
        expect(pg.locator(".chat .y")).to_have_count(1)
        pg.route("**/api/act", lambda r: r.abort() if "last words" in (r.request.post_data or "") else r.continue_())
        type_code("# last words")
        pg.wait_for_timeout(100)
        pg.reload()  # before the save has arrived
        expect(pg.locator(".cm-content")).to_contain_text("last words")
        pg.unroute("**/api/act")
        errors.clear()  # the browser reports the requests we stopped
        type_code("# from the first tab")
        expect(pg.locator(".tab .mut").last).to_have_text("Saved")
        first, pg = pg, b.new_page()
        pg.goto(url)
        expect(pg.locator(".cm-content")).to_contain_text("from the first tab")
        expect(first.get_by_text("now open in another tab")).to_be_visible()
        type_code("# from the second tab")
        expect(pg.locator(".tab .mut").last).to_have_text("Saved")
        first.get_by_role("button", name="Continue here instead").click()
        expect(first.locator(".cm-content")).to_contain_text("from the second tab")
        expect(pg.get_by_text("now open in another tab")).to_be_visible()
        pg = first
        app.session = None  # the program was started again, at the same port
        pg.reload()
        expect(pg.locator(".cm-content")).to_contain_text("from the second tab")
        pg.route("**/api/act", lambda r: r.abort() if "not yet saved" in (r.request.post_data or "") else r.continue_())
        type_code("# not yet saved")
        pg.wait_for_timeout(100)
        other = b.new_page()
        other.goto(url)
        expect(other.locator(".cm-content")).to_contain_text("from the second tab")
        expect(pg.get_by_text("had not been saved yet")).to_be_visible()
        pg.unroute("**/api/act")
        click("Continue here with what I typed last")
        expect(pg.locator(".cm-content")).to_contain_text("not yet saved")
        expect(pg.locator(".tab .mut").last).to_have_text("Saved")
        type_code("# saved by the app")
        assert pg.evaluate("saveAll()") is True and "saved by the app" in str(app.session.d["code"])
        errors.clear()
        finish()

    elif round_ == "design":
        pg.get_by_role("radio", name="System design", exact=False).click()
        begin("Start 45-minute")
        pg.get_by_label("Requirements").fill("Every client gets every message")
        os.environ["FAKE_DELAY"] = "2"
        say("How many clients are there?")
        expect(pg.get_by_text("Paused", exact=True)).to_be_visible()
        expect(pg.locator(".chat .i")).to_have_count(2)
        expect(pg.get_by_text("Paused", exact=True)).to_have_count(0)
        assert app.session.d["notes"]["Requirements"] == "Every client gets every message"
        shot("design")
        finish()

    elif round_ == "assist":
        pg.get_by_role("radio", name="AI-assisted coding", exact=False).click()
        begin("Start 60-minute")
        p = app.session.problem
        os.environ["FAKE_FILES"] = str(p.path / "fixed" / lang)
        pg.get_by_role("tab", name="README", exact=True).click()
        expect(pg.get_by_role("tab", name="README", exact=True)).to_have_attribute("aria-selected", "true")
        expect(pg.locator("main table td").first).to_be_visible()
        shot("assist-readme")
        pg.get_by_role("tab", name="Tasks", exact=True).click()
        click("Run tests")
        expect(pg.locator(".score.bad")).to_be_visible(timeout=60000)
        names = list(app.session.d["code"])
        pg.get_by_role("tab", name=names[1], exact=True).click()  # each file keeps its own text
        pg.locator(".cm:visible .cm-content").click()
        pg.keyboard.press("ControlOrMeta+End")
        pg.keyboard.insert_text("\n// my note\n" if lang == "java" else "\n# my note\n")
        pg.get_by_role("tab", name=names[0], exact=True).click()
        expect(pg.locator(".tab .mut").last).to_have_text("Saved")
        assert "my note" in app.session.d["code"][names[1]] and "my note" not in app.session.d["code"][names[0]]
        pg.get_by_role("tab", name="Assistant", exact=True).click()
        for n in ["README.md", *names]:
            pg.locator(".chips").get_by_role("button", name=n, exact=True).click()
        app.session._say("interviewer", "Which file will you read first?")
        expect(pg.get_by_role("tab", name="Interviewer, 1 new")).to_be_visible()
        pg.get_by_label("Message to the assistant").fill("Do the three tasks and keep every rule in the README.")
        pg.keyboard.press("Enter")
        pg.locator(".card").first.wait_for(timeout=30000)
        count = pg.locator(".card").count()
        shot("assist-proposal")
        for i in range(count):
            pg.locator(".card").nth(i).get_by_role("button", name="Review").click()
            if i == 0:
                shot("assist-diff")
            click("Accept")
            expect(pg.locator(".card").nth(i).get_by_text("Accepted")).to_be_visible()
        changed = next(c for c in app.session.d["changes"])
        pg.get_by_role("tab", name=changed["file"], exact=True).click()
        assert changed["text"].splitlines()[0] in pg.locator(".cm:visible .cm-content").inner_text()
        assert not pg.get_by_text("my note").count(), "the accepted file should replace the open editor's text"
        click("Submit")
        expect(pg.get_by_text("3 of 3 tasks passed")).to_be_visible(timeout=120000)
        pg.reload()
        expect(pg.locator(".card")).to_have_count(count)
        pg.get_by_role("tab", name="Interviewer", exact=False).click()
        say("The limit rule lives in two files, so I checked both.")
        expect(pg.locator(".chat .y").first).to_be_visible()
        shot("assist")
        finish()
        expect(pg.get_by_text("1 request to the assistant")).to_be_visible()
        click("Show model answer")
        expect(pg.get_by_role("heading", name="What the model changes")).to_be_visible()
        shot("assist-debrief")

    elif round_ == "language":
        pg.get_by_role("radio", name="Language questions", exact=False).click()
        assert not pg.get_by_role("radio", name="Generate new").count()
        begin("Start 20-minute")
        s = app.session
        expect(pg.get_by_text("Question 1 of 6").first).to_be_visible()
        for i, p in enumerate(s.problems):
            expect(pg.get_by_role("heading", name=p.data["title"], exact=True)).to_be_visible()
            if i < 5:
                assert s.problems[i + 1].data["title"] not in pg.inner_text("#app")
            say(f"For question {i + 1} I would first say what the language promises.")
            expect(pg.locator(".chat .y")).to_have_count(i + 1)
            if p.kind == "predict":
                box = pg.get_by_label("What does it print?")
                box.fill(p.data["output"] if i == 1 else "nothing at all")
            elif p.kind == "code" and i == 2:
                type_code(p.source("ref", lang))
                click("Submit")
                expect(pg.get_by_text("Submitted. You can submit again")).to_be_visible(timeout=60000)
            shot(f"language-{i + 1}")
            if i < 5:
                click("Next question")
        expect(pg.get_by_role("button", name="Next question")).to_have_count(0)
        pg.get_by_role("tab", name="Question 2", exact=True).click()
        expect(pg.get_by_label("What does it print?")).to_have_value(s.problems[1].data["output"])
        assert pg.evaluate("closeAll()") is True and not app.stopping.is_set()  # not during an interview
        finish()
        assert [f["ok"] for f in s.d["finals"]] == [False, True, True, False, False, False]
        expect(pg.locator(".sc .ok").first).to_have_text("Right")
        expect(pg.get_by_role("heading", name="It prints")).to_have_count(1)
        pg.get_by_text("What a strong candidate does").click()
        expect(pg.locator("details h3")).to_have_count(6)
        shot("language-debrief")
        click("Show model answer")
        expect(pg.locator(".ans")).to_have_count(6)
        shot("language-answers")

    elif round_ == "talk":
        pg.get_by_role("radio", name="Discussion", exact=False).click()
        shot("talk-start")
        assert not pg.get_by_role("radio", name="Generate new").count() and not pg.get_by_role("radio", name="Java", exact=True).count()
        begin("Start 30-minute")
        s = app.session
        for i, p in enumerate(s.problems):
            expect(pg.get_by_text(f"Question {i + 1} of 4").first).to_be_visible()
            expect(pg.get_by_role("heading", name=p.data["title"], exact=True)).to_be_visible()
            assert not pg.locator(".cm").count() and not pg.get_by_role("button", name="Run", exact=False).count()
            if i < 3:
                assert s.problems[i + 1].data["title"] not in pg.inner_text("#app")
            say(f"For question {i + 1} I would first ask who has to live with it.")
            expect(pg.locator(".chat .y")).to_have_count(i + 1)
            shot(f"talk-{i + 1}")
            if i == 2:
                break
            click("Next question")
        finish()
        pg.get_by_text("What a strong candidate does").click()
        expect(pg.locator("details h3")).to_have_count(3)
        shot("talk-debrief")
        click("Show model answer")
        expect(pg.locator(".ans")).to_have_count(3)
        expect(pg.locator(".ans .said")).to_have_text(
            [f"For question {i + 1} I would first ask who has to live with it." for i in range(3)]
        )
        shot("talk-answers")
        agents.pick = lambda *a, **k: None  # the agent is gone when they come back to read it again
        app.use(None)
        pg.reload()
        pg.get_by_role("button", name="Open", exact=True).first.click()
        expect(pg.get_by_text("none is available now")).to_be_visible()
        assert not pg.get_by_label("Your answer").is_visible()

    elif round_ == "offline":
        expect(pg.get_by_text("No AI agent was found")).to_be_visible()
        pg.get_by_role("radio", name="Debug and code review", exact=False).click()
        begin("Start 30-minute")
        p = app.session.problem
        type_code(p.source("ref", lang))
        click("Submit fix")
        expect(pg.get_by_text("Part 2 of 2")).to_be_visible(timeout=60000)
        pg.locator(".dl").nth(11).click()
        pg.locator(".note textarea").fill("a thought about line twelve")
        line = p.data["review"]["issues"][0]["lines"][lang][0]
        pg.locator(".dl").nth(line - 1).click()
        expect(pg.locator(".note textarea")).to_have_value("" if line != 12 else "a thought about line twelve")
        pg.locator(".note textarea").fill("This one is wrong in the first case.")
        click("Must fix")
        if line != 12:
            click("Submit review")
            click("Go back")
            pg.locator(".dl").nth(11).click()
            expect(pg.locator(".note textarea")).to_have_value("a thought about line twelve")
            click("Cancel")
        click("Submit review")
        finish()
        expect(pg.get_by_role("heading", name="Your own review")).to_be_visible()
        expect(pg.get_by_text("Your comment on line").first).to_be_visible()
        pg.locator(".tick input").first.check()
        click("Save my review")
        expect(pg.get_by_text("will come back")).to_be_visible()
        shot("offline-debrief")
        click("Show model answer")
        expect(pg.get_by_role("heading", name="Your code")).to_be_visible()
        for name, start in (
            ("System design", "Start 45-minute"),
            ("AI-assisted coding", "Start 60-minute"),
            ("Timed online test", "Start 75-minute"),
            ("Language questions", "Start 20-minute"),
            ("Discussion", "Start 30-minute"),
        ):
            pg.reload()
            pg.get_by_role("radio", name=name, exact=False).click()
            begin(start)
            if name == "System design":
                click("Ask for a hint")
                pg.get_by_text("Answers to your questions").click()
                pg.locator(".fact summary").first.click()
                expect(pg.locator(".fact p").first).to_be_visible()
            elif name == "AI-assisted coding":
                assert not pg.get_by_role("tab", name="Assistant").count()
            shot(f"offline-{name[:6].strip()}")
            finish("Finish test" if name == "Timed online test" else "End interview")
            expect(pg.get_by_role("button", name="Save my review")).to_be_visible()
            assert not pg.get_by_label("Your answer").is_visible()
            shot(f"offline-{name[:6].strip()}-debrief")
        app.use(agents.Custom(command))  # an agent is available again
        pg.reload()
        click("Save and close") if pg.get_by_role("button", name="Save and close").count() else None
        pg.get_by_role("button", name="Open", exact=True).first.click()
        held = []  # the page hears nothing until the review is finished
        pg.route("**/api/session?*", held.append)
        pg.reload()
        pg.get_by_role("button", name="Open", exact=True).first.click()
        expect(pg.get_by_role("heading", name="Your own review")).to_be_visible()
        click("Get the AI review now")
        for _ in range(300):
            if app.session.d["state"] == "done" and app.session.d["report"]["judged"]:
                break
            pg.wait_for_timeout(100)
        held.pop().continue_()
        pg.wait_for_timeout(300)
        pg.unroute("**/api/session?*")
        expect(pg.get_by_text("Our own judgement")).to_be_visible(timeout=30000)

    elif round_ == "paste":
        pg.get_by_role("radio", name="Paste my own").click()
        pg.get_by_label("Your question").fill("Prices arrive one at a time. Return the average of the last k prices.")
        shot("paste")
        click("Check this question")  # the fake agent cannot write a problem, so this must fail cleanly
        if app.java:
            expect(pg.get_by_text("The agent did not send any files.")).to_be_visible(timeout=40000)
        click("Back")
        expect(pg.get_by_role("heading", name="What are you practising today?")).to_be_visible()
        assert pg.get_by_role("radio", name="Search online").is_disabled()
        for answer, kept in (("Go back", "the last k prices"), ("Replace mine", "From the agent")):
            app.question = "From the agent"
            pg.reload()
            pg.locator("dialog").get_by_role("button", name=answer, exact=True).click()
            expect(pg.get_by_label("Your question")).to_have_value(re.compile(kept))
            assert not app.question
            click("Back")

    for w in (800, 390):
        pg.set_viewport_size({"width": w, "height": 850})
        assert pg.evaluate(OVERFLOW) <= 0, f"wider than a {w} px window"
    if shots:
        pg.screenshot(path=shots / f"{round_}-390.png")
    assert not errors, errors
    assert not outside, f"the page contacted {outside}"
    b.close()
print(round_, "ok")

import http.client
import json
import socket
import sys
import time

import pytest

from swei import agents, prompts, server

HTML = "text/html; charset=utf-8"


@pytest.fixture
def web(agent):
    app = server.App(agent)
    s = server.serve(app)
    port = s.server_address[1]

    def ask(path, body=None, *, key=app.key, host=None, origin=None, kind="application/json"):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        head = (
            {"Host": host or f"127.0.0.1:{port}", "Content-Type": kind}
            | ({"X-Swei-Key": key} if key else {})
            | ({"Origin": origin} if origin else {})
        )
        c.request("GET" if body is None else "POST", path, None if body is None else json.dumps(body), head)
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, (json.loads(data) if r.headers["Content-Type"].startswith("application/json") else data), r

    ask.port, ask.app = port, app
    yield ask
    s.shutdown()
    s.server_close()


def test_only_this_computer_with_the_secret(web):
    assert web("/api/home")[0] == 200
    assert web("/api/home", key=None)[0] == 403
    assert web("/api/home", key="wrong")[0] == 403
    assert web("/api/home", host="evil.example")[0] == 403  # a name that was pointed at 127.0.0.1
    assert web("/api/home", origin="https://evil.example")[0] == 403
    assert web("/api/home", origin=f"http://127.0.0.1:{web.port}")[0] == 200
    assert web("/", host="evil.example")[0] == 403


def test_static_files_and_nothing_else(web):
    code, body, r = web("/", key=None)
    assert code == 200 and r.headers["Content-Type"] == HTML and b"app.js" in body and web.app.key.encode() not in body
    assert web("/editor.js", key=None)[2].headers["Content-Type"].startswith("text/javascript")
    for p in ("/../session.py", "/..%2fsession.py", "/%2e%2e/session.py", "/nothing"):
        assert web(p)[0] == 404


def test_bad_requests_are_refused(web):
    assert web("/api/start", {"round": "live"})[0] == 409
    assert web("/api/act", {"type": "end"})[0] == 409
    assert web("/api/start", {}, kind="text/plain")[0] == 400
    assert web("/api/nothing")[0] == 404


def test_problem_choice_prefers_unseen_then_oldest(web):
    app = web.app
    first = app.choose("live", "python", 1)[0]
    from swei.session import Session

    Session.start("live", "python", [first], None)
    assert all(app.choose("live", "python", 1)[0].id != first.id for _ in range(5))


def test_a_change_from_a_program_with_windows_line_ends_is_recognised(tmp_path):
    (tmp_path / "crlf.py").write_text(
        "import sys\nsys.stdin.read()\nsys.stdout.buffer.write(b'Done.\\r\\n=== FILE a.py ===\\r\\nx = 1\\r\\n=== END ===\\r\\n')\n"
    )
    said = agents.Custom(f"{sys.executable} {tmp_path / 'crlf.py'}").ask("s", "p").text
    assert prompts.CHANGE.findall(said) == [("a.py", "x = 1\n")]


def test_starting_looks_nothing_up_on_the_network(monkeypatch):
    def never(*a):
        raise AssertionError("looked up a name")

    for name in ("getfqdn", "gethostbyaddr", "gethostbyname"):
        monkeypatch.setattr(socket, name, never)
    s = server.serve(server.App(None))
    assert s.server_address[1] == s.server_port
    s.shutdown()


def test_custom_command_agent_is_labelled_unverified(fake_command):
    a = agents.Custom(fake_command if sys.platform != "win32" else fake_command.replace('"', ""))
    assert not a.checked and not a.can_search
    assert a.ask("Be brief.", "Hello").text.startswith("What does that cost")


def test_cancel_stops_a_slow_agent(fake_command, monkeypatch):
    import threading

    monkeypatch.setenv("FAKE_DELAY", "20")
    a = agents.Custom(fake_command if sys.platform != "win32" else fake_command.replace('"', ""))
    stop = threading.Event()
    threading.Timer(0.5, stop.set).start()
    t = time.time()
    with pytest.raises(agents.AgentError, match="Cancelled"):
        a.ask("", "Hello", cancel=stop)
    assert time.time() - t < 5


def test_tool_use_is_noticed():
    claude = '{"type":"assistant","message":{"content":[{"type":"tool_use","name":"Read"}]}}\n{"type":"result","result":"hi"}'
    codex = '{"type":"item.completed","item":{"type":"command_execution"}}\n{"type":"item.completed","item":{"type":"agent_message","text":"hi","phase":"final_answer"}}'
    agy = '{"event":"step_update","step_update":{"step_type":"tool","tool_name":"read_file"}}\n{"event":"result","result":{"status":"SUCCESS","response":"hi"}}'
    for a, out, tool in (
        (agents.Claude(), claude, "Read"),
        (agents.Codex(), codex, "command_execution"),
        (agents.Antigravity(), agy, "read_file"),
    ):
        r = a.parse(out)
        assert r.text == "hi" and r.tools == [tool]


def test_a_question_from_the_chat_waits_for_the_page(web):
    web("/api/question", {"text": " Return the average. "})
    assert web("/api/home")[1]["question"] == "Return the average."
    web("/api/question", {"text": ""})
    assert web("/api/home")[1]["question"] == ""


def test_a_language_without_its_tools_is_refused(web):
    web.app.cpp = None
    status, body, _ = web("/api/start", {"round": "live", "language": "cpp"})
    assert status == 409 and "C++" in body["error"]


def test_an_address_opens_the_page_once(web):
    assert web("/api/once", {}, key=None)[0] == 403
    once = web("/api/once", {})[1]["once"]
    assert web("/api/enter", {"once": once}, key=None, origin="https://evil.example")[0] == 403
    assert web("/api/enter", {"once": "once.wrong"}, key=None)[0] == 403
    assert web("/api/enter", {"once": once}, key=None)[1] == {"key": web.app.key}
    assert web("/api/enter", {"once": once}, key=None)[0] == 403


def test_reopening_a_session_joins_the_review_already_running(web, agent):
    agent.says = lambda *a: time.sleep(1.5) or "{}"
    v = web("/api/start", {"round": "design", "language": "python"})[1]
    web("/api/act", {"type": "message", "text": "I would start with the numbers."})
    web("/api/act", {"type": "end"})
    first = web.app.session
    web("/api/start", {"round": "design", "language": "python"})
    web("/api/act", {"type": "end"})
    web("/api/open", {"id": v["id"]})
    assert web.app.session is first


def test_codex_without_a_tool_list_is_refused(monkeypatch):
    monkeypatch.setattr(agents, "run_process", lambda *a, **k: (None, "", ""))
    monkeypatch.setattr(agents.Codex, "_known", None)
    with pytest.raises(agents.AgentError, match="tools"):
        agents.Codex()._features()
    assert agents.Codex._known is None

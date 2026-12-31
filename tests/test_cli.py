"""The commands, in a process of their own as a user runs them."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from swei import agents, cli, store

ROOT = Path(__file__).parent.parent


def swei(*args, **kw):
    env = os.environ | {"PATH": os.path.dirname(sys.executable)} if kw.pop("bare", False) else os.environ
    return subprocess.run(
        [sys.executable, str(ROOT / "run.py"), *args], capture_output=True, text=True, encoding="utf-8", timeout=120, env=env, **kw
    )


@pytest.fixture
def stopped():
    yield
    swei("stop")


@pytest.mark.parametrize("raw", ["Café?".encode(), "\ufeffCafé?".encode(), "Café?".encode("utf-16"), "Café?".encode("cp1252")])
def test_question_files_from_any_system_are_read(tmp_path, raw):
    (tmp_path / "q.txt").write_bytes(raw)
    assert cli._read_question(str(tmp_path / "q.txt")) == "Café?"


def test_bad_options_are_explained_and_start_nothing(tmp_path):
    (tmp_path / "q.txt").write_text("  \n")
    assert "empty" in swei("start", "--no-open", "--question", str(tmp_path / "q.txt")).stderr
    assert "could not be read" in swei("start", "--no-open", "--question", str(tmp_path / "none.txt")).stderr
    assert swei("start", "--no-open", "--port", "80").returncode == 2
    assert "Nothing is running" in swei("stop").stdout


def test_start_reuses_a_current_server_and_replaces_an_outdated_one(stopped, tmp_path):
    first = swei("start", "--no-open").stdout
    assert "http://127.0.0.1:" in first and swei("start", "--no-open").stdout == first
    (tmp_path / "q.txt").write_text("Find the highest price of the last minute.")
    swei("start", "--no-open", "--question", str(tmp_path / "q.txt"))
    info = store.read(cli._state())
    assert cli._call(info, "/api/home")["question"].startswith("Find the highest")
    store.write(cli._state(), {**info, "build": "older"})
    assert swei("start", "--no-open").stdout != first
    assert store.read(cli._state())["pid"] != info["pid"]


def test_an_agent_that_is_not_there_is_named(stopped):
    out = swei("start", "--no-open", "--agent", "codex", bare=True).stdout
    assert "`codex` was not found" in out and "http://" in out
    assert json.dumps(cli._call(store.read(cli._state()), "/api/home")["agent"]) == "null"


def test_a_missing_command_is_an_agent_error(monkeypatch):
    monkeypatch.setattr(agents.shutil, "which", lambda *a, **k: None)
    for a in agents.KNOWN.values():
        with pytest.raises(agents.AgentError, match="not installed"):
            a().ask("x", "y")

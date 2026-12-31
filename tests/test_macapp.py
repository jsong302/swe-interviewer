"""What of the Mac app can be tested on any system. tests/mac_app.py uses the real one."""

import plistlib
import subprocess
import sys

import pytest

from swei import macapp


@pytest.fixture
def spots(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(macapp, "_spots", lambda: [tmp_path / "a.app", tmp_path / "b.app"])
    return macapp._spots()


def put(app, **change):
    (app / "Contents").mkdir(parents=True)
    (app / "Contents" / "Info.plist").write_bytes(plistlib.dumps({**macapp._info(), **change}))


def test_only_our_own_app_is_found_opened_and_removed(spots, monkeypatch, tmp_path):
    ran = []
    monkeypatch.setattr(macapp.subprocess, "run", lambda cmd, **k: ran.append(cmd) or subprocess.CompletedProcess(cmd, 0))
    put(spots[0], CFBundleIdentifier="com.example.other")
    assert macapp.built() is None and not macapp.open_it() and macapp.remove() is None
    put(spots[1])
    assert macapp.built() == spots[1] and macapp.open_it()
    assert ran == [["/usr/bin/open", "-a", str(spots[1]), "swe-interviewer://open"]]
    assert macapp.remove() == spots[1] and spots[0].exists() and not spots[1].exists()


def test_the_app_of_another_copy_is_left_alone(spots, tmp_path):
    put(spots[0], SweiFolder=str(tmp_path))
    assert not macapp.open_it() and macapp.remove() is None and spots[0].exists()


def test_something_else_with_our_name_is_not_replaced(spots, monkeypatch):
    monkeypatch.setattr(macapp.subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 0))
    put(spots[0], CFBundleIdentifier="com.example.other")
    with pytest.raises(macapp.CannotBuild, match="something else"):
        macapp.build(spots[0])


def test_other_systems_keep_the_browser(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    assert macapp.built() is None and not macapp.open_it()

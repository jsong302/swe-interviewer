"""The Mac app: builds it on this computer from mac/App.swift, finds it, opens it and removes it.

`install.py` uses this file, so it must also run on the old Python that comes with macOS."""

from __future__ import annotations

import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import __version__

HERE = Path(__file__).resolve().parent.parent
NAME = "SWE Interviewer"
ID = "io.github.jsong302.swe-interviewer"
LINK = "swe-interviewer"


class CannotBuild(Exception):
    pass


def _spots() -> list[Path]:
    return [Path("/Applications") / f"{NAME}.app", Path.home() / "Applications" / f"{NAME}.app"]


def _made_from(app: Path) -> str | None:
    """The folder it was built from, or None if it is not our app."""
    try:
        info = plistlib.loads((app / "Contents" / "Info.plist").read_bytes())
    except (OSError, ValueError, plistlib.InvalidFileException):
        return None
    return str(info.get("SweiFolder")) if info.get("CFBundleIdentifier") == ID else None


def built() -> Path | None:
    """Our app on this computer, from whichever folder."""
    return next((a for a in _spots() if _made_from(a)), None) if sys.platform == "darwin" else None


def open_it() -> bool:
    """Shows the page in the app, if there is one for this folder."""
    app = built()
    if not app or _made_from(app) != str(HERE):
        return False
    return subprocess.run(["/usr/bin/open", "-a", str(app), f"{LINK}://open"], capture_output=True, check=False).returncode == 0


def _info() -> dict[str, object]:
    why = "The interviewer is in a folder there."
    return {
        "CFBundleIdentifier": ID,
        "CFBundleName": NAME,
        "CFBundleDisplayName": NAME,
        "CFBundleExecutable": NAME,
        "CFBundleIconFile": "App",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": __version__,
        "CFBundleVersion": __version__,
        "CFBundleURLTypes": [{"CFBundleURLName": ID, "CFBundleURLSchemes": [LINK]}],
        "LSApplicationCategoryType": "public.app-category.developer-tools",
        "NSHighResolutionCapable": True,
        "NSPrincipalClass": "NSApplication",
        "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True},  # the page is http, on this computer only
        "NSDocumentsFolderUsageDescription": why,
        "NSDesktopFolderUsageDescription": why,
        "NSDownloadsFolderUsageDescription": why,
        "SweiFolder": str(HERE),
    }


def build(app: Path | None = None, extra: list[str] | None = None) -> Path:
    """Compiles the app and puts it in Applications, in place of an earlier one."""
    if subprocess.run(["/usr/bin/xcode-select", "-p"], capture_output=True, check=False).returncode:
        raise CannotBuild("it needs Apple's free command line tools. Run xcode-select --install, then this again.")
    system, own = _spots()
    app = app or built() or (system if os.access(str(system.parent), os.W_OK) else own)
    if os.path.lexists(str(app)) and not _made_from(app):
        raise CannotBuild(f"{app} already exists and is something else. Move it away, then run this again.")
    with tempfile.TemporaryDirectory(prefix="swei-") as tmp:
        new = Path(tmp, "new.app")
        for d in ("MacOS", "Resources"):
            (new / "Contents" / d).mkdir(parents=True)
        (new / "Contents" / "Info.plist").write_bytes(plistlib.dumps(_info()))
        for f in ("App.icns", "App.swift"):  # the source, so that the app can tell when it is out of date
            shutil.copy(str(HERE / "mac" / f), str(new / "Contents" / "Resources" / f))
        main = Path(tmp, "main.swift")  # only a file with this name may hold statements
        shutil.copy(str(HERE / "mac" / "App.swift"), str(main))
        out = new / "Contents" / "MacOS" / NAME
        for step in (
            ["/usr/bin/xcrun", "swiftc", "-O", "-suppress-warnings", str(main), *(extra or []), "-o", str(out)],
            ["/usr/bin/codesign", "--force", "--sign", "-", str(new)],
        ):
            p = subprocess.run(step, capture_output=True, text=True, check=False)
            if p.returncode:
                raise CannotBuild("Apple's tools reported:\n" + (p.stderr or p.stdout).strip()[:1500])
        try:
            app.parent.mkdir(exist_ok=True)
            if app.exists():
                shutil.rmtree(str(app))
            shutil.copytree(str(new), str(app), symlinks=True)
        except OSError as e:
            raise CannotBuild(f"{app} could not be replaced ({e}). Quit the app, move it to the Trash, then run this again.") from e
    return app


def remove() -> Path | None:
    """Takes away the app, unless it belongs to another copy of this folder."""
    app = built()
    if not app or _made_from(app) != str(HERE) and Path(str(_made_from(app))).exists():
        return None
    shutil.rmtree(str(app))
    return app

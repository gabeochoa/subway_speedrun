#!/usr/bin/env python3
"""A shareable Subway Speedrun demo: an ad-hoc signed Mac app, or a Windows folder."""
import argparse, datetime, plistlib, shutil, subprocess
from pathlib import Path

# No program opens these: no room, plan, thing or line of code names them, and no
# dynamic name makes them. Everything else is opened, including _n normal maps.
UNOPENED = {"resources/tex/poster_2.tex", "resources/tex/shiny_leak.tex", "resources/tex/soft_hand_truck.tex"}
README = """Subway Speedrun {ident}

Needs an Apple Silicon Mac on macOS 26 or newer.

Unzip and put Subway Speedrun.app anywhere. Double-click it. macOS may block
it the first time because it is not signed for distribution: open System
Settings > Privacy & Security, scroll down, click Open Anyway, then confirm.

Runs, settings, feedback and logs live in
~/Library/Application Support/Subway Speedrun. If something goes wrong,
please send subway.log, and crash.log if it is there.

Press + while playing to leave feedback with a picture of where you were.
"""
WINDOWS = """Subway Speedrun {ident}

Needs 64-bit Windows 10 or newer.

Unzip anywhere and double-click Subway Speedrun.exe. Windows SmartScreen may
warn because it is not signed: click More info, then Run anyway.

Runs, settings, feedback and logs live in %APPDATA%\\Subway Speedrun. If
something goes wrong, please send subway.log, and crash.log if it is there.

Press + while playing to leave feedback with a picture of where you were.
"""

def resources(dest):
    root = Path("resources").resolve()
    def ignore(folder, names):
        rel = Path(folder).resolve().relative_to(root)
        return [n for n in names if n == ".DS_Store" or (Path("resources") / rel / n).as_posix() in UNOPENED]
    shutil.copytree("resources", dest, ignore=ignore)

def fresh(p):
    shutil.rmtree(p, ignore_errors=True); p.mkdir(parents=True); return p

def zip_it(stage, windows=False):
    out = stage.with_suffix(".zip"); out.unlink(missing_ok=True)
    subprocess.run(["ditto", "-c", "-k", *(["--norsrc", "--noextattr", "--noacl"] if windows else []), "--keepParent", str(stage), str(out)], check=True)
    print(f"zip: {out} ({out.stat().st_size / 1048576:.1f} MB)")

def main():
    a = argparse.ArgumentParser(); a.add_argument("--exe"); a.add_argument("--windows-exe"); a.add_argument("--out", required=True); a.add_argument("--no-zip", action="store_true"); a.add_argument("--run", action="store_true"); a = a.parse_args()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "local"
    ident, out = f"{datetime.date.today().isoformat()}-{commit}", Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.exe:
        stage = fresh(out / f"Subway-Speedrun-{ident}"); app = stage / "Subway Speedrun.app"; contents = app / "Contents"
        (contents / "MacOS").mkdir(parents=True); shutil.copy2(a.exe, contents / "MacOS/Subway Speedrun")
        resources(contents / "Resources/resources"); (contents / "Resources/build_id.txt").write_text(ident + "\n")
        with open(contents / "Info.plist", "wb") as f:
            plistlib.dump({"CFBundleName": "Subway Speedrun", "CFBundleDisplayName": "Subway Speedrun", "CFBundleExecutable": "Subway Speedrun", "CFBundleIdentifier": "com.gabeochoa.subway-speedrun", "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "0.0.1", "CFBundleVersion": "0.0.1", "LSMinimumSystemVersion": "26.0", "NSHighResolutionCapable": True}, f)
        subprocess.run(["codesign", "--force", "--deep", "--sign", "-", str(app)], check=True)
        subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True)
        (stage / "README.txt").write_text(README.format(ident=ident))
        print(f"app: {app}")
        if not a.no_zip: zip_it(stage)
        if a.run: subprocess.run([str(contents / "MacOS/Subway Speedrun")], check=False)
    if a.windows_exe:
        stage = fresh(out / f"Subway-Speedrun-{ident}-windows")
        shutil.copy2(a.windows_exe, stage / "Subway Speedrun.exe"); resources(stage / "resources")
        (stage / "build_id.txt").write_text(ident + "\n"); (stage / "README.txt").write_text(WINDOWS.format(ident=ident), newline="\r\n")
        if not a.no_zip: zip_it(stage, True)

if __name__ == "__main__": main()

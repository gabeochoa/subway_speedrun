#!/usr/bin/env python3
"""The train has to come first, and it has to ride smoothly.

Runs the real game headless in real time, once the way a window loads and once the old
synchronous way, and checks three things: the first picture isn't late, no loading frame
is a hitch, and the run the loading ride hands over is bit for bit the run the old path
made. Budgets are generous because machines are shared, and still far under the seconds
of blank window this replaced.

  python3 tools/loading_times.py [--game output/subway] [--first-ms 1500] [--frame-ms 100]
"""
import argparse, os, subprocess, sys, tempfile

def run(game, sync, seed="48"):
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home)
        args = [game, "--loading-times"] + (["--seed", seed] if seed else []) + ["--no-perfect", "--size", "1920", "1080"]
        if sync:
            args.append("--no-ride")
        out = subprocess.run(args, env=env, capture_output=True, text=True, timeout=300)
    if out.returncode:
        sys.exit(f"the game failed ({out.returncode}):\n{out.stderr[-2000:]}")
    marks, spans, hashes = {}, {}, []
    for line in out.stdout.splitlines():
        parts = line.split("\t", 3)
        if len(parts) == 4 and parts[0] == "loading":
            at, took, what = float(parts[1]), float(parts[2]), parts[3]
            marks.setdefault(what, at)
            spans[what] = max(spans.get(what, 0), took)
            if what.startswith("hash "):
                hashes.append(what)
    return marks, spans, hashes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", default="output/subway")
    ap.add_argument("--first-ms", type=float, default=1500)
    ap.add_argument("--frame-ms", type=float, default=100)
    ap.add_argument("--seed", default="48", help="the trip to load, so any station can be measured directly")
    a = ap.parse_args()
    marks, spans, hashes = run(a.game, False, a.seed)
    menu_marks, menu_spans, _ = run(a.game, False, seed=False)  # the plain start into the main menu, where the freeze lived
    for k, v in menu_spans.items():
        spans["menu " + k] = v
    _, _, old = run(a.game, True, a.seed)
    first = marks["first picture shown"] - marks["window open"]
    worst = max(v for k, v in spans.items() if "loading worst frame" in k)
    print(f"menu first picture {menu_marks['first picture shown'] - menu_marks['window open']:.0f} ms, nothing loading {max((v for k, v in spans.items() if 'nothing loading worst' in k), default=0):.1f} ms")
    print(f"first picture {first:.0f} ms after the window, worst loading frame {worst:.1f} ms")
    print("hashes", hashes)
    bad = []
    if first > a.first_ms:
        bad.append(f"the first picture took {first:.0f} ms, over {a.first_ms:.0f}")
    if worst > a.frame_ms:
        bad.append(f"a loading frame took {worst:.1f} ms, over {a.frame_ms:.0f}")
    if hashes != old or len(hashes) < 2:
        bad.append(f"the run changed: loading {hashes}, synchronous {old}")
    for line in bad:
        print("FAIL ", line)
    print("all good" if not bad else f"{len(bad)} failed")
    return bool(bad)

if __name__ == "__main__":
    sys.exit(main())

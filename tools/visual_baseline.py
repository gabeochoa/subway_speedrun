#!/usr/bin/env python3
"""Visual baseline capture and pixel-diff review tool, from Cartographer.

For a change that should not be seen, or only where it is meant to be: every place a person can stand in all three
stations, on a grid, north, east, south and west.

1. Capture a "before" with the game as it is:
       python3 tools/visual_baseline.py capture --out output/baselines/before
2. Change something, build, and capture the matching "after":
       python3 tools/visual_baseline.py capture --match output/baselines/before --out output/baselines/after
3. Find every point whose pixels changed, ranked by how many, with BEFORE | AFTER | DIFF sheets:
       python3 tools/visual_baseline.py diff output/baselines/before output/baselines/after
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
STATIONS = {"union_sq": "48", "times_sq": "TIMESSQ", "fulton_st": "FULTK7MP"}  # and the seed each is looked at with
PRESETS = {"quick": 16.0, "dense": 8.0, "ultra": 4.0}  # metres between two points
SIZE = (960, 540)
CHUNK = 40


def survey(exe, station, spacing):
    said = subprocess.run([str(exe), "--survey", str(spacing), "--room", station, "--seed", STATIONS[station]], cwd=ROOT, stdout=subprocess.PIPE, text=True, check=True).stdout
    return [line.split() for line in said.splitlines() if re.fullmatch(r"[a-z0-9_]+ -?[0-9.]+ -?[0-9.]+", line)]


def shoot(exe, station, at, people, points, out):
    """Four looks from each point, into one 2x2 sheet per point: north and east over south and west."""
    points = [(i, p) for i, p in points if not (out / f"point_{i:04d}.jpg").exists()]
    if not points:
        return
    with tempfile.TemporaryDirectory() as raw:
        stand = " ".join(f"{zone} {x} {d} {yaw} -.05" for _, (zone, x, d) in points for yaw in (0, 90, 180, 270))
        subprocess.run([str(exe), "--room", station, "--seed", STATIONS[station], "--at", str(at), "--people", str(people), "--no-words", "--cores", "2",
                        "--size", *map(str, SIZE), "--stand", stand, "--shot", f"{raw}/look"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        made = sorted(Path(raw).glob("look_*.png"))
        if len(made) != len(points) * 4:
            raise SystemExit(f"{station}: asked for {len(points) * 4} pictures and got {len(made)}. A zone probably changed name, so nothing from this chunk was kept.")
        for k, (i, _) in enumerate(points):
            sheet = Image.new("RGB", (SIZE[0] * 2, SIZE[1] * 2))
            for look in range(4):
                sheet.paste(Image.open(f"{raw}/look_{k * 4 + look:02d}.png").convert("RGB"), (SIZE[0] * (look % 2), SIZE[1] * (look // 2)))
            sheet.save(out / f"point_{i:04d}.jpg", quality=90)


def cmd_capture(args):
    if args.match:
        manifest = json.loads((Path(args.match).expanduser() / "manifest.json").read_text())
    else:
        exe = (ROOT / args.exe).resolve()
        spacing = args.spacing or PRESETS[args.preset]
        manifest = {"at": args.at, "people": args.people, "stations": {s: survey(exe, s, spacing) for s in args.stations or STATIONS}}
    exe = (ROOT / args.exe).resolve()
    if not exe.is_file():
        raise SystemExit(f"{exe} is not there")
    manifest = {**manifest, "exe_sha256": hashlib.sha256(exe.read_bytes()).hexdigest()}
    if not manifest["stations"] or any(not points for points in manifest["stations"].values()):
        raise SystemExit("the survey found no points for a station")
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    if (out / "manifest.json").exists() and json.loads((out / "manifest.json").read_text()) != manifest:
        raise SystemExit(f"{out} holds a different capture. Use a fresh folder rather than mixing pictures from two builds or surveys.")
    if any(out.glob("*/point_*")) and not (out / "manifest.json").exists():
        raise SystemExit(f"{out} has pictures but no manifest, so I cannot tell what made them. Use a fresh folder.")
    (out / "manifest.json").write_text(json.dumps(manifest) + "\n")
    start = time.time()
    for station, points in manifest["stations"].items():
        here = out / station
        here.mkdir(exist_ok=True)
        with open(here / "points.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["point", "x", "z", "stand"])
            w.writerows([f"point_{i:04d}", x, d, f"{zone} {x} {d}"] for i, (zone, x, d) in enumerate(points))
        numbered = list(enumerate(points))
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            for done in [pool.submit(shoot, exe, station, manifest["at"], manifest["people"], numbered[k:k + CHUNK], here) for k in range(0, len(numbered), CHUNK)]:
                done.result()
        print(f"{station}: {len(points)} points, {len(points) * 4} pictures, {time.time() - start:.0f} s", flush=True)
    return 0


def load_points_csv(level_dir):
    meta = {}
    csv_path = level_dir / "points.csv"
    if not csv_path.exists():
        return meta
    with open(csv_path, newline="") as f:
        for row in csv.DictReader(f):
            meta[row["point"]] = row
    return meta


def make_diff_sheet(before_im, after_im, diff_mask, diff_mag, title, out_path):
    w, h = before_im.size
    # Build amplified heatmap on top of dimmed after image
    after_arr = np.asarray(after_im, dtype=np.float32)
    vis = after_arr * 0.28
    boost = np.clip(diff_mag * 4.0, 0.0, 255.0)
    vis[:, :, 0] = np.where(diff_mask, np.clip(boost + 90.0, 0, 255), vis[:, :, 0])
    vis[:, :, 1] = np.where(diff_mask, np.clip(boost * 0.35, 0, 255), vis[:, :, 1])
    vis[:, :, 2] = np.where(diff_mask, 30.0, vis[:, :, 2])
    diff_im = Image.fromarray(vis.astype(np.uint8))

    # Scale each panel to 640px wide for clean 3-up side-by-side viewing
    pw = 640
    ph = int(round(h * (pw / float(w))))
    bar = 26
    sheet = Image.new("RGB", (pw * 3 + 12, ph + bar + 6), (18, 20, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 6), f"BEFORE: {title}", fill=(240, 200, 140))
    draw.text((pw + 12, 6), "AFTER", fill=(150, 240, 170))
    draw.text((pw * 2 + 16, 6), "PIXEL DIFF (red = changed)", fill=(255, 130, 130))

    sheet.paste(before_im.resize((pw, ph), Image.LANCZOS), (4, bar))
    sheet.paste(after_im.resize((pw, ph), Image.LANCZOS), (pw + 8, bar))
    sheet.paste(diff_im.resize((pw, ph), Image.LANCZOS), (pw * 2 + 12, bar))
    sheet.save(out_path, quality=85)


def cmd_diff(args):
    before_dir = Path(args.before).expanduser()
    after_dir = Path(args.after).expanduser()
    out_dir = Path(args.out).expanduser() if args.out else (
        after_dir.parent / f"diff_{before_dir.name}_vs_{after_dir.name}"
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    sheets_dir = out_dir / "changed_sheets"
    sheets_dir.mkdir(exist_ok=True)

    if not before_dir.is_dir() or not after_dir.is_dir():
        raise SystemExit("both captures need to be folders")
    manifests = []
    for d in (before_dir, after_dir):
        m = json.loads((d / "manifest.json").read_text()) if (d / "manifest.json").exists() else None
        manifests.append(None if m is None else {k: v for k, v in m.items() if k != "exe_sha256"})
    if (manifests[0] is None) != (manifests[1] is None) or (manifests[0] and manifests[0] != manifests[1]):
        raise SystemExit("the captures do not describe the same stations, points and crowd")
    before_levels = {d.name for d in before_dir.iterdir() if d.is_dir()}
    after_levels = {d.name for d in after_dir.iterdir() if d.is_dir()}
    levels = sorted(before_levels | after_levels)
    if before_levels != after_levels and levels:
        raise SystemExit(f"the captures hold different stations: {sorted(before_levels)} and {sorted(after_levels)}")
    if not levels:
        # Support comparing two single-level survey folders directly
        levels = ["."]

    findings = []
    total_compared = 0
    missing_after = 0

    for lvl in levels:
        b_lvl = before_dir if lvl == "." else before_dir / lvl
        a_lvl = after_dir if lvl == "." else after_dir / lvl
        meta = load_points_csv(b_lvl)

        sheets = sorted(b_lvl.glob("point_*.jpg")) + sorted(b_lvl.glob("point_*.png"))
        after_names = {q.name for q in list(a_lvl.glob("point_*.jpg")) + list(a_lvl.glob("point_*.png"))}
        before_names = {q.name for q in sheets}
        if manifests[0] and lvl in manifests[0]["stations"] and before_names != {f"point_{i:04d}.jpg" for i in range(len(manifests[0]["stations"][lvl]))}:
            raise SystemExit(f"{lvl}: the pictures do not match the manifest")
        if len(before_names) != len(sheets) or before_names != after_names:
            raise SystemExit(f"{lvl}: the captures hold different points. Only before: {sorted(before_names - after_names)[:5]}, only after: {sorted(after_names - before_names)[:5]}")
        for b_path in sheets:
            a_path = a_lvl / b_path.name
            if not a_path.exists():
                missing_after += 1
                continue
            total_compared += 1
            b_im = Image.open(b_path).convert("RGB")
            a_im = Image.open(a_path).convert("RGB")
            if a_im.size != b_im.size:
                raise SystemExit(f"{lvl} {b_path.name}: {b_im.size} before and {a_im.size} after")

            b_arr = np.asarray(b_im, dtype=np.int16)
            a_arr = np.asarray(a_im, dtype=np.int16)
            abs_diff = np.abs(a_arr - b_arr)
            max_ch = abs_diff.max(axis=2)
            mask = max_ch > args.delta
            changed_pct = float(mask.mean() * 100.0)
            mean_delta = float(abs_diff.mean())

            pt_key = b_path.stem
            row = meta.get(pt_key, {})
            findings.append({
                "level": lvl,
                "point": pt_key,
                "changed_pct": round(changed_pct, 3),
                "mean_delta": round(mean_delta, 2),
                "x": row.get("x", ""),
                "z": row.get("z", ""),
                "stand": row.get("stand", ""),
                "b_path": b_path,
                "a_path": a_path,
                "mask": mask if changed_pct >= args.min_pct else None,
                "max_ch": max_ch if changed_pct >= args.min_pct else None,
            })

    if not total_compared:
        raise SystemExit("there are no points to compare")
    findings.sort(key=lambda r: r["changed_pct"], reverse=True)
    changed = [r for r in findings if r["changed_pct"] >= args.min_pct]

    for rank, r in enumerate(changed[:args.max_sheets], start=1):
        b_im = Image.open(r["b_path"]).convert("RGB")
        a_im = Image.open(r["a_path"]).convert("RGB")
        if a_im.size != b_im.size:
            a_im = a_im.resize(b_im.size, Image.LANCZOS)
        title = (f"{r['level']} {r['point']} ({r['changed_pct']:.2f}% px > {args.delta}, "
                 f"x={r['x']} z={r['z']})")
        sheet_name = f"{rank:04d}_{r['level']}_{r['point']}_{r['changed_pct']:.2f}pct.jpg"
        make_diff_sheet(b_im, a_im, r["mask"], r["max_ch"], title, sheets_dir / sheet_name)

    csv_out = out_dir / "diff_report.csv"
    with open(csv_out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["level", "point", "changed_pct", "mean_delta",
                                          "x", "z", "stand"])
        w.writeheader()
        for r in findings:
            w.writerow({k: r[k] for k in w.fieldnames})

    md_lines = [
        "# Visual Baseline Diff Report",
        f"- **Before:** `{before_dir}`",
        f"- **After:** `{after_dir}`",
        f"- **Compared:** {total_compared} points ({missing_after} missing in after)",
        f"- **Changed (>= {args.min_pct}% px with channel delta > {args.delta}):** {len(changed)} points",
        f"- **Diff sheets written:** {min(len(changed), args.max_sheets)} in `{sheets_dir}`",
        "",
        "| Rank | Level | Point | Changed % | Mean Delta | Stand |",
        "|---:|---|---|---:|---:|---|",
    ]
    for rank, r in enumerate(changed[:100], start=1):
        md_lines.append(
            f"| {rank} | {r['level']} | {r['point']} | {r['changed_pct']:.2f}% | "
            f"{r['mean_delta']:.2f} | `{r['stand']}` |"
        )
    (out_dir / "diff_summary.md").write_text("\n".join(md_lines) + "\n")

    print(f"Compared {total_compared} points: {len(changed)} changed "
          f"(>= {args.min_pct}% px > {args.delta})")
    print(f"Report: {out_dir / 'diff_summary.md'}")
    print(f"Sheets: {sheets_dir}")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    cap = sub.add_parser("capture", help="Capture a visual baseline of both stations")
    cap.add_argument("--preset", choices=sorted(PRESETS), default="dense")
    cap.add_argument("--stations", nargs="+", choices=sorted(STATIONS))
    cap.add_argument("--spacing", type=float, default=None, help="Override grid spacing in metres")
    cap.add_argument("--match", default="", help="Match the exact points of an existing baseline dir")
    cap.add_argument("--at", type=float, default=10, help="Seconds into the trip (default 10)")
    cap.add_argument("--people", type=int, default=40)
    cap.add_argument("--jobs", type=int, default=2)
    cap.add_argument("--exe", default="output/subway")
    cap.add_argument("--out", required=True)
    cap.set_defaults(func=cmd_capture)

    dif = sub.add_parser("diff", help="Diff two visual baselines and emit review sheets")
    dif.add_argument("before", help="Path to BEFORE baseline directory")
    dif.add_argument("after", help="Path to AFTER baseline directory")
    dif.add_argument("--out", default="", help="Output directory for diff report & sheets")
    dif.add_argument("--delta", type=int, default=14, help="Per-channel pixel difference threshold (default 14 to ignore JPEG noise)")
    dif.add_argument("--min-pct", type=float, default=0.5, help="Minimum %% of changed pixels to flag a point (default 0.5%%)")
    dif.add_argument("--max-sheets", type=int, default=200, help="Max BEFORE|AFTER|DIFF sheets to write (default 200)")
    dif.set_defaults(func=cmd_diff)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# No step in any station may have a second surface on it. The builders used to put the
# nosing, the dull edge and the yellow bands 4 mm over a tread or a riser they had already
# drawn, and the pair flickered as you walked. This reads the built rooms, because that is
# what the game draws, and looks for faces that face the same way, lie within 5 mm of one
# plane, and overlap a tread by more than a joint sliver, among
# the surfaces laid on a step and the strip that can run over its top. Standard library only.
import math, struct, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROOMS = ROOT / "resources/rooms"
TOL, AREA = .005, .008
STEP = {"tread", "esc_step", "step_paint", "step_edge", "dark", "tactile", "car_dark"}

def faces(path):
    d, o = path.read_bytes(), 0
    magic, nm, aw, ah = struct.unpack_from("<4I", d, o); o += 16 + 24
    n = struct.unpack_from("<3I", d, o); o += 12
    if magic == 0x324d4f52:  # a prop: triangles, no light picture
        out = []
        for _ in range(nm):
            name = d[o:o + 32].split(b"\0")[0].decode(); o += 32
            nv, nt = struct.unpack_from("<2I", d, o); o += 8
            pts = [struct.unpack_from("<3f", d, o + 28 * i) for i in range(nv)]; o += 28 * nv
            order = struct.unpack_from(f"<{nt}I", d, o); o += 4 * nt
            out += [(path.stem, name, i // 3, [pts[k] for k in order[i:i + 3]]) for i in range(0, nt, 3)]
        return out
    o += 4 + aw * ah // 2 + aw * ah // 8
    if n[0]: o += 3 * n[0] * n[1] * n[2] * 8
    out = []
    for _ in range(nm):
        name = d[o:o + 32].split(b"\0")[0].decode(); o += 32
        cnt, = struct.unpack_from("<I", d, o); o += 4
        for i, v in enumerate(struct.iter_unpack("<15f2I", d[o:o + cnt * 68]) if name.rstrip("*") in STEP else ()):
            v = v[:15]
            P, U, W = v[:3], v[3:6], v[6:9]
            pts = [P, tuple(P[k] + U[k] for k in range(3))]
            if not name.endswith("*"): pts.append(tuple(P[k] + U[k] + W[k] for k in range(3)))
            pts.append(tuple(P[k] + W[k] for k in range(3)))
            out.append((path.stem, name.rstrip("*"), i, pts))
        o += cnt * 68
    return out

def sub(a, b): return tuple(a[k] - b[k] for k in range(3))
def dot(a, b): return sum(a[k] * b[k] for k in range(3))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])

def area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2 if len(p) > 2 else 0

def overlap(a, b):
    if area2(b) < 0: b = b[::-1]
    out = a[:]
    for i in range(len(b)):
        p, q = b[i], b[(i + 1) % len(b)]; e = (q[0] - p[0], q[1] - p[1]); kept, out = out, []
        if not kept: break
        cr = lambda x: e[0] * (x[1] - p[1]) - e[1] * (x[0] - p[0])
        for j in range(len(kept)):
            cur, before = kept[j], kept[j - 1]; dc, db = cr(cur), cr(before)
            if (dc >= -1e-12) != (db >= -1e-12):
                t = db / (db - dc); out.append((before[0] + (cur[0] - before[0]) * t, before[1] + (cur[1] - before[1]) * t))
            if dc >= -1e-12: out.append(cur)
    return abs(area2(out))

def check(station, extra=()):
    pieces = ([line.split()[1] for line in open(ROOMS / f"{station}.plan") if line.startswith("piece ")] if station else []) + list(extra)
    info = []
    for piece in pieces:
        for f in faces(ROOMS / f"{piece}.room"):
            n = cross(sub(f[3][1], f[3][0]), sub(f[3][-1], f[3][0])); ln = math.sqrt(dot(n, n))
            if ln < 1e-9: continue
            n = tuple(v / ln for v in n)
            c = tuple(sum(p[k] for p in f[3]) / len(f[3]) for k in range(3))
            info.append((f, n, dot(n, f[3][0]), c, max(math.dist(c, p) for p in f[3])))
    grid = defaultdict(list)
    for i, x in enumerate(info):
        lo = [min(p[k] for p in x[0][3]) - .01 for k in range(3)]; hi = [max(p[k] for p in x[0][3]) + .01 for k in range(3)]
        for a in range(int(lo[0] // 3), int(hi[0] // 3) + 1):
            for b in range(int(lo[1] // 3), int(hi[1] // 3) + 1):
                for c in range(int(lo[2] // 3), int(hi[2] // 3) + 1): grid[(a, b, c)].append(i)
    seen, bad = set(), []
    for idx in grid.values():
        for ii in range(len(idx)):
            for jj in range(ii + 1, len(idx)):
                i, j = idx[ii], idx[jj]
                if (i, j) in seen: continue
                seen.add((i, j)); a, b = info[i], info[j]
                # A tread, or a moving escalator step, against anything at all. Yellow paint
                # on its own is also road markings and gates, and those are not stairs.
                mats = {a[0][1], b[0][1]}
                if not (mats & {"tread", "esc_step"} and mats <= STEP): continue
                if dot(a[1], b[1]) < .9995 or abs(a[2] - dot(a[1], b[0][3][0])) > TOL: continue
                if math.dist(a[3], b[3]) > a[4] + b[4]: continue
                n = a[1]; e = (1., 0, 0) if abs(n[0]) < .8 else (0, 1., 0)
                u = cross(n, e); u = tuple(v / math.sqrt(dot(u, u)) for v in u); v = cross(n, u)
                ar = overlap([(dot(p, u), dot(p, v)) for p in a[0][3]], [(dot(p, u), dot(p, v)) for p in b[0][3]])
                if ar > AREA: bad.append((abs(a[2] - dot(a[1], b[0][3][0])), ar, a[0][:3], b[0][:3]))
    return bad

failed = 0
for station, extra in (("union_sq", ()), ("times_sq", ()), ("fulton_st", ()), (None, ("escalator_step",))):
    bad = check(station, extra); station = station or "escalator step"
    print(f"{station}: {len(bad)} overlapping faces on a step, {sum(x[1] for x in bad):.2f} m2")
    for dist, ar, a, b in sorted(bad, key=lambda x: -x[1])[:12]: print(f"  {dist * 1000:.1f} mm apart, {ar:.3f} m2, {a} on {b}")
    failed += len(bad)
sys.exit(1 if failed else 0)

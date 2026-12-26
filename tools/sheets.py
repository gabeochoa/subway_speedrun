# Where people can walk.  Floors lie over each other, so they are kept on sheets, in cells a quarter of a metre wide, and the
# sheets are set out side by side.  Shapes are lists of (x, d) in metres, any shape and turned any way.
import math
import numpy as np
CELL = .25

def pairs(ring): return zip(ring, [*ring[1:], ring[0]])
def inside(p, ring):
    ok = False
    for a, b in pairs(ring):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: ok = not ok
    return ok
def cells(ring):
    """The cells whose middle is inside: which row, the first of them, and one past the last."""
    for j in range(math.ceil(min(p[1] for p in ring) / CELL - .5), math.ceil(max(p[1] for p in ring) / CELL - .5)):
        y = (j + .5) * CELL; xs = sorted(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in pairs(ring) if (a[1] > y) != (b[1] > y))
        for a, b in zip(xs[::2], xs[1::2]):
            i, k = math.ceil(a / CELL - .5 - 1e-6), math.ceil(b / CELL - .5 - 1e-6)
            if k > i: yield j, i, k
def around(ring, grow):
    """The cells within grow of a shape with no dents, and always enough of them that nobody slips through a thin one."""
    turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs(ring)); planes = []
    for a, b in pairs(ring):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        if n > 1e-6: planes.append(((b[1] - a[1]) / n * math.copysign(1, turn), -(b[0] - a[0]) / n * math.copysign(1, turn), a))
    thin = min(max(-((p[0] - a[0]) * x + (p[1] - a[1]) * y) for p in ring) for x, y, a in planes); grow = max(grow, (.37 - thin) / 2)
    x0, x1, d0, d1 = (f(p[k] for p in ring) + s * grow for k, f, s in ((0, min, -1), (0, max, 1), (1, min, -1), (1, max, 1)))
    for j in range(math.floor(d0 / CELL), math.ceil(d1 / CELL)):
        for i in range(math.floor(x0 / CELL), math.ceil(x1 / CELL)):
            if all(((i + .5) * CELL - a[0]) * x + ((j + .5) * CELL - a[1]) * y <= grow + 1e-6 for x, y, a in planes): yield i, j

def hull(pts):
    """The smallest shape with no dents that has all of these in it, counterclockwise."""
    pts = sorted({(round(float(p[0]), 4), round(float(p[1]), 4)) for p in pts}); out = []
    for way in (pts, pts[::-1]):
        side = []
        for p in way:
            while len(side) > 1 and (side[-1][0] - side[-2][0]) * (p[1] - side[-2][1]) - (side[-1][1] - side[-2][1]) * (p[0] - side[-2][0]) <= 0: side.pop()
            side.append(p)
        out += side[:-1]
    return out

class Plan:
    def __init__(self): self.names, self.sheet, self.on, self.marks, self.after, self.sees, self.sides, self.shut, self.paths, self.tuck = [], {}, {}, [], [], [], [], [], [], {}
    def zone(self, name, sheet=None):
        if name not in self.sheet: self.names.append(name); self.sheet[name] = sheet or name; self.on.setdefault(self.sheet[name], {})
        return name
    def side(self, v):
        """One half of some stairs, by which way it is from the middle of them."""
        k = (round(float(v[0]), 3), round(float(v[1]), 3)); k in self.sides or self.sides.append(k); return self.sides.index(k) + 1
    def floor(self, zone, ring, high, half=0, steep=False, holes=(), fill=False):
        """high is how high it is at a spot.  A later floor on the same sheet covers an earlier one, unless it is only there to fill a gap."""
        on = self.on[self.sheet[zone]]; out = set()
        for h in holes: out |= {(i, j) for j, a, b in cells(h) for i in range(a, b)}
        for j, a, b in cells(ring):
            for i in range(a, b):
                if (i, j) not in out and not (fill and (i, j) in on): on[i, j] = (zone, float(high((i + .5) * CELL, (j + .5) * CELL)), half, steep)
    def block(self, zone, ring, grow=.12, keep=()): self.shut.append((zone, [tuple(p[:2]) for p in ring], grow, [c for k in keep for j, a, b in cells(k) for c in [(i, j) for i in range(a, b)]]))   # keep is what stays open all the same
    def lane(self, zone, ring, half): self.shut.append((zone, [tuple(p[:2]) for p in ring], half + 1000, []))   # which half of a gate line this is
    def mark(self, kind, zone, ring, *rest): self.marks.append((kind, zone, {(i, j) for j, a, b in cells(ring) for i in range(a, b)}, rest))
    def hop(self, zone, to, ring): self.mark('hop', zone, ring, ('to', to))
    def twin(self, zone, to, ring): self.mark('twin', zone, ring, ('to', to))
    def spot(self, text, zone, x, d): self.after.append((text, zone, float(x), float(d)))

    def pack(self, wide=330.):
        """Tallest first, along shelves.  Sheets that are tucked in go into an empty part of another one, well clear of anybody there."""
        for zone, ring, grow, keep in self.shut:
            on = self.on[self.sheet[zone]]; keep = set(keep)
            for c in around(ring, 0. if grow > 900 else grow):
                if c in on and on[c][0] == zone and c not in keep:
                    if grow > 900: on[c] = (*on[c][:2], int(grow - 1000), on[c][3])
                    else: del on[c]
        for kind, zone, which, rest in self.marks * 2:   # and a step that would land on nothing is not there to be taken.  Twice, because closing one can close another
            if kind in ('hop', 'onto'):
                on, there = self.on[self.sheet[zone]], self.on[self.sheet[rest[0][1]]]
                for c in which:
                    if c in on and on[c][0] == zone and c not in there: del on[c]
        self.box = {s: (min(i for i, _ in on), min(j for _, j in on), max(i for i, _ in on) + 1, max(j for _, j in on) + 1) for s, on in self.on.items()}
        need, self.go = dict(self.box), {}
        for host in {*self.tuck.values()}:
            mine = [s for s, h in self.tuck.items() if h == host]; pad = 1600; b = self.box[host]; full = np.zeros((b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), bool)
            def fill(s, dx, dy):
                for i, j in self.on[s]: full[i - b[0] + pad + dx, j - b[1] + pad + dy] = True
            def wider(m):
                for ax in (0, 1):
                    k = m.copy()
                    for o in range(1, 9): k |= np.roll(m, o, ax) | np.roll(m, -o, ax)
                    m = k
                return m
            fill(host, 0, 0)
            for s in mine:
                q = self.box[s]; T = np.zeros((q[2] - q[0], q[3] - q[1]), bool); near = wider(full); best = None
                for i, j in self.on[s]: T[i - q[0], j - q[1]] = True
                w = need[host]
                for dy in (0, -40, 40, -80, 80):
                    for dx in range(-600, 601, 4):
                        n = (min(w[0], q[0] + dx), min(w[1], q[1] + dy), max(w[2], q[2] + dx), max(w[3], q[3] + dy)); cost = (n[2] - n[0]) * (n[3] - n[1]) + abs(dx) + abs(dy)
                        if best is not None and cost >= best[0]: continue
                        x, y = q[0] + dx - b[0] + pad, q[1] + dy - b[1] + pad
                        if x < 0 or y < 0 or not (near[x:x + T.shape[0], y:y + T.shape[1]] & T).any(): best = (cost, dx, dy, n) if x >= 0 and y >= 0 else best
                if best is None: raise SystemExit(f'nowhere on {host} to put {s}')
                self.go[s] = best[1:3]; need[host] = best[3]; fill(s, *best[1:3])
            for s in mine: del need[s]
        self.at = {}; x = y = tall = 0; limit = int(wide / CELL)
        for s, b in sorted(need.items(), key=lambda t: t[1][1] - t[1][3]):
            w, h = b[2] - b[0] + 24, b[3] - b[1] + 24
            if x and x + w > limit: x = 0; y += tall; tall = 0
            self.at[s] = (x + 12 - b[0], y + 12 - b[1]); x += w; tall = max(tall, h)
        for s, (dx, dy) in self.go.items(): h = self.at[self.tuck[s]]; self.at[s] = (h[0] + dx, h[1] + dy)
        self.size = (max(self.at[s][0] + b[2] for s, b in need.items()) * CELL + 3, max(self.at[s][1] + b[3] for s, b in need.items()) * CELL + 3)
        self.where = {(i + self.at[s][0], j + self.at[s][1]): (s, i, j) for s, on in self.on.items() for i, j in on}
        if len(self.where) != sum(map(len, self.on.values())): raise SystemExit('two sheets lie over each other')
    def by(self, zone): a = self.at[self.sheet[zone]]; return a[0] * CELL, a[1] * CELL

    @staticmethod
    def straight(run):
        """A row of heights as few straight pieces: from which cell to which, and how high at both ends."""
        n = len(run); lo, hi = run[0], run[-1]; k = (hi - lo) / (n - 1) if n > 1 else 0.
        if n > 2:
            off = [abs(h - lo - k * i) for i, h in enumerate(run)]; m = max(range(n), key=off.__getitem__)
            if off[m] > .004: m = min(max(m, 1), n - 1); return [*Plan.straight(run[:m]), *((a + m, b + m, l, h) for a, b, l, h in Plan.straight(run[m:]))]
        return [(0, n, lo - k / 2, hi + k / 2)]
    @staticmethod
    def rows(found):
        """Runs that are the same in one row after another become one."""
        live, done = {}, []
        for j in sorted(found):
            now = {}
            for a, b, what in found[j]: key = (a, b, what); now[key] = live[key] if key in live else j
            done += [(a, j0, b, j, what) for (a, b, what), j0 in live.items() if (a, b, what) not in now]; live = now; last = j + 1
            if j + 1 not in found: done += [(a, j0, b, last, what) for (a, b, what), j0 in live.items()]; live = {}
        return sorted(done, key=lambda r: (r[1], r[0]))
    @staticmethod
    def runs(which):
        found = {}
        for i, j in sorted(which, key=lambda c: (c[1], c[0])):
            r = found.setdefault(j, [])
            if r and r[-1][1] == i: r[-1] = (r[-1][0], i + 1, '')
            else: r.append((i, i + 1, ''))
        return found
    def write(self, path, head=()):
        o = ['# Written by the station tools. Metres, x east and d uptown, every floor on its own sheet.', *head]
        for z in self.names: s = self.by(z); o.append(f'zone {z} {-s[0]:.2f} {-s[1]:.2f}')
        o += ['sees ' + ' '.join(s) for s in self.sees] + [f'side {x:g} {d:g}' for x, d in self.sides]
        def put(kind, s, r, rest): dx, dy = self.at[s]; o.append(f'{kind} {(r[0] + dx) * CELL:g} {(r[1] + dy) * CELL:g} {(r[2] + dx) * CELL:g} {(r[3] + dy) * CELL:g} {rest}'.rstrip())
        for s, on in self.on.items():
            by, found = {}, {}
            for (i, j), c in on.items(): by.setdefault(j, []).append((i, c))
            for j, row in by.items():
                row.sort(key=lambda t: t[0]); k = 0; found[j] = []
                while k < len(row):
                    e = k; same = lambda c: (c[0], c[2], c[3])
                    while e + 1 < len(row) and row[e + 1][0] == row[e][0] + 1 and same(row[e + 1][1]) == same(row[k][1]): e += 1
                    z, _, half, steep = row[k][1]; found[j] += [(row[k][0] + a, row[k][0] + b, (z, half, steep, f'{lo:.3f} {hi:.3f}')) for a, b, lo, hi in self.straight([c[1] for _, c in row[k:e + 1]])]; k = e + 1
            for r in self.rows(found):
                z, half, steep, high = r[4]; put('stair' if steep else 'floor', s, r, f'{high} x {z}' + (f' {half}' if steep else ''))
                if half and not steep: put('lane', s, r, half)
        for kind, z, which, rest in self.marks:
            s = self.sheet[z]; on = self.on[s]; rest = list(rest)
            if rest and isinstance(rest[0], tuple): a, b = self.at[s], self.at[self.sheet[rest[0][1]]]; rest[0] = f'{(b[0] - a[0]) * CELL:.2f} {(b[1] - a[1]) * CELL:.2f}'
            for r in self.rows(self.runs({c for c in which if c in on and on[c][0] == z})): put(kind, s, r, ' '.join(map(str, rest)))
        for text, z, x, d in self.after: s = self.by(z); o.append(text.replace('@', f'{x + s[0]:.3f} {d + s[1]:.3f}'))
        for name, z, before, pts in self.paths: s = self.by(z); o.append(f'path {name} {before:.3f} ' + ' '.join(f'{x + s[0]:.3f} {d + s[1]:.3f} {h:.3f}' for x, d, h in pts))
        open(path, 'w').write('\n'.join(o) + '\n'); print('plan', len(o), 'lines,', len(self.names), 'zones, sheets fill %d x %d m' % self.size, flush=True)

# What New York stations are made of: platforms, stairs, mezzanines, signs. Also writes the plan that tells the game
# where people can walk.  Each floor and each staircase goes on its own sheet of the plan, because they overlap.
import json, os, sys
from rooms import *
from cars import CARS, BETWEEN, GAP, chairs
BAY, TILE = 4.5, 3.05
RISE, RUN = .175, .30
TOP = 3.5         # from a platform up to its ceiling.  Over the tracks it is black, and 0.3 m higher

class Plan:
    """Collects floors in real positions, then sets the sheets out side by side."""
    def __init__(self): self.sheet = {}; self.rows = []; self.after = []; self.sees = []; self.floors = []; self.names = []; self.nests = {}
    def zone(self, name, sheet=None):
        if name not in self.sheet: self.names.append(name); self.sheet[name] = sheet or name
        return name
    def floor(self, zone, a, lo, hi, axis): self.rows.append(('floor', zone, a, f'{lo:.3f} {hi:.3f} {axis} {zone}')); self.floors.append((zone, *a, lo, hi, axis))
    def rect(self, kind, zone, a, *rest): self.rows.append((kind, zone, a, ' '.join(map(str, rest))))
    def edge(self, a, b, apron, near): self.rows.append(('hop', a, apron, ('to', b))); self.rows.append(('twin', a, near, ('to', b)))
    def spot(self, text, zone, x, d): self.after.append((text, zone, x, d))
    def nest(self, host, **east): self.nests.update({s: (host, dx) for s, dx in east.items()})   # thin sheets that fit into an empty part of another one, this far east of where they really are
    def pack(self, wide=330):
        """Shelves, tallest first.  Everything lands on whole cells of a quarter metre."""
        box = {}
        for z, x0, d0, x1, d1, *_ in self.floors:
            s = self.sheet[z]; b = box.get(s, (1e9, 1e9, -1e9, -1e9)); box[s] = (min(b[0], x0), min(b[1], d0), max(b[2], x1), max(b[3], d1))
        self.shift = {}; x = y = tall = 0; cell = lambda v: math.ceil(v * 4 - 1e-6) / 4; need = dict(box)
        for s, (host, dx) in self.nests.items(): a, b = need[host], need.pop(s); need[host] = (min(a[0], b[0] + dx), min(a[1], b[1]), max(a[2], b[2] + dx), max(a[3], b[3]))
        for s, b in sorted(need.items(), key=lambda t: t[1][1] - t[1][3]):
            w, h = cell(b[2] - b[0]) + 6, cell(b[3] - b[1]) + 6
            if x + w > wide: x = 0; y += tall; tall = 0
            sx, sy = x + 3 - math.floor(b[0] * 4) / 4, y + 3 - math.floor(b[1] * 4) / 4
            # light is measured every metre and a half, so a narrow stair has to sit where the measuring is
            line = lambda lo, hi, s: -round(((((lo + hi) / 2 + s) % 1.5) - .75) * 4) / 4 if hi - lo < 3.2 else 0
            self.shift[s] = (sx + line(b[0], b[2], sx), sy + line(b[1], b[3], sy)); x += w; tall = max(tall, h)
        for s, (host, dx) in self.nests.items(): self.shift[s] = (self.shift[host][0] + dx, self.shift[host][1])
        self.size = (wide, y + tall); self.box = box; self.over = {s: np.array([f[1:5] for f in self.floors if self.sheet[f[0]] == s]) for s in box}
        for host in {h for h, _ in self.nests.values()}:   # far enough apart that nobody feels anybody through the gap
            taken = np.zeros((int(wide) + 1, int(y + tall) + 1), int)
            for i, s in enumerate([host, *(n for n, (h, _) in self.nests.items() if h == host)]):
                mine = np.zeros(taken.shape, bool)
                for a, b, c, e in self.over[s] + np.array((*self.shift[s], *self.shift[s])): mine[int(a):int(c) + 1, int(b):int(e) + 1] = True
                near = np.zeros(taken.shape, bool)
                for u in range(-2, 3):
                    for v in range(-2, 3): near |= np.roll(mine, (u, v), (0, 1))
                if (taken[near] > 0).any(): raise SystemExit(f'sheet {s} is too close to another one on {host}')
                taken[mine] = i + 1
    def by(self, zone): return self.shift[self.sheet[zone]]
    def write(self, path, head=()):
        o = ['# Written by the station tools. Metres, x east and d uptown, every floor on its own sheet.', *head]
        for z in self.names: s = self.by(z); o.append(f'zone {z} {-s[0]:.2f} {-s[1]:.2f}')
        o += ['sees ' + ' '.join(s) for s in self.sees]
        for kind, z, a, rest in self.rows:
            sx, sd = self.by(z)
            if isinstance(rest, tuple): t = self.by(rest[1]); rest = ' '.join([f'{t[0] - sx:.2f} {t[1] - sd:.2f}', *rest[2:]])
            o.append(f'{kind} {a[0] + sx:.3f} {a[1] + sd:.3f} {a[2] + sx:.3f} {a[3] + sd:.3f} {rest}'.rstrip())
        for text, z, x, d in self.after: s = self.by(z); o.append(text.replace('@', f'{x + s[0]:.3f} {d + s[1]:.3f}'))
        open(path, 'w').write('\n'.join(o) + '\n'); print('plan', len(o), 'lines,', len(self.names), 'zones, sheets fill %d x %d m' % self.size, flush=True)
    def world(self, x, d):
        """Which sheet this spot of the plan is on, and where that really is."""
        near = [(s, x - self.shift[s][0], d - self.shift[s][1]) for s in self.box]; near = [q for q in near if self.box[q[0]][0] - 2 < q[1] < self.box[q[0]][2] + 2 and self.box[q[0]][1] - 2 < q[2] < self.box[q[0]][3] + 2]
        if len(near) > 1:   # sheets that lie side by side: whichever one has floor here
            on = lambda s, wx, wd: ((self.over[s][:, 0] <= wx) & (wx <= self.over[s][:, 2]) & (self.over[s][:, 1] <= wd) & (wd <= self.over[s][:, 3])).any(); near = [q for q in near if on(*q)] or near
        return near[0] if near else (None, 0, 0)
    def height(self, sheet, x, d):
        best, h = 1e9, 0.
        for z, a, b, c, e, lo, hi, axis in self.floors:
            if self.sheet[z] != sheet: continue
            far = max(a - x, 0, x - c) + max(b - d, 0, d - e)
            if far < best: t = min(1, max(0, (d - b) / (e - b) if axis == 'd' else (x - a) / (c - a))); best, h = far, lo + (hi - lo) * t
        return h, best

PLAN = Plan(); BOARDS = []; STREETS = {}; READABLE = []; SERVICES = []
def noted(p, start): SERVICES.append((p.room, start, len(p.room.q)))
def walk(p, x0, x1, d0, d1, zone, h0=0., h1=None):
    a = p.area(x0, x1, d0, d1); up = p.spin((0, 1, 0)); axis = 'd' if abs(up[1]) > .5 else 'x'; lo, hi = h0 + p.o[2], (h0 if h1 is None else h1) + p.o[2]
    if up[0] + up[1] < 0: lo, hi = hi, lo
    PLAN.floor(zone, a, lo, hi, axis)
def block(p, x0, x1, d0, d1, zone): PLAN.rect('block', zone, p.area(x0, x1, d0, d1))
def lane(p, x0, x1, d0, d1, zone): PLAN.rect('lane', zone, p.area(x0, x1, d0, d1), 'd' if abs(p.spin((0, 1, 0))[1]) > .5 else 'x')
def foot(p, x0, x1, lower, me, slope=RISE / RUN):
    """The bottom edge of a staircase that climbs toward +d from here."""
    walk(p, x0, x1, 0, 1, lower, 0, slope); PLAN.edge(lower, me, p.area(x0, x1, 0, 1), p.area(x0, x1, -2.5, 1)); walk(p, x0, x1, -1, 0, me); PLAN.edge(me, lower, p.area(x0, x1, -1, 0), p.area(x0, x1, -1, 2.5))
def top(p, x0, x1, ln, up, me, upper, slope=RISE / RUN):
    walk(p, x0, x1, ln, ln + 1, me, up); PLAN.edge(me, upper, p.area(x0, x1, ln, ln + 1), p.area(x0, x1, ln - 2.5, ln + 1)); walk(p, x0, x1, ln - 1, ln, upper, up - slope, up); PLAN.edge(upper, me, p.area(x0, x1, ln - 1, ln), p.area(x0, x1, ln - 1, ln + 2.5))

def cuts(a, b, step=BAY, at=()):
    c = sorted({round(v, 4) for v in [a, b, *(a + i * step for i in range(1, math.ceil((b - a) / step - 1e-6))), *(v for v in at if a + .02 < v < b - .02)]}); return list(zip(c, c[1:]))
def over(x0, x1, d0, d1, holes): return any(x0 < h[1] - .01 and x1 > h[0] + .01 and d0 < h[3] - .01 and d1 > h[2] + .01 for h in holes)
def plate(p, x0, x1, d0, d1, h, m, down=False, holes=(), den=40, tile=BAY):
    """A floor, or a ceiling when down, with rectangles left out."""
    for a, b in cuts(d0, d1, at=[v for q in holes for v in q[2:]]):
        for s, t in cuts(x0, x1, at=[v for q in holes for v in q[:2]]):
            if over(s, t, a, b, holes): continue
            if down: p.quad((s, b, h), (t - s, 0, 0), (0, a - b, 0), m, ((s / 3, b / 3), ((t - s) / 3, 0), (0, (a - b) / 3)), den)
            else: p.quad((s, a, h), (t - s, 0, 0), (0, b - a, 0), m, (((s - x0) / tile, (a - d0) / tile), ((t - s) / tile, 0), (0, (b - a) / tile)), den)
def ground(p, x0, x1, d0, d1, zone, m='floor_tile', holes=()): plate(p, x0, x1, d0, d1, 0, m, holes=holes); walk(p, x0, x1, d0, d1, zone)
def roof(p, x0, x1, d0, d1, h, m='ceiling_us', holes=()): plate(p, x0, x1, d0, d1, h, m, True, holes, 34)
def wall(p, a, b, h, m, gaps=(), low=0., den=40, lift=0.):
    """From a to b, seen from its right-hand side.  A gap is (from, to, top) along the wall."""
    a, b = V(*a, 0), V(*b, 0); ln = np.linalg.norm(b - a); u = (b - a) / ln; at = 0.
    def piece(s, t, lo, hi):
        for q, r in cuts(s, t): p.quad(a + u * q + V(0, 0, lo), u * (r - q), (0, 0, hi - lo), m, ((q / BAY, 1 - (lo - lift) / TILE), ((r - q) / BAY, 0), (0, -(hi - lo) / TILE)), den)
    for s, t, up in sorted(gaps):
        if s > at: piece(at, s, low, h)
        if up < h: piece(s, t, up, h)
        at = t
    if at < ln - 1e-6: piece(at, ln, low, h)
def lamp(p, x, d, h, up, across=False, ln=1.24, holes=()):
    """Two bare tubes under a narrow tray."""
    w = (.07, ln / 2); a, b = w[::-1] if across else w
    if over(x - a - .05, x + a + .05, d - b - .05, d + b + .05, holes): return
    p.box(x - a, x + a, d - b, d + b, h, h + .055, 'lamp', 1, '', 10); n = .04 if up - h > .3 else -.02; p.box(x - a + (0 if across else .02), x + a - (0 if across else .02), d - b, d + b, h + .055 + max(0, n), h + .10 + max(0, n), 'steel', 1, '', 16)   # some light gets past the tray, up to the ceiling
    if up - h > .12:
        for q in (-ln * .32, ln * .32): p.tube((x + (q if across else 0), d + (0 if across else q), h + .09), 'h', .011, up - h - .09, 'steel', 4, 10)
def column(p, x, d, h, zone, plain=False, m='green', name=None, wide=.14, foot=None, notice=None):
    """An I-beam with a foot.  name puts the station's name on it, facing both ways, and notice a taped-up sheet of paper."""
    big = m == 'ochre'; up = h - (0 if plain else .30)
    for a, b, skip in ((-.13, -.108, 'd-'), (.108, .13, 'd+')):   # two plates to a face, with a seam between them
        for s, t in ((-wide, wide),) if big else ((-wide, -.003), (.003, wide)): p.box(x + s, x + t, d + a, d + b, 0, up, m, 1, 'h+h-' + (skip if big else ''), 28)
    p.box(x - .011, x + .011, d - .108, d + .108, 0, up, m, 1, 'h+h-d+d-', 28)
    if big:   # the L's have two rows of round heads down each face
        for s in (-1, 1): p.quad((x + wide * s, d + s * .13, 0), (-2 * wide * s, 0, 0), (0, 0, up), 'rivets', ((0, up / .72), (1, 0), (0, -up / .72)), 28)
    if not plain:
        p.box(x - wide - .06, x + wide + .06, d - .19, d + .19, 0, .03, foot or m, 1, 'h-'); p.box(x - wide - .03, x + wide + .03, d - .16, d + .16, .03, .24, foot or m, 1, 'h-'); p.box(x - wide - .05, x + wide + .05, d - .18, d + .18, h - .34, h - .30, m)
    if name is not None:
        for s in (-1, 1): p.quad((x + .15 * s, d + s * .146, 1.62), (-.30 * s, 0, 0), (0, 0, .42), 'plates', ((0, name / 4 + .25), (1, 0), (0, -.25)), 50)
    if notice is not None:
        for s in (-1, 1): k = (notice + (s > 0)) % 4; p.quad((x + .118 * s, d + s * .134, 1.28), (-.236 * s, 0, 0), (0, 0, .355), 'notice', ((k / 4, 1), (.25, 0), (0, -1)), 50)
    if zone: block(p, x - wide - .02, x + wide + .02, d - .16, d + .16, zone)
def beam(p, x0, x1, d0, d1, h):
    if x1 - x0 < d1 - d0: x = (x0 + x1) / 2; p.box(x - .1, x + .1, d0, d1, h - .30, h - .27, 'cream', 1.2, 'd+d-', 20); p.box(x - .012, x + .012, d0, d1, h - .27, h, 'cream', 1.2, 'd+d-h+h-', 20)
    else: d = (d0 + d1) / 2; p.box(x0, x1, d - .09, d + .09, h - .24, h - .21, 'cream', 1.2, 'x+x-', 20); p.box(x0, x1, d - .012, d + .012, h - .21, h, 'cream', 1.2, 'x+x-h+h-', 20)

def girder(p, x, d0, d1, h, deep=.42):
    """A plate girder along the columns: a web, a wide foot, and stiffeners."""
    lo = h - deep; p.box(x - .018, x + .018, d0, d1, lo, h, 'cream', 1.2, 'd+d-h+h-', 24); p.box(x - .16, x + .16, d0, d1, lo - .028, lo, 'cream', 1.2, 'd+d-', 24)
    for s in (-1, 1): p.box(min(x + s * .018, x + s * .10), max(x + s * .018, x + s * .10), d0, d1, lo, lo + .014, 'cream', 1.2, 'd+d-h-' + ('x-' if s > 0 else 'x+'), 18)
    for i in range(round((d1 - d0) / 1.5)): d = d0 + .75 + i * 1.5; p.box(x - .13, x + .13, d - .012, d + .012, lo, h, 'cream', .8, 'h+h-', 20)
def joist(p, x0, x1, d, h, deep=.22): p.box(x0, x1, d - .009, d + .009, h - deep, h, 'cream', 1.2, 'x+x-h+h-', 20); p.box(x0, x1, d - .08, d + .08, h - deep - .018, h - deep, 'cream', 1.2, 'x+x-', 20)

def board(b):
    """b is (letters, words, arrow, side of the arrow, the platforms it points to).  Returns its place on the sheet."""
    b = tuple(tuple(v) if isinstance(v, list) else v for v in b)
    if b not in BOARDS: BOARDS.append(b)
    return BOARDS.index(b)
def sign(p, x, d, front, back, up, h=2.18, zone=None, w=2.4):
    """front faces people walking toward +d, back faces people coming the other way."""
    hh = .45; READABLE.append((p.room, p.o + p.spin((x, d + .03, 0)), p.spin((1, 0, 0)), p.spin((0, 1, 0)), w / 2, p.o[2] + h, p.o[2] + h + hh, zone or 'sign'))
    for b, P, U, way in ((front, (x - w / 2, d, h), (w, 0, 0), 1), (back, (x + w / 2, d + .06, h), (-w, 0, 0), -1)):
        if b is None: p.quad(P, U, (0, 0, hh), 'dark', ((0, 0), (1, 0), (0, .2)), 20); continue
        i = board(b); u, v = i % 2 * .5, i // 2 * 3 / 64; p.quad(P, U, (0, 0, hh), 'sign_board', ((u, v + 3 / 64), (.5, 0), (0, -3 / 64)), 50)
        if zone and b[2] and b[4]:
            q = p.o + p.spin((x, d - .8 * way, 0)); f = p.spin((0, way, 0)); PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {b[2].replace(" ", "_")} {",".join(b[4])}', zone, q[0], q[1])
    p.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 20)
    if up > h + hh + .03:
        for q in (-w/2+.3, w/2-.3): p.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 12)
def framed(p, a, b, m, z=.85, tall=1.40, edge='steel'):
    """A picture on a wall, from a to b, seen from the right-hand side."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; n = V(u[1], -u[0], 0) / np.linalg.norm(u); e = u / np.linalg.norm(u) * .05
    for s, t, lo, hi in ((a - e, a, z - .05, z + tall + .05), (b, b + e, z - .05, z + tall + .05), (a, b, z - .05, z), (a, b, z + tall, z + tall + .05)): p.quad(s + n * .045 + V(0, 0, lo), t - s, (0, 0, hi - lo), edge, ((0, 0), (1, 0), (0, 1)), 20)
    p.quad(a + n * .03 + V(0, 0, z), u, (0, 0, tall), m, ((0, 1), (1, 0), (0, -1)), 40)
def tablet(p, a, u, which, z=1.18, wide=1.84, rows=4): a, u = V(*a, z), V(*u, 0); n = V(u[1], -u[0], 0); p.quad(a - u * wide / 2 + n * .006, u * wide, (0, 0, wide * .3), 'tablets', ((0, (which + 1) / rows), (1, 0), (0, -1 / rows)), 40)
def railing(p, a, b, zone, h=1.07, rails=(.22, .42, .62, .82)):
    """Steel tube, five bars high, on a dark curb.  Stands on the floor from a to b."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; ln = np.linalg.norm(u); u = u / ln; n = max(1, round(ln / 1.3)); R = p.rod
    for z in rails: R((*a[:2], z), (*b[:2], z), .014, 'brushed', 6, 12)
    R((*a[:2], h), (*b[:2], h), .022, 'brushed', 7, 14)
    for i in range(n + 1): q = a + u * ln * i / n; p.tube((q[0], q[1], 0), 'h', .022, h, 'brushed', 7, 12)
    x0, x1, d0, d1 = min(a[0], b[0]) - .05, max(a[0], b[0]) + .05, min(a[1], b[1]) - .05, max(a[1], b[1]) + .05; p.box(x0, x1, d0, d1, 0, .10, 'iron', 1, 'h-', 14)
    if zone: PLAN.rect('block', zone, p.area(x0, x1, d0, d1))
def stair_rails(p, x, d0, d1, h0, h1, bars=(.28, .53, .78)):
    """The same, up the side of a staircase."""
    for z, r in (*((z, .014) for z in bars), (1.02, .022)): p.rod((x, d0, h0 + z), (x, d1, h1 + z), r, 'brushed', 6 if r < .02 else 7, 12)
    n = max(1, round((d1 - d0) / 1.35))
    for i in range(n + 1): t = i / n; p.tube((x, d0 + (d1 - d0) * t, h0 + (h1 - h0) * t), 'h', .022, 1.02, 'brushed', 7, 12)
def iron_fence(p, a, b, zone, h=2.18, posts=4.5, frames=True, girder=None):
    """Black bars you look down through at the trains, navy posts, and red steel frames here and there."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; ln = np.linalg.norm(u)
    if ln < .15: return
    u = u / ln; n = V(u[1], -u[0], 0)
    for z, w in ((.10, .045), (1.10, .022), (h, .030)): p.rod((*a[:2], z), (*b[:2], z), w, 'iron', 4, 10)
    for i in range(int(ln / .155) + 1): q = a + u * min(ln, i * .155); p.tube((q[0], q[1], .1), 'h', .0095, h - .1, 'iron', 4, 6)
    k = max(1, round(ln / posts))
    for i in range(k + 1): q = a + u * ln * i / k; p.box(q[0] - .055, q[0] + .055, q[1] - .055, q[1] + .055, 0, girder[0] if girder else h + .1, 'navy', 1, 'h-', 14)
    if frames:
        for i in range(k):
            q = a + u * ln * (i + .5) / k
            for s, t, lo, hi in ((-.17, -.10, .32, 2.02), (.10, .17, .32, 2.02), (-.17, .17, .25, .32), (-.17, .17, 2.02, 2.09)): c, e = q + u * s, q + u * t; x0, x1, d0, d1 = min(c[0], e[0]) - abs(n[0]) * .05, max(c[0], e[0]) + abs(n[0]) * .05, min(c[1], e[1]) - abs(n[1]) * .05, max(c[1], e[1]) + abs(n[1]) * .05; p.box(x0, x1, d0, d1, lo, hi, 'red_steel', .6, '', 16)
    if girder:   # the riveted beam overhead
        lo, hi = girder; x0, x1, d0, d1 = min(a[0], b[0]) - .07, max(a[0], b[0]) + .07, min(a[1], b[1]) - .07, max(a[1], b[1]) + .07; p.box(x0, x1, d0, d1, lo, hi, 'cream', 1.2, 'h+', 20)
    PLAN.rect('block', zone, p.area(min(a[0], b[0]) - .06, max(a[0], b[0]) + .06, min(a[1], b[1]) - .06, max(a[1], b[1]) + .06))
def conduits(p, at, d0, d1, h, across=False, sizes=(.045, .028, .028, .02), m='cream'):
    """A bundle of pipes along the ceiling."""
    o = 0.
    for r_ in sizes:
        o += r_
        for a, b in cuts(d0, d1, 9.): p.tube((a, at + o, h - r_) if across else (at + o, a, h - r_), 'x' if across else 'd', r_, b - a, m, 6, 8)
        o += r_ + .012
def border(p, x0, x1, d0, d1): plate(p, x0, x1, d0, d1, .004, 'floor_edge', den=26)
def prop(p, name, x, d, zone, turn=0, foot=None, h=0.):
    """Something from props.py.  Its front looks toward -d until it is turned.  foot is the floor it takes up, across and deep."""
    q = p.o + p.spin((x, d, 0)); PLAN.spot(f'prop {name} @ {(turn + round(math.degrees(math.atan2(p.s, p.c)))) % 360:.0f} {p.o[2]:.2f} {h:.2f} {zone}', zone, q[0], q[1])
    if name == 'clock': READABLE.append((p.room, q, p.spin((1, 0, 0)), p.spin((0, 1, 0)), 1.0, p.o[2] + 2.16, p.o[2] + 2.62, zone))
    if foot: w, l = foot if turn % 180 == 0 else foot[::-1]; block(p, x - w / 2, x + w / 2, d - l / 2, d + l / 2, zone)
def old_wall(p, a, b, z=.35, tall=1.75):
    """A piece of the first station, left showing inside a red steel frame."""
    a2, b2 = V(*a, 0), V(*b, 0); u = b2 - a2; ln = np.linalg.norm(u); n = V(u[1], -u[0], 0) / ln; e = u / ln * .07
    for s, t, lo, hi in ((a2 - e, a2, z - .07, z + tall + .07), (b2, b2 + e, z - .07, z + tall + .07), (a2, b2, z - .07, z), (a2, b2, z + tall, z + tall + .07)): p.quad(s + n * .10 + V(0, 0, lo), t - s, (0, 0, hi - lo), 'red_steel', ((0, 0), (.3, 0), (0, .3)), 24)
    p.quad(a2 + n * .03 + V(0, 0, z), u, (0, 0, tall), 'wall_old', ((.2, .74), (ln / BAY, 0), (0, -tall / TILE)), 40)
    for s, w in ((a2 - e + n * .10, -n * .10), (b2 + e, n * .10)): p.quad(s + V(0, 0, z - .07), w, (0, 0, tall + .14), 'red_steel', ((0, 0), (.1, 0), (0, .3)), 12)

def treads(p, x0, x1, d0, n, rise, h0=0.):
    w = x1 - x0
    for i in range(n):
        d, z = d0 + i * RUN, h0 + i * rise; p.quad((x0, d, z), (w, 0, 0), (0, 0, rise), 'stair', ((0, 0), (w / 1.6, 0), (0, .12)), 30); p.quad((x0, d, z + rise), (w, 0, 0), (0, RUN, 0), 'stair', ((0, .3), (w / 1.6, 0), (0, .2)), 30); p.box(x0, x1, d - .012, d + .035, z + rise - .012, z + rise + .004, 'tactile' if i in (0, n - 1) else 'steel', 1, 'h-x+x-d+', 12)
def rail(p, x, d0, d1, h0, h1, out=0, z=.92):
    """A handrail along a slope.  out is which side its brackets go, 0 stands it on posts."""
    p.rod((x, d0 - .15, h0 + z), (x, d0, h0 + z), .021, 'brushed', 6); p.rod((x, d0, h0 + z), (x, d1, h1 + z), .021, 'brushed', 6); p.rod((x, d1, h1 + z), (x, d1 + .15, h1 + z), .021, 'brushed', 6)
    for i in range(max(2, round((d1 - d0) / 1.5))):
        t = (i + .5) / max(2, round((d1 - d0) / 1.5)); d, h = d0 + (d1 - d0) * t, h0 + (h1 - h0) * t
        if out: p.rod((x, d, h + z - .02), (x + out * .09, d, h + z - .06), .012, 'steel', 4, 10)
        else: p.tube((x, d, h), 'h', .021, z, 'brushed', 6, 12)
def shaft(p, x0, x1, runs, me, m='wall_plain', head=2.5, middle=False):
    """Stairs in a tunnel of their own, climbing toward +d.  runs are (length, climb): climb 0 is a landing."""
    d = h = 0.
    for ln, up in runs:
        if up:
            n = round(up / RISE); ln = n * RUN; treads(p, x0, x1, d, n, up / n, h)
            rail(p, x0 + .09, d, d + ln, h, h + up, -1); rail(p, x1 - .09, d, d + ln, h, h + up, 1)
            if middle: rail(p, (x0 + x1) / 2, d, d + ln, h, h + up); block(p, (x0 + x1) / 2 - .04, (x0 + x1) / 2 + .04, d, d + ln, me)
        else: plate(p, x0, x1, d, d + ln, h, 'floor_tile')
        walk(p, x0, x1, d, d + ln, me, h, h + up)
        for x, s in ((x0, 1), (x1, -1)):
            a, b = (d, d + ln) if s > 0 else (d + ln, d); za, zb = (h, h + up) if s > 0 else (h + up, h); p.quad((x, a, za - .3), (0, b - a, zb - za), (0, 0, head + .3), m, ((a / BAY, 1 - (za - .3) / TILE), ((b - a) / BAY, -(zb - za) / TILE), (0, -(head + .3) / TILE)), 32)
        p.quad((x0, d + ln, h + up + head), (x1 - x0, 0, 0), (0, -ln, -up), 'ceiling_us', ((0, 0), ((x1 - x0) / 3, 0), (0, ln / 3)), 28)
        for i in range(max(1, round(ln / 1.4))): t = (i + .5) / max(1, round(ln / 1.4)); lamp(p, (x0 + x1) / 2, d + ln * t, h + up * t + head - .38, h + up * t + head, True)
        d += ln; h += up
    return d, h
def housing(p, x0, x1, d0, d1, h, zone, m, front=2.35):
    """The outside of a staircase that stands in the middle of a platform.  Its mouth is at d0."""
    a, b = x0 - .12, x1 + .12; wall(p, (a, d1), (a, d0), h, m); wall(p, (b, d0), (b, d1), h, m); wall(p, (b, d1 + .12), (a, d1 + .12), h, m); wall(p, (a, d1 + .12), (a, d1), h, m); wall(p, (b, d1), (b, d1 + .12), h, m)
    p.quad((a, d0, front), (b - a, 0, 0), (0, 0, h - front), 'dark', ((0, 0), (1, 0), (0, .2)), 20)
    for q, w in ((a, .12), (x1, .12)): p.quad((q, d0, 0), (w, 0, 0), (0, 0, front), 'steel', ((0, 0), (.1, 0), (0, 1)), 20)
    block(p, a, x0, d0, d1, zone); block(p, x1, b, d0, d1, zone); block(p, a, b, d0 + 1.12, d1 + .12, zone)
    if d1 - d0 > 5:
        prop(p, 'door_a', a - .02, d0 + 2.2, zone, 270); prop(p, 'door_b', b + .02, d1 - 2.2, zone, 90); prop(p, 'red_recess', b + .02, d0 + 1.2, zone, 90)
        framed(p, (a, d1 - 1.2), (a, d1 - 2.4), 'poster_0', .8, 1.3); framed(p, (b, d0 + 3.2), (b, d0 + 4.4), 'map', .75, 1.4)
    prop(p, 'door_b', (x0 + x1) / 2 - .6, d1 + .13, zone, 180)

def open_stairs(p, x0, x1, up, lower, upper, me, m, ceil=TOP, cut=True):
    """From a platform up to a mezzanine, with tiled sides you can see over.  Climbs toward +d.  Returns the hole it needs."""
    slab = up - ceil; n = round(up / RISE); ln = n * RUN; k = up / ln; a, b = x0 - .12, x1 + .12; PLAN.zone(me); treads(p, x0, x1, 0, n, up / n); walk(p, x0, x1, 0, ln, me, 0, up); foot(p, x0, x1, lower, me); top(p, x0, x1, ln, up, me, upper)
    mouth = .85 / k if cut else 0.; side = .12; d1 = (ceil - side) / k if cut else ln
    for x, s in ((x0, 1), (x1, -1)):   # a low side to the steps, seen from the stairs
        a0, b0 = (0, d1) if s > 0 else (d1, 0); p.quad((x, a0, k * a0 - .3), (0, b0 - a0, k * (b0 - a0)), (0, 0, side + .3), 'steel', ((a0 / 2, 1), ((b0 - a0) / 2, 0), (0, -.3)), 26)
        if cut: wall(p, *(((x, d1), (x, ln)) if s > 0 else ((x, ln), (x, d1))), up, m, low=k * d1 - .3, den=32, lift=up); wall(p, *(((x, mouth), (x, d1)) if s > 0 else ((x, d1), (x, mouth))), up, 'cream', low=ceil, den=20)
        top_ = min(ln, (ceil - 1.06) / k) if cut else ln; stair_rails(p, x + s * -.06, 0, top_, 0, k * top_); rail(p, x + s * .09, top_, ln, k * top_, up, -s) if cut else None
    for x, s in ((a, -1), (b, 1)):     # and from the platform
        a0, b0 = (0, d1) if s > 0 else (d1, 0); p.quad((x, a0, k * a0 - k * d1), (0, b0 - a0, k * (b0 - a0)), (0, 0, k * d1 + side), m, ((a0 / BAY, 1 + k * (d1 - a0) / TILE), ((b0 - a0) / BAY, -k * (b0 - a0) / TILE), (0, -(k * d1 + side) / TILE)), 32)
        if cut: wall(p, *(((x, ln + .12), (x, d1)) if s < 0 else ((x, d1), (x, ln + .12))), ceil, m, den=32)
        x2 = min(x, x - s * .12); p.quad((x2, 0, side), (.12, 0, 0), (0, d1, k * d1), 'steel', ((0, 0), (.1, 0), (0, d1)), 24); p.quad((x2, 0, 0), (.12, 0, 0), (0, 0, side), 'steel', ((0, 0), (.1, 0), (0, 1)), 24)
    wall(p, (b, ln + .12), (a, ln + .12), ceil if cut else up - .2, m, den=32)
    prop(p, 'door_a', (x0 + x1) / 2 - .65, ln + .13, lower, 180); framed(p, ((x0 + x1) / 2 + .25, ln + .12), ((x0 + x1) / 2 + 1.05, ln + .12), 'poster_1', .85, 1.15)
    block(p, a, x0, 0, ln, lower); block(p, x1, b, 0, ln, lower); block(p, a, b, 1.12, ln + .12, lower)
    if not cut: return None
    hole = (x0, x1, mouth, ln)         # through the ceiling, the slab and the floor above
    p.quad((x1, mouth, ceil), (x0 - x1, 0, 0), (0, 0, slab), 'ceiling_us', ((0, 0), ((x1 - x0) / 3, 0), (0, slab / 3)), 30)
    q = Part(p.room if isinstance(p, Part) else p); q.o, q.c, q.s = p.o + V(0, 0, up), p.c, p.s   # steel rails round the hole upstairs
    railing(q, (x0 - .06, ln), (x0 - .06, mouth - .06), None); railing(q, (x1 + .06, mouth - .06), (x1 + .06, ln), None); railing(q, (x0 - .06, mouth - .06), (x1 + .06, mouth - .06), None)
    for x in (x0 - .10, x1 + .10):
        for d in (mouth - .10, ln + .05): q.box(x - .075, x + .075, d - .075, d + .075, 0, 1.92, 'red_steel', 1, 'h+h-', 16)
        q.box(x - .04, x + .04, mouth - .10, ln + .05, 1.87, 1.95, 'red_steel', 1, 'h+h-', 14)
    q.box(x0 - .14, x1 + .14, ln, ln + .09, 1.87, 1.95, 'red_steel', 1, 'h+h-', 14); q.box(x0 - .14, x1 + .14, mouth - .15, mouth - .06, 1.87, 1.95, 'red_steel', 1, 'h+h-', 14)
    block(p, a, x0, mouth - .12, ln, upper); block(p, x1, b, mouth - .12, ln, upper); block(p, a, b, mouth - .12, ln - 1.12, upper)
    return hole

BORE = 15.75     # the tunnel carries on this far past each end of a platform, so trains stick out into the dark
def track(p, x, side, L, wide, wallname=None, tab=None, post='cream', half=1.5, T=TOP, abandoned=False, holes=()):
    """Rails and bed beside a platform edge at x.  With a wall name it has a tiled wall on its far side."""
    far = x + side * wide; lo, hi = min(x, far), max(x, far); A0, A1 = -BORE, L + BORE; UP = T + .3; along = lambda a, b: ((far, a), (far, b)) if side < 0 else ((far, b), (far, a))
    for a, b in cuts(A0, A1): p.quad((lo, a, -1.15), (hi - lo, 0, 0), (0, b - a, 0), 'bed', ((0, 0), ((hi - lo) / 3, 0), (0, (b - a) / 4.5)), 14)
    plate(p, lo, hi, A0, A1, UP, 'iron', True, holes=[(lo, hi, a, b) for a, b in holes], den=12)
    for i in range(int((A1 - A0) / 1.5)):
        d = A0 + .75 + i * 1.5
        if not any(a - .2 < d < b + .2 for a, b in holes): p.box(lo, hi, d - .06, d + .06, T + .02, UP, 'iron', 1, 'h+x+x-', 10)
    p.quad(*(((x, L, -1.15), (0, -L, 0)) if side < 0 else ((x, 0, -1.15), (0, L, 0))), (0, 0, 1.15), 'dark', ((0, .5), (L / 2, 0), (0, -.5)), 12)
    for s, t in ((A0, 0), (L, A1)): wall(p, *(((x, t), (x, s)) if side < 0 else ((x, s), (x, t))), UP, 'stair', low=-1.15, den=12)
    if wallname:
        if abandoned:
            # the side platform nobody has used since the islands opened, walled up with
            # wide windows in bright red frames and full of whatever the station is storing
            gaps = [(4.5 * i + 1.0, 4.5 * i + 4.0, 2.35) for i in range(int(L / 4.5))]
            wall(p, *along(0, L), 3.05, wallname, gaps, den=26); wall(p, *along(0, L), .92, wallname, den=26)
            back = far + side * 2.4; a, b = min(far, back), max(far, back)
            plate(p, a, b, 0, L, 0, 'floor_lex', den=18); plate(p, a, b, 0, L, T, 'iron', True, den=10)
            wall(p, *((back, 0), (back, L)) if side < 0 else ((back, L), (back, 0)), T, 'wall_old', den=18)
            for i in range(int(L / 4.5)):
                d0, d1 = 4.5 * i + 1.0, 4.5 * i + 4.0
                for d in (d0, d1): p.box(min(far, far - side * .14), max(far, far - side * .14), d - .07, d + .07, .85, 2.42, 'red_steel', 1, 'h+h-', 16)
                for h in (.85, 2.35): p.box(min(far, far - side * .14), max(far, far - side * .14), d0, d1, h, h + .07, 'red_steel', 1, 'x+x-', 16)
                p.box(min(far, far - side * .10), max(far, far - side * .10), (d0 + d1) / 2 - .035, (d0 + d1) / 2 + .035, .92, 2.35, 'red_steel', 1, 'h+h-', 14)
                if i % 3 != 2:   # crates, cable reels and sheeted piles in the dark
                    c = far + side * 1.5; p.box(c - .55, c + .55, d0 + .3, d0 + 1.5, 0, 1.05 + (i % 4) * .12, 'wood', 1, '', 12); p.box(c - .42, c + .42, d0 + 1.7, d1 - .25, 0, .78, 'dark', 1, '', 12)
                if i % 5 == 1: lamp(p, far + side * 1.2, (d0 + d1) / 2, T - .35, T, ln=1.2)
        else: wall(p, *along(0, L), 3.05, wallname, low=0, den=26)
        wall(p, *along(0, L), 0, 'stair', low=-1.15, den=12); wall(p, *along(0, L), UP, 'iron', low=3.05, den=10)
        for s, t in ((A0, 0), (L, A1)): wall(p, *along(s, t), UP, 'stair', low=-1.15, den=12); lamp(p, far - side * .25, (s + t) / 2, 2.3, 2.42)
        for i in range(round(L / 1.5) + 1):   # steel between the panels, with a black knee up to the roof
            if abandoned and i % 3: continue
            d = i * 1.5; w = far - side * .10; p.box(min(far, w), max(far, w), d - .05, d + .05, -1.15, 3.05, post, 1, 'h+h-' + ('x-' if side < 0 else 'x+'), 14); p.box(min(far, w), max(far, w), d - .05, d + .05, 3.05, UP, 'iron', 1, 'h+h-' + ('x-' if side < 0 else 'x+'), 10); p.rod((far - side * .06, d, 3.0), (far - side * .62, d, UP), .035, 'iron', 4, 8)
        for b in range(1, int(L / BAY), 3): tab is None or tablet(p, (far - side * .108, (b + .5) * BAY), (0, 1) if side < 0 else (0, -1), tab)
    c = x + side * (half + GAP)
    for q in (-.72, .72): p.box(c + q - .035, c + q + .035, A0, A1, -1.02, -.94, 'brushed', 1, 'h-d+d-', 10)
    q = c + side * 1.33; p.box(q - .04, q + .04, A0, A1, -1.0, -.90, 'steel', 1, 'h-d+d-', 8); p.box(q - .12, q + .12, A0, A1, -.80, -.75, 'cream', 1, 'd+d-', 10)   # the third rail and its cover
    for i in range(int((A1 - A0) / .75)): d = A0 + i * .75 + .2; p.box(c - 1.2, c + 1.2, d, d + .22, -1.15, -1.03, 'tie', 1, 'h-x+x-', 6)
    p.quad((lo, A1, -1.15), (hi - lo, 0, 0), (0, 0, UP + 1.15), 'dark', ((0, 0), (1, 0), (0, 1)), 6); p.quad((hi, A0, -1.15), (lo - hi, 0, 0), (0, 0, UP + 1.15), 'dark', ((0, 0), (1, 0), (0, 1)), 6)
    p.quad(*(((x, 0, T - .02), (0, L, 0)) if side < 0 else ((x, L, T - .02), (0, -L, 0))), (0, 0, .32), 'cream', ((0, 0), (L / 3, 0), (0, .3)), 12)

def island(p, wide, nb, zone, holes, columns, paint, skip=(), T=TOP, inset=1.0, thick=.14, foot=None, flat=False, floor='floor_tile', length=None, cut_h=None, dark=False):
    """The platform itself: floor, yellow edges, columns a metre in under two girders, lamps and pipes.  skip is where there is no roof.
    flat is one smooth painted ceiling, with nothing under it but the lamps."""
    L = length or nb * BAY; X0, X1 = -wide / 2, wide / 2; plate(p, X0 + .62, X1 - .62, 0, L, 0, floor, holes=holes); walk(p, X0, X1, 0, L, zone); block(p, X0 - 1, X1 + 1, -1.2, -.05, zone) if zone == 'lex_up' else None; roof(p, X0, X1, 0, L, T, 'ceiling_flat' if flat else 'ceiling_us', holes=[*holes, *skip]); off = [*holes, *skip]
    for a, b in cuts(0, L, 3.72):
        for x in (X0, X1 - .62): p.quad((x, a, .004), (.62, 0, 0), (0, b - a, 0), 'tactile', ((0, a / 1.24), (1, 0), (0, (b - a) / 1.24)))
    for x in (X0 + inset, X1 - inset):
        for a, b in cuts(0, L): flat or over(x - .1, x + .1, a, b, holes) or girder(p, x, a, b, T)
    for b in range(nb):
        d = b * BAY
        for i in range(3): e = d + .75 + i * 1.5; flat or over(X0, X1, e - .1, e + .1, off) or joist(p, X0, X1, e, T)
        for x in (X0 + inset, X1 - inset):
            if columns and 1 < d < L - 1: column(p, x, d, cut_h if cut_h and over(x - .3, x + .3, d - .3, d + .3, skip) else T if flat else T - .15, zone, m=paint, name=b // 2 % 2 if b % 2 else None, wide=thick, foot=foot, notice=b if b % 6 == (2 if x < 0 else 4) else None)
        if dark and d + 2.25 < L:
            plate(p, X0 + .25, X1 - .25, d + .25, min(L, d + BAY - .25), T - .035, 'iron', True, holes=holes, den=12)
            if over(-1, 1, d + 2, d + 2.5, holes):
                for x in (-2.7, 2.7): lamp(p, x, d + 2.25, T - .42, T, True, 2.0)
            else: lamp(p, 0, d + 2.25, T - .42, T, True, 5.6)
        for x, n in ((X0 + .45, 4.0), (0, 1.24), (X1 - .45, 4.0)):
            if d + 2.25 < L and not dark: lamp(p, x, d + 2.25, T - (.22 if flat else .56), T, ln=n, holes=holes)
    for d in (1.0, L - 1.0): lamp(p, 0, d, T - .42, T, True, min(5.6, wide - 1))
    _s = len(p.room.q)
    for x, h, r, m in ((X0 + 1.45, .30, .045, 'cream'), (X0 + 1.57, .28, .028, 'cream'), (X0 + 1.65, .28, .028, 'cream'), (X0 + .80, .30, .035, 'steel'), (X1 - 1.50, .30, .05, 'cream'), (X1 - 1.62, .28, .025, 'cream'), (X1 - .80, .30, .035, 'steel')) if not flat else ((X0 + .72, .05, .03, 'cream'), (X1 - .72, .05, .03, 'cream'), (0, .05, .035, 'cream')):
        for a, b in cuts(0, L): over(x - .1, x + .1, a, b, holes) or p.tube((x, a, T - h), 'd', r, b - a, m, 6)
    for x in (X0 + 1.25, X1 - 1.25):   # cable tray over each edge, on hangers
        for a, b in cuts(0, L):
            if over(x - .2, x + .2, a, b, off): continue
            p.box(x - .16, x + .16, a, b, T - .40, T - .36, 'cream', 1, 'h+', 10)
            for q in (-.16, .16): p.box(x + q - .012, x + q + .012, a, b, T - .40, T - .30, 'steel', 1, 'h+h-', 10)
            for q in (-.13, .13): p.tube((x + q, a + .2, T - .40), 'h', .008, .40, 'steel', 4, 8)
    for d in np.arange(6., L - 4, 9.):   # crossings, boxes and drops to the columns
        if over(X0, X1, d - .2, d + .2, off): continue
        conduits(p, d, X0 + .3, X1 - .3, T - .32, True, (.034, .024, .02), 'cream' if int(d) % 18 else 'steel')
        x = X0 + 1.25 if int(d / 9) % 2 else X1 - 1.25; p.box(x - .18, x + .18, d - .24, d + .24, T - .34, T - .10, 'steel', 1, 'h+', 12); p.tube((x, d, T - .34), 'h', .016, -.22, 'dark', 5, 8)
    noted(p, _s)

def street(p, x0, x1, up, me, out, kind='sidewalk'):
    """Stairs up to the street, climbing toward +d.  me is the stairs and out is the sidewalk.  The last part is open to the
    sky.  Up there people go off both ways, under the sheds round somebody's building work, and out of the game."""
    n = round(up / RISE); ln = n * RUN; k = up / ln; head = 2.5; mouth = (up - head) / k; W = 'wall_mezz'; far = 20.; wide = 20.; PLAN.zone(me); PLAN.zone(out)
    treads(p, x0, x1, 0, n, up / n); rail(p, x0 + .09, 0, ln, 0, up, -1); rail(p, x1 - .09, 0, ln, 0, up, 1); walk(p, x0, x1, 0, ln, me, 0, up)
    for x, s in ((x0, 1), (x1, -1)):   # tiles as far as the roof goes, then paint
        a, b = (0, mouth) if s > 0 else (mouth, 0); p.quad((x, a, k * a - .3), (0, b - a, k * (b - a)), (0, 0, head + .3), W, ((a / BAY, 1 - (k * a - .3) / TILE), ((b - a) / BAY, -k * (b - a) / TILE), (0, -(head + .3) / TILE)), 32)
        a, b = (mouth, ln) if s > 0 else (ln, mouth); p.quad((x, a, k * a - .3), (0, b - a, k * (b - a)), (0, 0, .3 + .02), 'dark', ((0, 0), (1.4, 0), (0, .1)), 24); p.quad((x, a, k * mouth), (0, b - a, 0), (0, 0, up - k * mouth), 'dark', ((0, .1), (1.4, 0), (0, .6)), 24)
    p.quad((x0, mouth, up), (x1 - x0, 0, 0), (0, -mouth, head - up), 'ceiling_us', ((0, 0), ((x1 - x0) / 3, 0), (0, mouth / 3)), 28); lamp(p, (x0 + x1) / 2, mouth * .45, k * mouth * .45 + head - .13, k * mouth * .45 + head, True); p.box(x0, x1, mouth - .12, mouth, up - .36, up + .02, 'iron', 1, 'x+x-', 20)
    q = Part(STREETS.setdefault(out, Room(.4)), *(p.o + p.spin((0, 0, 0)))[:2], p.o[2] + up); q.c, q.s = p.c, p.s   # its own piece, so shop signs don't show through the open cut
    curb = ln + (9. if kind == 'park' else 3.6)
    plate(q, -wide, wide, -5, curb, 0, 'sidewalk', holes=[(x0, x1, mouth, ln)], den=9); plate(q, -wide, wide, curb, far, -.16, 'road', den=5); q.quad((-wide, curb, -.16), (2 * wide, 0, 0), (0, 0, .16), 'sidewalk', ((0, 0), (10, 0), (0, .04)), 6)
    if kind == 'park':
        for a, b in ((-wide, -4.2), (4.2, wide)): plate(q, a, b, -5, curb, .025, 'grass', den=7)
        for x in (-13, -8, -5.5, 5.5, 8.5, 14):
            for d in (ln - 2, ln + 3.5, ln + 7.5): prop(q, 'tree', x + (d % 3), d, out, int(x * 37 + d * 11) % 360)
        for x, t in ((-4.6, 90), (4.6, 270), (-7, 0), (7, 180)): prop(q, 'bench_park', x, ln + 2.2, out, t)
        prop(q, 'canopy', 0, ln, out)
    if kind == 'building':
        prop(q, 'building_front', -12, ln - 1, out, 180); prop(q, 'building_front', 12, ln - 1, out, 180); prop(q, 'elevator', 5.8, ln + 2.6, out, 0, (3.1, 2.5)); prop(q, 'planter', -4.5, ln + 2.8, out); prop(q, 'planter', 3.2, ln + 2.8, out)
    off = (sum(out.encode()) % 40) / 100; band = 3 if kind == 'park' else 2 if kind == 'building' else sum(out.encode()) % 2
    # the corner itself: a cross street, crosswalks both ways, parked cars and a light
    plate(q, 10.5, wide, -5, curb, -.15, 'road', den=5)
    for x in np.arange(11.2, 19, 1.1): plate(q, x, x + .55, curb - 3.2, curb - .4, -.13, 'cream', den=6)
    for d in np.arange(curb + .6, far - 1, 1.1): plate(q, 7.2, 10.2, d, d + .55, -.13, 'cream', den=6)
    for x, n in ((-14, 'car_dark2'), (-8.5, 'car_taxi'), (-3, 'car_suv'), (3.5, 'car_dark2')): prop(q, n, x + off * 4, curb + 7.5, out, 90)
    prop(q, 'traffic_light', 10.2, curb - .4, out, 180); prop(q, 'traffic_light', -10, curb - .4, out, 0)
    for D, s in ((far, 1), (-5., -1)): q.quad((-wide * s, D, -.16), (2 * wide * s, 0, 0), (0, 0, 18), 'street_front', ((off if s > 0 else .37 + off, (band + 1) / 4), (1, 0), (0, -.25)), 2)
    for s in (-1, 1): a, b = (far, -5.) if s > 0 else (-5., far); q.quad((wide * s, a, -.16), (0, b - a, 0), (0, 0, 18), 'street_front', ((.2 if s > 0 else .6, (band + 1) / 4), ((far + 5) / 48, 0), (0, -.25)), 2)
    q.quad((-wide, far, 17.8), (2 * wide, 0, 0), (0, -5 - far, 0), 'sky', ((0, 1), (1, 0), (0, -1)), 2)
    for s in (-1, 1):   # a plywood tunnel round the building work, with one bulb at the near end
        a, b = sorted((s * 11., s * 17.)); d0, d1 = ln - .6, ln + 3.2; q.box(a, b, d0, d1, 2.55, 2.70, 'grass', 1.2, '', 10); q.box(a, b, d1 - .06, d1, 0, 3.7, 'grass', 1.2, 'h-', 10); q.box(a, b, d0, d0 + .06, 0, 3.7, 'grass', 1.2, 'h-', 10); q.box(*sorted((s * 11., s * 11.08)), d0, d1, 2.55, 3.7, 'grass', 1.2, 'h-', 10); q.quad((s * 17, d0 if s < 0 else d1, 0), (0, (d1 - d0) * (1 if s < 0 else -1), 0), (0, 0, 2.6), 'dark', ((0, 0), (1, 0), (0, 1)), 8)
        for d in (d0 + .12, d1 - .12): q.tube((s * 11.1, d, 0), 'h', .03, 2.55, 'steel', 6, 10)
        PLAN.spot(f'away {out} @', out, *(q.o + q.spin((s * 15.5, ln + 1.3, 0)))[:2])
    for x, t in ((-6, 0), (6, 180), (-13, 0), (13, 180)): prop(q, 'street_lamp', x, ln + 2.6, out, t)
    prop(q, 'hydrant', -3.4, ln + 2.7, out); prop(q, 'bike_rack', 8.5, ln + 1.2, out, 90); prop(q, 'bin', -6.5, ln + 1.0, out); prop(q, 'bike_rack', -8.5, ln + .8, out, 90)
    walk(q, -16.5, 16.5, ln, ln + 3.0, out); top(p, x0, x1, ln, up, me, out); prop(q, 'entrance', 0, ln, out); return ln

def turnstiles(p, d, x0, lanes, zone, out):
    """A row of cabinets one metre apart.  The street is at +d and out is which way that is.  Whoever comes in from there has the reader of their lane on the right."""
    for i in range(lanes + 1):
        prop(p, 'turnstile' if i < lanes else 'turnstile_end', x0 + i, d, zone, 180); block(p, x0 + i - .115, x0 + i + .115, d - .75, d + .75, zone)
        if i < lanes: v = p.spin((0, 1, 0)); PLAN.spot(f'gate @ {v[0]:.0f} {v[1]:.0f}', zone, *(p.o + p.spin((x0 + i + .5, d, 0)))[:2])
def fence(p, x0, x1, d, zone, tall=2.05):
    for z in (.10, 1.05, tall): p.box(x0, x1, d - .02, d + .02, z, z + .04, 'dark', 1, 'x+x-', 12)
    for i in range(int((x1 - x0) / .13) + 1): x = x0 + i * .13; p.box(x - .011, x + .011, d - .011, d + .011, .1, tall + .04, 'steel', 1, 'h+h-', 8)
    if zone: block(p, x0, x1, d - .1, d + .1, zone)

def doorway(p, name, zone, platform, e, side, d):
    """From the platform into a train on a sheet of its own, and back.  e is the edge of the platform and d the middle of the doors."""
    strip = lambda a, b, half: p.area(*sorted((e + side * a, e + side * b)), d - half, d + half); walk(p, *sorted((e, e + side)), d - .6, d + .6, zone)
    PLAN.edge(zone, platform, strip(0, 1, .6), strip(-2.2, 1, 1.2)); PLAN.rows.append(('onto', platform, strip(-.5, 0, .55), ('to', zone, name)))
def train(p, name, x, d0, kind, side, drives, zone, stop, L, services, count=None, shared=False):
    """Cars along +d with their middle at x, and the platform on that side.  L is how much of them the platform reaches.
    Two kinds of train that take turns on one track each get a sheet of their own."""
    PLAN.zone(zone, None if shared else PLAN.sheet[stop[1]]); long, half, doors, cars = CARS[kind]; cars = count or cars; q = p.o + p.spin((x, d0, 0)); axis = 'd' if abs(p.spin((0, 1, 0))[1]) > .5 else 'x'; PLAN.spot(f'train {name} @ {axis} {side} {cars} {drives} {zone} {stop[0]} {kind}', zone, q[0], q[1])
    for s in services: PLAN.after.append((f'service {name} ' + ' '.join(map(str, s)), zone, 0, 0))
    aisle = half - (.55 if kind != 'r68' else .85); edges = [.45, *(v for c in doors for v in (c - .95, c + .95)), long - BETWEEN - .45]
    for c in range(cars):
        d = d0 + c * long
        for a, b in zip(edges[::2], edges[1::2]):
            if 0 < d + a and d + b < L: walk(p, x - aisle, x + aisle, d + a, d + b, zone); PLAN.spot(f'seat {name} @', zone, *(p.o + p.spin((x, d + (a + b) / 2, 0)))[:2])
        for k in doors:
            if 0 < d + k - .7 and d + k + .7 < L: walk(p, x - half + .1, x + half - .1, d + k - 1., d + k + 1., zone); PLAN.rect('door ' + name, zone, p.area(min(x + side * (half - .15), x + side * (half + GAP + .12)), max(x + side * (half - .15), x + side * (half + GAP + .12)), d + k - .6, d + k + .6)); shared and doorway(p, name, zone, stop[1], x + side * (half + GAP), side, d + k)
    if shared: e = x + side * (half + GAP); PLAN.rect('beside', stop[1], p.area(*sorted((e, e + side * 1.6)), 0, L), name)
def lit_train(cars, p, x, d0, kind, side, count=None):
    """A stand-in, so the platforms are lit the way they are with a train in."""
    q = Part(cars); q.o, q.c, q.s = p.o, p.c, p.s; long, half, _, n = CARS[kind]; n = count or n; ln = long - BETWEEN
    for c in range(n):
        d = d0 + c * long
        for s in (-1, 1): X = x + s * half; q.quad((X, d if s > 0 else d + ln, 0), (0, ln * s, 0), (0, 0, 2.55), 'train', ((0, 1), (1, 0), (0, -1)), 20)
        q.quad((x - half, d, 2.6), (2 * half, 0, 0), (0, ln, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); q.quad((x - half, d + ln, 2.3), (2 * half, 0, 0), (0, -ln, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); q.quad((x - half, d, .0), (2 * half, 0, 0), (0, ln, 0), 'dark', ((0, 0), (1, 0), (0, 6)), 8)
        for o in (-.6, .6): q.quad((x + o - .1, d + ln - .4, 2.28), (.2, 0, 0), (0, .8 - ln, 0), 'lamp', ((0, 0), (1, 0), (0, 1)), 8)

def bend(room, f, straight=()):
    """Bends a room built straight around a curve. f maps a point to the curve, and long
    rectangles are cut up first so they can follow it. Straight ranges stay where they are,
    which is how the stairs still meet the mezzanine above them."""
    out = []
    for i, (P, U, W, m, uv, den) in enumerate(room.q):
        if any(a <= i < b for a, b in straight): out.append((P, U, W, m, uv, den)); continue
        n = max(1, math.ceil(abs(U[1]) / 2.2)); k = max(1, math.ceil(abs(W[1]) / 2.2))
        for a in range(n):
            for b in range(k):
                q = P + U * a / n + W * b / k; u, w = U / n * (1.04 if abs(U[1]) > .1 else 1), W / k * (1.04 if abs(W[1]) > .1 else 1); c = f(q)
                out.append((c, f(q + u) - c, f(q + w) - c, m, [uv[0] + uv[1] * a / n + uv[2] * b / k, uv[1] / n, uv[2] / k], den))
    room.q = out

def services(p, x0, x1, d0, d1, h, across=False):
    """What a mezzanine ceiling actually carries: cable tray, conduit bundles, a fat pipe
    with hangers, and crossings that do not line up with anything."""
    lo, hi = (d0, d1) if across else (x0, x1); a0, a1 = (x0, x1) if across else (d0, d1); _s = len(p.room.q)
    for f, m, sizes in ((.08, 'cream', (.03, .03, .02)), (.16, 'cream', (.05, .032, .032, .022)), (.30, 'cream', (.06, .04)), (.38, 'cream', (.028, .028, .02, .02)), (.52, 'cream', (.045, .03, .03)), (.68, 'cream', (.042, .03, .03, .02)), (.82, 'cream', (.07, .04)), (.88, 'steel', (.035, .022, .022)), (.96, 'cream', (.028, .02))):
        conduits(p, lo + (hi - lo) * f, a0, a1, h - .14 - .26 * ((f * 37) % 1), across, tuple(q * 1.25 for q in sizes), m)
    for f in (.28, .78):   # cable tray: a dark channel on threaded hangers
        at = lo + (hi - lo) * f
        for a, b in cuts(a0, a1, 4.5):
            q = (a, b, at - .17, at + .17) if across else (at - .17, at + .17, a, b)
            p.box(q[0], q[1], q[2], q[3], h - .36, h - .32, 'cream', 1, 'h+', 10)
            for s in (-1, 1):
                q = (a, b, at + s * .17 - .012, at + s * .17 + .012) if across else (at + s * .17 - .012, at + s * .17 + .012, a, b)
                p.box(q[0], q[1], q[2], q[3], h - .36, h - .26, 'steel', 1, 'h+h-', 10)
            for s in (-.14, .14): p.tube((a + .2, at + s, h - .36) if across else (at + s, a + .2, h - .36), 'h', .009, .36, 'steel', 4, 8)
    for a in np.arange(a0 + 4, a1 - 3, 7.5): conduits(p, a, lo, hi, h - .44, not across, (.055, .038, .026), 'cream')
    for a in np.arange(a0 + 7, a1 - 5, 11.): conduits(p, a, lo, hi, h - .28, not across, (.045, .032, .032), 'steel')
    for f in (.16, .82):   # a fat pipe on hangers, dropping down the wall here and there
        at = lo + (hi - lo) * f
        for a in np.arange(a0 + 3, a1 - 2, 4.5): p.tube((a, at, h - .38) if across else (at, a, h - .38), 'h', .009, .38, 'steel', 4, 8)
        for a in np.arange(a0 + 9, a1 - 6, 18.):
            q = (a, at, h - .38) if across else (at, a, h - .38); p.tube(q, 'h', .035, -.55, 'cream', 6, 10); conduits(p, a + .5, at - .6, at + .6, h - .55, not across, (.02, .02), 'steel')
    for a in np.arange(a0 + 5, a1 - 6, 13.):   # cables that sag between their hangers, and one diagonal
        for f, drop in ((.24, .16), (.58, .22), (.86, .13)):
            at = lo + (hi - lo) * f; pts = [(a + k * 1.6, at, h - .36 - drop * math.sin(math.pi * k / 5)) if across else (at, a + k * 1.6, h - .36 - drop * math.sin(math.pi * k / 5)) for k in range(6)]
            for q, r in zip(pts, pts[1:]): p.rod(q, r, .013, 'dark', 5, 8)
    for a in np.arange(a0 + 2.5, a1 - 2, 5.5):   # junction boxes
        at = lo + (hi - lo) * (.2 + .6 * ((a * 37) % 10) / 10)
        q = (at - .16, at + .16, a - .22, a + .22) if not across else (a - .22, a + .22, at - .16, at + .16)
        p.box(q[0], q[1], q[2], q[3], h - .28, h - .06, 'steel', 1, 'h+', 12)
        p.tube((a, at, h - .28) if across else (at, a, h - .28), 'h', .014, -.22, 'dark', 5, 8)   # a drop to whatever it feeds
    for a in np.arange(a0 + 8, a1 - 6, 17.):   # speakers and a camera, each on its own drop
        at = lo + (hi - lo) * .5; q = (a, at) if across else (at, a)
        p.tube((*q, h - .55), 'h', .016, .55, 'dark', 5, 8); p.box(q[0] - .13, q[0] + .13, q[1] - .09, q[1] + .09, h - .72, h - .55, 'dark', 1, '', 12)
        at = lo + (hi - lo) * .78; q = (a + 6, at) if across else (at, a + 6); p.tube((*q, h - .42), 'h', .014, .42, 'dark', 5, 8); p.box(q[0] - .09, q[0] + .09, q[1] - .09, q[1] + .09, h - .58, h - .42, 'cream', 1, '', 12)
    noted(p, _s)

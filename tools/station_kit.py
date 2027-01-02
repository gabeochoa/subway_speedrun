# What New York stations are made of: platforms, tracks, stairs, rooms, fare lines, trains, signs.  Every piece goes into a
# Room to be drawn and onto the PLAN for people to walk on.  Shapes on the ground are lists of (x, d) in metres.
import json, os, sys
from rooms import *
from sheets import Plan, hull, inside, pairs
from cars import CARS, BETWEEN, GAP, chairs
BAY, TILE = 4.5, 3.05
RISE = .178       # a step
APRON = .5        # how far one sheet goes on past the edge where people cross to the next
PLAN = Plan(); FLAT_WALLS = []; BOARDS = []; SIGN_COLS = 2; BOARD_CLAIMS = None; BOARD_PROMISES = None   # columns on the sign sheet, and whoever knows what a board says and promises
STREETS = {}; READABLE = []; HANGING = []; SERVICES = []; BLANK = Room()
BUSY = {}; BOXES = {}; OVERHEAD = []; SHADE = []   # where pipes and boxes already are, for each room, which of its rectangles hang from the ceiling, and which are in the dark up there
def noted(p, start): SERVICES.append((p.room, start, len(p.room.q)))
def walk(p, x0, x1, d0, d1, zone): PLAN.floor(zone, p.area(x0, x1, d0, d1), p.level)
def block(p, x0, x1, d0, d1, zone): PLAN.block(zone, p.area(x0, x1, d0, d1))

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
def wall(p, a, b, h, m, gaps=(), low=0., den=40, lift=0.):
    """From a to b, seen from its right-hand side.  A gap is (from, to, top) along the wall."""
    a, b = V(*a, 0), V(*b, 0); ln = np.linalg.norm(b - a); u = (b - a) / ln; at = 0.
    def piece(s, t, lo, hi):
        if m.startswith('wall_') and hi - lo > 2.2: q, r = (p.put(*(a + u * k)[:2]) for k in (s, t)); FLAT_WALLS.append((tuple(q[:2]), tuple(r[:2]), q[2] + lo, r[2] + lo, hi - lo))
        for q, r in cuts(s, t): p.quad(a + u * q + V(0, 0, lo), u * (r - q), (0, 0, hi - lo), m, ((q / BAY, 1 - (lo - lift) / TILE), ((r - q) / BAY, 0), (0, -(hi - lo) / TILE)), den)
    for s, t, up in sorted(gaps):
        if s > at: piece(at, s, low, h)
        if up < h: piece(s, t, up, h)
        at = t
    if at < ln - 1e-6: piece(at, ln, low, h)

# ---- shapes with corners anywhere
def toward(room, a, b, high=None):
    """A Part that stands at a and looks at b, on a floor as high as high says, and how far it is."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1]); h0, h1 = (high(*a[:2]), high(*b[:2])) if high else (0., 0.); return Place(room, a[0], a[1], h0, math.atan2(a[0] - b[0], b[1] - a[1]), (h1 - h0) / max(ln, 1e-6)), ln
def pieces(rings, keep, angle=0., step=BAY):
    """Cuts the part that keep likes into shapes with three or four corners.  keep is told which of the rings a spot is inside."""
    c, s = math.cos(angle), math.sin(angle); R = [[(p[0] * c + p[1] * s, p[1] * c - p[0] * s) for p in r] for r in rings]; E = [(p, q, k) for k, r in enumerate(R) for p, q in pairs(r) if abs(p[1] - q[1]) > 1e-7]; at = [p[1] for r in R for p in r]; lo, hi = min(at), max(at)
    for i, (p, q, k) in enumerate(E):
        for r, t, l in E[i + 1:]:
            if k == l or max(p[1], q[1]) < min(r[1], t[1]) or max(r[1], t[1]) < min(p[1], q[1]): continue
            den = (q[0] - p[0]) * (t[1] - r[1]) - (q[1] - p[1]) * (t[0] - r[0])
            if abs(den) < 1e-9: continue
            a, b = (((r[0] - p[0]) * (w[1] - z[1]) - (r[1] - p[1]) * (w[0] - z[0])) / den for z, w in ((r, t), (p, q)))
            if -1e-9 <= a <= 1 + 1e-9 and -1e-9 <= b <= 1 + 1e-9: at.append(p[1] + a * (q[1] - p[1]))
    at = sorted([*at, *(i * step for i in range(math.ceil(lo / step), math.floor(hi / step) + 1))]); ys = [at[0]]
    for v in at[1:]: v - ys[-1] > .004 and ys.append(v)
    X = lambda e, y: e[0][0] + (e[1][0] - e[0][0]) * (y - e[0][1]) / (e[1][1] - e[0][1])
    for y0, y1 in zip(ys, ys[1:]):
        m = (y0 + y1) / 2; inn = [False] * len(R); start = None
        for _, e in sorted(((X(e, m), e) for e in E if (e[0][1] > m) != (e[1][1] > m)), key=lambda t: t[0]):
            was = keep(inn); inn[e[2]] = not inn[e[2]]; now = keep(inn)
            if now and not was: start = e
            if now or not was: continue
            l0, l1 = X(start, y0), X(start, y1); r0, r1 = max(l0, X(e, y0)), max(l1, X(e, y1)); xs = [(l0, l1), *((k * step, k * step) for k in range(math.ceil((max(l0, l1) + .2) / step), math.floor((min(r0, r1) - .2) / step) + 1)), (r0, r1)]
            for (a0, a1), (b0, b1) in zip(xs, xs[1:]):
                q = [(a0, y0), *([(b0, y0)] if b0 - a0 > .004 else []), (b1, y1), *([(a1, y1)] if b1 - a1 > .004 else [])]
                if len(q) > 2: yield q
def slab(room, rings, keep, high, m, angle=0., down=False, den=40, tile=None, step=BAY):
    """A floor, or a ceiling when down, of any shape."""
    c, s = math.cos(angle), math.sin(angle); tile = tile or (3. if down else BAY)
    for q in pieces(rings, keep, angle, step):
        P = [(x * c - y * s, x * s + y * c) for x, y in q]; P = [(x, d, high(x, d)) for x, d in P]; uv = [(x / tile, y / tile) for x, y in q]
        if down: P, uv = P[::-1], uv[::-1]
        (room.tri if len(P) == 3 else room.face)(*P, m, uv, den)
def upright(room, a, b, low, high, m, den=40, lift=None, at=(), step=BAY):
    """A wall from a to b, seen from its right-hand side, from low to high.  Those are heights, or say how high at a spot."""
    f, g = (h if callable(h) else (lambda x, d, h=h: h) for h in (low, high)); base = f if lift is None else lift; a, b = V(*a[:2]), V(*b[:2]); ln = float(np.linalg.norm(b - a))
    if ln < .02: return
    if m.startswith('wall_') and ln > .5: FLAT_WALLS.append((tuple(a), tuple(b), f(*a), f(*b), min(g(*a) - f(*a), g(*b) - f(*b))))   # somewhere to hang things
    for s, t in cuts(0, ln, step, at):
        p, q = a + (b - a) * s / ln, a + (b - a) * t / ln; l0, l1, h0, h1 = f(*p), f(*q), g(*p), g(*q)
        if h0 - l0 < .012 and h1 - l1 < .012: continue
        h0, h1 = max(h0, l0), max(h1, l1); uv = lambda k, h, o: ((k / BAY), 1 - (h - o) / TILE); u, w = base(*p), base(*q); room.face((*p, l0), (*q, l1), (*q, h1), (*p, h0), m, (uv(s, l0, u), uv(t, l1, w), uv(t, h1, w), uv(s, h0, u)), den)
def clockwise(ring): return ring if sum(a[0] * b[1] - b[0] * a[1] for a, b in pairs(ring)) < 0 else ring[::-1]   # so that the inside is on the right
def on_line(a, b, p, q, slack=.12):
    """The part of the edge from a to b that p to q lies along, as distances from a, or nothing."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    if ln < 1e-6: return None
    u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); (s, i), (t, k) = (((r[0] - a[0]) * u[0] + (r[1] - a[1]) * u[1], abs((r[0] - a[0]) * u[1] - (r[1] - a[1]) * u[0])) for r in (p, q)); s, t, i, k = (s, t, i, k) if s < t else (t, s, k, i)
    if t - s < 1e-6: return None
    lo, hi = max(0., s), min(ln, t); f = lambda v: i + (k - i) * (v - s) / (t - s)
    return (lo, hi) if hi - lo > .05 and max(f(lo), f(hi)) < slack else None

# ---- small steel
def disc(p, x, d, h, r, m, n=8, den=14):
    """A round plate, seen from below."""
    c = [(x + r * math.cos(t), d + r * math.sin(t), h) for t in ((k + .5) * 2 * math.pi / n for k in range(n))]; uv = lambda q: ((q[0] - x) / .6 + .5, (q[1] - d) / .6 + .5)
    for i in range(n // 2 - 1): q = [c[n - 1 - i], c[n - 2 - i], c[i + 1], c[i]]; p.face(*q, m, [uv(v) for v in q], den)
def crowded(p, pts, gap=.42, what=BUSY):
    """Is something already hanging at any of these places?"""
    q = what.get(id(getattr(p, 'room', p))); return bool(q) and bool((np.linalg.norm(np.array(q)[None] - np.array(pts)[:, None], axis=2) < gap).any())
def claim(p, pts, what=BUSY): what.setdefault(id(getattr(p, 'room', p)), []).extend((float(q[0]), float(q[1])) for q in pts)
def lamp(p, x, d, h, up, across=False, ln=1.24, holes=(), house=None, parts=0, stays=0.):
    """Two bare tubes side by side in a gray trough.  The trough can be longer than they are, and hold more than one pair end to end.
    One in three has a speaker in the end of it."""
    H = (house or ln + .26) / 2; a, b = (H, .15) if across else (.15, H)
    if over(x - a, x + a, d - b, d + b, holes): return
    r_ = p.room.q if hasattr(p, 'room') else p.q; first = len(r_)
    def part(s, t, u, v, lo, hi, m, skip, den=14): p.box(*((x + s, x + t, d + u, d + v) if across else (x + u, x + v, d + s, d + t)), lo, hi, m, 1, skip if across else skip.translate(str.maketrans('xd', 'dx')), den)
    k = parts or (2 if ln > 2.3 else 1); one = ln / k
    for i in range(k):
        s = -ln / 2 + i * one + .02
        for u in (-.058, .058): part(s, s + one - .04, u - .021, u + .021, h + .008, h + .048, 'lamp', 'h+x+x-', 10)
    part(-H, H, -.15, .15, h + .060, h + .125, 'steel', 'h+x+x-d+d-'); part(-H, H, -.15, .15, h + .060, h + .125, 'housing', 'h-')
    for u in (-.15, .137): part(-H, H, u, u + .013, h + .012, h + .060, 'housing', 'h+x+x-')
    for s, t in ((-H, -ln / 2), (ln / 2, H)): part(s, t, -.137, .137, h + .012, h + .060, 'housing', 'h+d+d-')
    q = p.put(x, d) if hasattr(p, 'put') else (x, d); s = (H + ln / 2) / 2
    if H - ln / 2 > .24 and int(abs(q[0] * 3.1 + q[1] * 1.7)) % 3 == 0: disc(p, x + (s if across else 0), d + (0 if across else s), h + .010, .10, 'dark')
    rods = len(r_)
    if up - h > .15:
        for q in (-H * .72, H * .72): p.tube((x + (q if across else 0), d + (0 if across else q), h + .125), 'h', .010, up - h - .125, 'steel', 4, 10)
    HANGING.append((r_, first, rods, len(r_), max(0., up - h - .135 - stays), stays > 0))   # how much further up it could go, and whether pipes keep it down
def column(p, x, d, h, zone, plain=False, m='green', name=None, wide=.14, foot=None, notice=None, rivets=True, round_=False):
    """An I-beam with a foot.  name puts the station's name on it, facing both ways, and notice a taped-up sheet of paper."""
    if round_:   # or a round one, with a ring at the top and the bottom
        p.tube((x, d, 0), 'h', .15, h, m, 14, 24); [p.tube((x, d, a), 'h', r_, t, m, 14, 16) for a, r_, t in ((0, .23, .05), (.05, .20, .10), (h - .14, .20, .14))]; zone and block(p, x - .18, x + .18, d - .18, d + .18, zone); return
    big = m == 'ochre' and rivets; up = h - (0 if plain else .30)
    for a, b, skip in ((-.13, -.108, 'd-'), (.108, .13, 'd+')):   # two plates to a face, with a seam between them
        for s, t in ((-wide, wide),) if big else ((-wide, -.003), (.003, wide)): p.box(x + s, x + t, d + a, d + b, 0, up, m, 1, 'h+h-' + (skip if big else ''), 28)
    p.box(x - .011, x + .011, d - .108, d + .108, 0, up, m, 1, 'h+h-d+d-', 28)
    if big:   # the L's have two rows of round heads down each face
        for s in (-1, 1): p.quad((x + wide * s, d + s * .13, 0), (-2 * wide * s, 0, 0), (0, 0, up), 'rivets', ((0, up / .72), (1, 0), (0, -up / .72)), 28)
    if not plain:
        if big: p.box(x - wide - .06, x + wide + .06, d - .19, d + .19, 0, .03, foot or m, 1, 'h-'); p.box(x - wide - .03, x + wide + .03, d - .16, d + .16, .03, .24, foot or m, 1, 'h-')
        else: p.box(x - wide - .035, x + wide + .035, d - .165, d + .165, 0, .02, foot or m, 1, 'h-'); p.box(x - wide - .012, x + wide + .012, d - .142, d + .142, .02, .11, foot or m, 1, 'h-')
        if m in ('green', 'grass'): [p.box(x - wide - .02, x + wide + .02, min(d + q * .115, d + q * .15), max(d + q * .115, d + q * .15), h - .34, h, m, 1, 'h+', 16) for q in (-1, 1)]   # a flat plate on each face
        else: p.box(x - wide - .05, x + wide + .05, d - .18, d + .18, h - .34, h - .30, m)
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

# ---- signs and things
def board(b):
    """b is (letters, words, arrow, side of the arrow, the platforms it points to).  Returns its place on the sheet."""
    b = tuple(tuple(v) if isinstance(v, list) else v for v in b)
    if b not in BOARDS: BOARDS.append(b)
    return BOARDS.index(b)
WAYS = {'^': 'up', 'v': 'up', '<': 'left', '>': 'right', '<^': 'up_left', 'v<': 'up_left', '^>': 'up_right', 'v>': 'up_right'}
def long_board(w, *items, to=()):
    """A board w metres long, drawn left to right: arrows (^ v < > <^ ^> v< v> uturn), Exit, @ for the wheelchair, (NQ) for letters in a row,
    ((NQRW)) for two rows of them, | to push apart, and words.  to is what its arrows promise: (arrow, platforms)."""
    return 'long', round(w, 2), tuple(items), () if BOARD_PROMISES else tuple((WAYS[a], tuple(q)) for a, q in to)   # derived promises aren't part of the drawn face, so they don't waste sheet places
def promises(b, zone=None):
    if BOARD_PROMISES and zone: return BOARD_PROMISES(b, zone)
    return b[3] if b[0] == 'long' else ((b[2].replace(' ', '_'), b[4]),) if b[2] and b[4] else ()
def note_face(p, x, d, h, w, b, zone, kind, era, tag, facing=-1):
    """One drawn face of a sign, written into the plan for the coverage check: where its middle is on its
    zone's sheet, how high its bottom is in the station, which way it looks and which way the words run,
    how wide, and what it claims. Black faces go in too, with no claims, so the check can count them.
    Nothing in the game reads these lines, and they carry no floor, so no route or seed can move."""
    if not BOARD_CLAIMS or not zone: return
    c = p.put(x, d); along = p.put(x + 1, d) - c; along = along / np.hypot(*along[:2]); look = p.put(x, d + 1) - c; look = look / np.hypot(*look[:2]) * facing
    got = BOARD_CLAIMS(b, zone); arrows = [] if not b else [t for t in b[2] if t in WAYS or t == 'uturn'] if b[0] == 'long' else [b[2]] if b[2] else []; sworn = promises(b, zone) if b else ()
    PLAN.spot(f'boardface @ {c[2] + h:.3f} {look[0]:.4f} {look[1]:.4f} {along[0]:.4f} {along[1]:.4f} {w:.3f} {kind} {era} {zone} {tag or "-"} {",".join(got) or "-"} {",".join(arrows) or "-"} {";".join(a + ":" + ",".join(q) for a, q in sworn) or "-"}', zone, c[0], c[1])
def sheet_uv(i): return i % SIGN_COLS / SIGN_COLS, i // SIGN_COLS / 64
def flat_board(p, x, d, b, h, zone=None, era='old', tag=None, kind='flat', reader=None):
    """One face, against a wall or a girder, looking toward -d."""
    w, hh, i = b[1], .45, board(b); u, v = sheet_uv(i); p.box(x - w / 2, x + w / 2, d - .035, d, h, h + hh, 'dark', 1, 'd-d+', 20); p.quad((x - w / 2, d - .035, h), (w, 0, 0), (0, 0, hh), 'sign_board', ((u, v + 1 / 64), (1 / SIGN_COLS, 0), (0, -1 / 64)), 50)
    READABLE.append((p.room, p.put(x, d), p.put(x + 1, d) - p.put(x, d), p.put(x, d + 1) - p.put(x, d), w / 2, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, zone or 'sign')); note_face(p, x, d - .035, h, w, b, zone, kind, era, tag)
    for way, to in promises(b, zone) if zone else (): q = p.put(x, d - 1.); f = p.put(x, d + .05) - p.put(x, d - .05); f /= np.hypot(*f[:2]); PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {way} {",".join(to)}', reader or zone, q[0], q[1])
def sign(p, x, d, front, back, up, h=2.18, zone=None, w=2.4, eras=('old', 'old'), was=(None, None), tag=None, readers=None):
    """front faces people walking toward +d, back faces people coming the other way. eras says which faces
    are new work, and was carries the face that used to be there where the words changed, False for a black
    back, so the coverage check can still count the station as it was."""
    hh = .45; READABLE.append((p.room, p.put(x, d + .03), p.put(x + 1, d) - p.put(x, d), p.put(x, d + 1) - p.put(x, d), w / 2, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, zone or 'sign'))
    for k, (b, P, U, way) in enumerate(((front, (x - w / 2, d, h), (w, 0, 0), 1), (back, (x + w / 2, d + .06, h), (-w, 0, 0), -1))):
        at = d if way > 0 else d + .06; note_face(p, x, at, h, w, b, zone, 'hanging', eras[k] if b or eras[k]=='plain' else 'black', tag, -way)
        if was[k]: note_face(p, x, at, h, w, was[k], zone, 'hanging', 'was', tag, -way)
        if b is None: p.quad(P, U, (0, 0, hh), 'dark', ((0, 0), (1, 0), (0, .2)), 20); continue
        i = board(b); u, v = sheet_uv(i); p.quad(P, U, (0, 0, hh), 'sign_board', ((u, v + 1 / 64), (1 / SIGN_COLS, 0), (0, -1 / 64)), 50)
        for arrow_, to in promises(b, zone) if zone else ():
            q = p.put(x, d - .8 * way); f = p.put(x, d + .05 * way) - p.put(x, d - .05 * way); f /= np.hypot(*f[:2]); PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {arrow_} {",".join(to)}', readers[k] if readers else zone, q[0], q[1])   # a stair board's back is read from the stairs, which are another sheet
    p.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-', 20)
    for q, top in zip((-w/2+.3, w/2-.3), up if isinstance(up, (tuple, list)) else (up, up)):
        if top > h + hh + .03: p.tube((x + q, d + .03, h + hh), 'h', .011, top - h - hh, 'steel', 5, 12)
def framed(p, a, b, m, z=.85, tall=1.40, edge='steel'):
    """A picture on a wall, from a to b, seen from the right-hand side."""
    a, b = V(*a, 0), V(*b, 0); u = b - a; n = V(u[1], -u[0], 0) / np.linalg.norm(u); e = u / np.linalg.norm(u) * .05
    for s, t, lo, hi in ((a - e, a, z - .05, z + tall + .05), (b, b + e, z - .05, z + tall + .05), (a, b, z - .05, z), (a, b, z + tall, z + tall + .05)): p.quad(s + n * .045 + V(0, 0, lo), t - s, (0, 0, hi - lo), edge, ((0, 0), (1, 0), (0, 1)), 20)
    p.quad(a + n * .03 + V(0, 0, z), u, (0, 0, tall), m, ((0, 1), (1, 0), (0, -1)), 40)
def tablet(p, a, u, which, z=1.18, wide=1.84, rows=4): a, u = V(*a, z), V(*u, 0); n = V(u[1], -u[0], 0); p.quad(a - u * wide / 2 + n * .006, u * wide, (0, 0, wide * .3), 'tablets', ((0, (which + 1) / rows), (1, 0), (0, -1 / rows)), 40)
def prop(p, name, x, d, zone, turn=0, foot=None, h=0.):
    """Something from props.py.  Its front looks toward -d until it is turned.  foot is the floor it takes up, across and deep."""
    q = p.put(x, d); PLAN.spot(f'prop {name} @ {(turn + p.heading(d)) % 360:.1f} {q[2]:.2f} {h:.2f} {zone}', zone, q[0], q[1])
    if name == 'clock': READABLE.append((p.room, q, p.put(x + 1, d) - q, p.put(x, d + 1) - q, 1.0, q[2] + 2.16, q[2] + 2.62, zone))
    if foot: w, l = foot if turn % 180 == 0 else foot[::-1]; block(p, x - w / 2, x + w / 2, d - l / 2, d + l / 2, zone)
def old_wall(p, a, b, z=.35, tall=1.75):
    """A piece of the first station, left showing inside a red steel frame."""
    a2, b2 = V(*a, 0), V(*b, 0); u = b2 - a2; ln = np.linalg.norm(u); n = V(u[1], -u[0], 0) / ln; e = u / ln * .07
    for s, t, lo, hi in ((a2 - e, a2, z - .07, z + tall + .07), (b2, b2 + e, z - .07, z + tall + .07), (a2, b2, z - .07, z), (a2, b2, z + tall, z + tall + .07)): p.quad(s + n * .10 + V(0, 0, lo), t - s, (0, 0, hi - lo), 'red_steel', ((0, 0), (.3, 0), (0, .3)), 24)
    p.quad(a2 + n * .03 + V(0, 0, z), u, (0, 0, tall), 'wall_old', ((.2, .74), (ln / BAY, 0), (0, -tall / TILE)), 40)
    for s, w in ((a2 - e + n * .10, -n * .10), (b2 + e, n * .10)): p.quad(s + V(0, 0, z - .07), w, (0, 0, tall + .14), 'red_steel', ((0, 0), (.1, 0), (0, .3)), 12)
def stair_rails(p, x, d0, d1, h0, h1, bars=(.28, .53, .78)):
    """The same, up the side of a staircase."""
    for z, r in (*((z, .014) for z in bars), (1.02, .02)): p.rod((x, d0, h0 + z), (x, d1, h1 + z), r, 'brushed', 8, 12)
    for d,h,w in ((d0,h0,-1),(d1,h1,1)):
        pts=[(x,d+w*(.18-.18*math.cos(t)),h+1.02-.18*math.sin(t)) for t in (0,.5,1,1.57)]
        for a,b in zip(pts,pts[1:]): p.rod(a,b,.02,'brushed',8,12)
    n = max(1, round((d1 - d0) / 1.35))
    for i in range(n + 1): t = i / n; p.tube((x, d0 + (d1 - d0) * t, h0 + (h1 - h0) * t), 'h', .022, 1.02, 'brushed', 7, 12)
def conduits(p, at, d0, d1, h, across=False, sizes=(.045, .028, .028, .02), m='cream'):
    """A bundle of pipes along the ceiling."""
    o = 0.
    for r_ in sizes:
        o += r_
        for a, b in cuts(d0, d1, 9.): p.tube((a, at + o, h - r_) if across else (at + o, a, h - r_), 'x' if across else 'd', r_, b - a, m, 6, 8)
        o += r_ + .012
def border(p, x0, x1, d0, d1): plate(p, x0, x1, d0, d1, .004, 'floor_edge', den=26)

def railing(room, a, b, high, zones=(), h=1.07):
    """Steel tube, five bars high, on a dark curb."""
    q, ln = toward(room, a, b, high)
    if ln < .25: return
    n = max(1, round(ln / 1.3))
    for z, r in ((.22, .014), (.42, .014), (.62, .014), (.82, .014), (h, .022)): q.rod((0, 0, z), (0, ln, z), r, 'brushed', 6 if r < .02 else 7, 12)
    for i in range(n + 1): q.tube((0, ln * i / n, 0), 'h', .022, h, 'brushed', 7, 12)
    q.box(-.05, .05, 0, ln, 0, .10, 'iron', 1, 'h-', 14)
    for z in zones: PLAN.block(z, q.area(-.05, .05, 0, ln))
def bars(room, a, b, high, zones=(), tall=2.05, step=.13):
    """The black fence between those who have paid and those who have not."""
    q, ln = toward(room, a, b, high)
    if ln < .06: return
    for z in (.10, 1.05, tall): q.box(-.02, .02, 0, ln, z, z + .04, 'dark', 1, 'd+d-', 12)
    for i in range(int(ln / step) + 1): q.box(-.011, .011, i * step - .011, i * step + .011, .1, tall + .04, 'iron', 1, 'h+h-', 8)
    for z in zones: PLAN.block(z, q.area(-.05, .05, 0, ln))
def iron_fence(room, a, b, high, zones=(), lid=None, h=2.06, posts=2.1, columns=4.2):
    """Black bars you look down through at the trains, with thin posts and a tall red frame here and there.  columns is how far apart the blue
    columns in it are, and they carry a riveted girder with pictures up to the roof.  0 is a fence that stands by itself."""
    q, ln = toward(room, a, b, high)
    if ln < .15: return
    q.box(-.09, .09, 0, ln, 0, .13, 'dark', 1, 'h-', 14)
    for z, w in ((.20, .020), (1.08, .018), (h, .028)): q.rod((0, 0, z), (0, ln, z), w, 'iron', 5, 10)
    for i in range(int(ln / .145) + 1): q.tube((0, min(ln, i * .145), .13), 'h', .0085, h - .13, 'iron', 4, 6)
    n = max(1, round(ln / posts))
    for i in range(n + 1): q.box(-.032, .032, max(0, ln * i / n - .032), min(ln, ln * i / n + .032), 0, h + .09, 'iron', 1, 'h-', 12)
    k = max(1, round(ln / (columns or 4.4)))
    for i in range(k) if ln > 2 else ():
        d = ln * (i + .5) / k + .37
        for s, t, lo, hi in ((-.17, -.11, .22, 1.98), (.11, .17, .22, 1.98), (-.17, .17, .15, .22), (-.17, .17, 1.98, 2.05)): q.box(-.05, .05, d + s, d + t, lo, hi, 'red_steel', .6, '', 16)
    if columns and lid:
        for i in range(k + 1): d = ln * i / k; e = q.put(0, d); q.box(-.13, .13, max(0, d - .13), min(ln, d + .13), 0, 2.05, 'navy', 1, 'h+h-', 16); [PLAN.block(z, q.area(-.13, .13, max(0, d - .13), min(ln, d + .13)), .04) for z in zones]
        n = max(1, round(ln / 2.6)); w = ln / n; kinds = (5, 4, 6, 7, 4, 6) if zones and zones[0] == 'bridge_n' else (0, 2, 1, 3, 2, 0, 3, 1)
        for i in range(n):   # riveted plates with pictures in them, and plain steel from there to the roof
            for s, t, o in ((w * i, w * (i + 1), .10), (w * (i + 1), w * i, -.10)):
                e, f = q.put(o, s), q.put(o, t); (l0, l1), (h0, h1) = (high(*v[:2]) + 2.05 for v in (e, f)), (lid(*v[:2]) for v in (e, f)); m0, m1 = min(l0 + .65, h0), min(l1 + .65, h1); g = kinds[i % len(kinds)] if w > 1.3 else 7; c = min(1., w / 2.6)
                room.face((*e[:2], l0), (*f[:2], l1), (*f[:2], m1), (*e[:2], m0), 'girder', ((0, (g + 1) / 8), (c, (g + 1) / 8), (c, g / 8), (0, g / 8)), 24); h0 > m0 + .02 and room.face((*e[:2], m0), (*f[:2], m1), (*f[:2], h1), (*e[:2], h0), 'cream', ((0, 1), (w, 1), (w, .6), (0, .6)), 16)
        q.box(-.16, .16, 0, ln, 2.02, 2.06, 'cream', 1.2, 'd+d-', 16)
    for z in zones: PLAN.block(z, q.area(-.06, .06, 0, ln))
def hoop(room, a, b, high, zones=(), h=.96, r=.17):
    """A stainless hoop with one rail halfway up, to keep people in line."""
    q, ln = toward(room, a, b, high); bend = [k * math.pi / 8 for k in range(5)]; pts = [(0, 0, 0), *((0, r - r * math.cos(t), h - r + r * math.sin(t)) for t in bend), *((0, ln - r + r * math.sin(t), h - r + r * math.cos(t)) for t in bend), (0, ln, 0)]
    for e, f in zip(pts, pts[1:]): math.dist(e, f) > .005 and q.rod(e, f, .024, 'brushed', 8, 12)
    q.rod((0, 0, h * .5), (0, ln, h * .5), .019, 'brushed', 7, 12); [q.tube((0, d, 0), 'h', .055, .014, 'brushed', 10, 10) for d in (0, ln)]
    for z in zones: PLAN.block(z, q.area(-.05, .05, 0, ln))
def pickets(room, a, b, high, zones=(), h=1.02, step=.125):
    """Gray flat bars under a rail, the way the railings on the stairs down to the L are."""
    q, ln = toward(room, a, b, high)
    if ln < .1: return
    for z, t in ((.10, .022), (h, .030)): q.box(-.024, .024, 0, ln, z, z + t, 'steel', 1, 'd+d-', 14)
    for i in range(int(ln / step) + 1): d = min(ln, i * step); q.box(-.006, .006, d - .016, d + .016, .11, h, 'steel', 1, 'h+h-', 8)
    n = max(1, round(ln / 1.4)); [q.box(-.025, .025, max(0, ln * i / n - .025), min(ln, ln * i / n + .025), 0, h + .02, 'steel', 1, 'h-', 12) for i in range(n + 1)]
    for z in zones: PLAN.block(z, q.area(-.05, .05, 0, ln))
def grille(room, a, b, high, h=2.2):
    """The park's own iron work: panels of bars with a circle in each, between heavier posts."""
    q, ln = toward(room, a, b, high); k = max(1, round(ln / 1.25)); w = ln / k
    for z, r in ((.12, .024), (.62, .014), (1.42, .014), (h, .030)): q.rod((0, 0, z), (0, ln, z), r, 'iron', 5, 12)
    for i in range(k + 1): q.box(-.03, .03, max(0, i * w - .03), min(ln, i * w + .03), 0, h + .08, 'iron', 1, 'h-', 12)
    for i in range(k):
        for j in range(1, 7): q.tube((0, i * w + w * j / 7, .12), 'h', .009, h - .12, 'iron', 4, 8)
        c = (i + .5) * w; R = .34; pts = [(0, c + R * math.cos(t * math.pi / 8), 1.02 + R * math.sin(t * math.pi / 8)) for t in range(17)]
        for e, f in zip(pts, pts[1:]): q.rod(e, f, .013, 'iron', 4, 10)

# ---- stairs
class Stair:
    """A straight flight, squared up, given its two corners at the bottom and the two at the top."""
    def __init__(self, name, a, b, c, e, h0, h1, lower, upper):
        a, b, c, e = (V(*q[:2]) for q in (a, b, c, e)); self.f, self.t = (a + b) / 2, (c + e) / 2; self.ln = float(np.linalg.norm(self.t - self.f)); self.u = (self.t - self.f) / self.ln; n = V(self.u[1], -self.u[0]); w = float(abs((b - a) @ n) + abs((e - c) @ n)) / 4
        self.name, self.h0, self.h1, self.lower, self.upper, self.x0, self.x1, self.up = name, h0, h1, lower, upper, -w, w, h1 - h0; self.n = max(1, round(self.up / RISE)); self.k = self.up / self.ln; self.p = self.stand(BLANK)
    def stand(self, room): return Place(room, *self.f, self.h0, math.atan2(-self.u[0], self.u[1]))
    def step(self, x, d): return self.h0 + min(self.up, max(0., self.p.back(x, d)[1] * self.k))
    def mouth(self, top): d = self.ln if top else 0.; return tuple(self.p.put(self.x0, d)[:2]), tuple(self.p.put(self.x1, d)[:2])
def climb(st, me, lower, upper, low, high):
    """Lets people up and down.  me is the stairs, lower and upper the rooms at the ends, low and high how high their floors are.  When
    one of those is on another sheet people cross over right where the stairs end."""
    p = st.p
    for a, b, v in ((0, st.x1, 1), (st.x0, 0, -1)): PLAN.floor(me, p.area(a, b, -.12, st.ln + .12), st.step, PLAN.side(p.spin((v, 0, 0))), True)
    for zone, d, way, floor in ((lower, 0., -1, low), (upper, st.ln, 1, high)):
        if PLAN.sheet[zone] == PLAN.sheet[me]: PLAN.floor(me, p.area(st.x0, st.x1, *sorted((d, d + way * .36))), st.step, fill=True); continue
        strip = lambda a, b: p.area(st.x0, st.x1, *sorted((d + way * a, d + way * b)))
        PLAN.floor(zone, strip(-.02, APRON), floor, fill=True)   # wherever stairs end there is floor, and nobody steps on from the side
        for x in (st.x0 - .30, st.x1 + .05): PLAN.block(zone, p.area(x, x + .25, *sorted((d - way * .02, d - way * (APRON + .1)))), 0.)
        PLAN.floor(me, strip(0, APRON), floor); PLAN.hop(me, zone, strip(0, APRON)); PLAN.twin(me, zone, strip(-min(2.5, st.ln / 2), APRON)); PLAN.floor(zone, strip(-APRON, 0), st.step); PLAN.hop(zone, me, strip(-APRON, 0)); PLAN.twin(zone, me, strip(-APRON, 2.5))
def guard(st, zone, d0, d1, thick=.12):
    """Nobody upstairs walks in through the rails round the hole."""
    p, a, b = st.p, st.x0 - thick, st.x1 + thick; [PLAN.block(zone, p.area(*q), .0) for q in ((a, st.x0, d0, d1), (st.x1, b, d0, d1), (a, b, d0 - thick, d0))]
def beneath(st, zone, thick=.12):
    """Nobody on the platform walks under the stairs, or in from the side.  The stairs are on a sheet of their own."""
    p, a, b = st.p, st.x0 - thick, st.x1 + thick; PLAN.block(zone, p.area(a, b, APRON + .02, st.ln + thick), .02); [PLAN.block(zone, p.area(*q), .0) for q in ((a, st.x0, 0, APRON + .1), (st.x1, b, 0, APRON + .1))]
def handrails(p, st, d0=0., d1=None, sides=(True, True)):
    d1 = st.ln if d1 is None else d1
    for x, s, on in ((st.x0 + .09, -1, sides[0]), (st.x1 - .09, 1, sides[1])): on and rail(p, x, d0, d1, d0 * st.k, d1 * st.k, s)
    if st.x1 > 1.25: rail(p, 0, d0, d1, d0 * st.k, d1 * st.k)
def flight(room, st, lid0, lid1, m='wall_plain', roof='ceiling_us', more=.3, lamps=True, above=-99.):
    """Stairs between two walls.  The roof slopes from one ceiling to the other."""
    p = st.stand(room); x0, x1, ln, up = st.x0, st.x1, st.ln, st.up; treads(p, x0, x1, 0, st.n, up / st.n, run=ln / st.n); handrails(p, st); lid = lambda x, d: lid0 + (lid1 - lid0) * min(1, max(0, p.back(x, d)[1] / ln))
    for x, way in ((x0, 1), (x1, -1)): a, b = (p.put(x, d) for d in (-more, ln + more)[::way]); upright(room, a, b, lambda x, d: max(above, st.step(x, d) - .3), lid, m, 32, st.step, (more, more + ln))   # above says how high the walls begin, where there are railings below that
    for a, b in ((-more, 0), (0, ln), (ln, ln + more)): h = [lid(*p.put(0, d)[:2]) - st.h0 for d in (a, b)]; p.quad((x0, b, h[1] - .012), (x1 - x0, 0, 0), (0, a - b, h[0] - h[1]), roof, ((0, 0), ((x1 - x0) / 3, 0), (0, (b - a) / 3)), 28)
    for a, b, h in ((-more, 0, 0.), (ln, ln + more, up)): p.quad((x0, a, h - .006), (x1 - x0, 0, 0), (0, b - a, 0), 'floor_tile', ((0, 0), ((x1 - x0) / BAY, 0), (0, (b - a) / BAY)), 30)
    for i in range(max(1, round(ln / 1.9)) if lamps else 0): t = (i + .5) / max(1, round(ln / 1.9)); h = lid(*p.put(0, ln * t)[:2]) - st.h0; lamp(p, 0, ln * t, h - .13, h, True, min(1.24, x1 - x0 - .3))
def open_stairs(low, high, st, floor, ceil, above, m='wall_plain', beside=lambda x, d: True, walled=False):
    """From a platform up through its ceiling, with tiled sides you can see over.  floor, ceil and above say how high the platform, its
    ceiling and the floor upstairs are.  beside says whether there is floor upstairs at a spot.  walled stairs have nothing beside them down
    there but a wall.  Returns the hole it needs up there."""
    p, up = st.stand(low), st.stand(high); x0, x1, ln, k = st.x0, st.x1, st.ln, st.k; a, b = x0 - .12, x1 + .12; at = lambda x, d: p.put(x, d)[:2]; c0 = ceil(*at(0, 0)) - st.h0; mouth = min(ln - 1., max(.2, (c0 - 1.98) / k)); d1 = min(ln - .02, max(mouth, (ceil(*at(0, ln)) - st.h0 - .12) / k))
    treads(p, x0, x1, 0, st.n, st.up / st.n, run=ln / st.n); side = lambda x, d: st.step(x, d) + .12; under = lambda x, d: st.step(x, d) - .3
    for x, way in ((x0, 1), (x1, -1)):   # seen from the stairs
        run = lambda s, t: [at(x, d) for d in (s, t)[::way]]
        if walled: upright(low, *run(-.3, ln), under, lambda x, d: max(ceil(x, d), above(x, d)) if st.p.back(x, d)[1] > mouth else ceil(x, d), m, 32, st.step, (.3, .3 + mouth)); continue
        upright(low, *run(0, d1), under, side, 'steel', 26); upright(low, *run(mouth, d1), ceil, above, 'cream', 20); upright(low, *run(d1, ln), under, above, m, 32, st.step)
    for x, way in ((a, -1), (b, 1)) if not walled else ():   # and from the platform
        run = lambda s, t: [at(x, d) for d in (s, t)[::way]]
        upright(low, *run(0, d1), floor, side, m, 32); upright(low, *run(d1, ln + .12), floor, ceil, m, 32); x2 = min(x, x + (.12 if x < 0 else -.12)); p.quad((x2, 0, .12), (.12, 0, 0), (0, d1, k * d1), 'steel', ((0, 0), (.1, 0), (0, d1)), 24); p.quad((x2, 0, -.02), (.12, 0, 0), (0, 0, .14), 'steel', ((0, 0), (.1, 0), (0, 1)), 24)
    walled or upright(low, at(b, ln + .12), at(a, ln + .12), floor, ceil, m, 32); walled and slab(low, [[at(x0, -.3), at(x1, -.3), at(x1, mouth), at(x0, mouth)]], lambda i: i[0], ceil, 'ceiling_us', 0., True, 28); upright(low, at(x1, mouth), at(x0, mouth), ceil, above, 'cream' if not walled else 'ceiling_us', 30); st.brow = (mouth, ceil(*at(0, mouth)) - st.h0, above(*at(0, mouth)) - st.h0)
    t = 0. if walled else max(.3, min(ln, (c0 - 1.1) / k)); walled or [stair_rails(p, x - s * .06, 0, t, 0, k * t) for x, s in ((x0, 1), (x1, -1))]; handrails(p, st, t, ln)
    for q, r in (((x0 - .06, ln), (x0 - .06, mouth - .06)), ((x1 + .06, mouth - .06), (x1 + .06, ln)), ((x0 - .06, mouth - .06), (x1 + .06, mouth - .06))):   # rails round the hole upstairs
        e = V(*at(*q)), V(*at(*r)); mid = (e[0] + e[1]) / 2; n = V(e[1][1] - e[0][1], e[0][0] - e[1][0]); n /= np.linalg.norm(n); out = mid + n * .35 if (mid + n * .35 - V(*at(0, (mouth + ln) / 2))) @ (mid - V(*at(0, (mouth + ln) / 2))) > (mid - V(*at(0, (mouth + ln) / 2))) @ (mid - V(*at(0, (mouth + ln) / 2))) else mid - n * .35
        if beside(*out): railing(high, *e, above)
    guard(st, st.upper, mouth, ln); walled or beneath(st, st.lower); return [tuple(q) for q in (at(x0, mouth), at(x1, mouth), at(x1, ln), at(x0, ln))]
def treads(p, x0, x1, d0, n, rise, h0=0., run=.30):
    # One surface for each part of a step. The nosing used to be a second top 4 mm over the
    # tread, which flickered coming up and going down; now the tread starts where the nosing
    # ends, and the nosing keeps its real 12 mm lip over the riser.
    w = x1 - x0
    for i in range(n):
        d, z, nose = d0 + i * run, h0 + i * rise, .10 if i in (0, n - 1) else .08; nose = min(nose, run * .6)
        p.quad((x0, d, z), (w, 0, 0), (0, 0, rise), 'step_paint' if i in (0, n - 1) else 'tread', ((0, 0), (w / 1.6, 0), (0, .12)), 30)
        p.quad((x0, d + nose, z + rise), (w, 0, 0), (0, run - nose, 0), 'tread', ((0, .3 + .2 * nose / run), (w / 1.6, 0), (0, .2 * (run - nose) / run)), 30)
        p.box(x0, x1, d - .012, d + nose, z + rise - .012, z + rise + .004, 'step_paint' if i in (0, n - 1) else 'step_edge', 1, 'h-x+x-d+', 12)
def rail(p, x, d0, d1, h0, h1, out=0, z=.92):
    """A handrail along a slope.  out is which side its brackets go, 0 stands it on posts."""
    p.rod((x, d0, h0 + z), (x, d1, h1 + z), .02, 'brushed', 8)
    for d,h,w in ((d0,h0,-1),(d1,h1,1)):
        pts=[(x,d+w*(.18-.18*math.cos(t)),h+z-.18*math.sin(t)) for t in (0,.4,.8,1.2,1.57)]
        for a,b in zip(pts,pts[1:]): p.rod(a,b,.02,'brushed',8,12)
        p.tube((x,d+w*.18,h),'h',.02,z-.18,'brushed',8,12)
    for i in range(max(2, round((d1 - d0) / 1.5))):
        t = (i + .5) / max(2, round((d1 - d0) / 1.5)); d, h = d0 + (d1 - d0) * t, h0 + (h1 - h0) * t
        if out: p.rod((x, d, h + z - .02), (x + out * .09, d, h + z - .06), .012, 'steel', 4, 10)
        else: p.tube((x, d, h), 'h', .021, z, 'brushed', 6, 12)

# ---- tracks and platforms.  p stands at the south end of the platform, in the middle, and looks uptown
def bed(p, lo, hi, c, a, b, rail=1, bway=False, low=-1.15):
    """Gravel, rails, ties and the third rail, between lo and hi with the middle of the train at c.  rail is which side the third one is on.
    A higher low is a shallow invert where another room is under the track, its steel squeezed with it."""
    z = lambda v: low + (v + 1.15) * (1. if low < -1 else .28)
    for s, t in cuts(a, b): p.quad((lo, s, low), (hi - lo, 0, 0), (0, t - s, 0), 'dark' if low > -1 else 'bed_bway' if bway else 'bed', ((0, 0), ((hi - lo) / 3, 0), (0, (t - s) / 4.5)), 14)
    for q in (-.72, .72): p.box(c + q - .035, c + q + .035, a, b, z(-1.02), z(-.94), 'brushed', 1, 'h-d+d-', 10)
    q = c + rail * 1.33; p.box(q - .04, q + .04, a, b, z(-1.0), z(-.90), 'steel', 1, 'h-d+d-', 8); p.box(q - (.15 if bway else .12), q + (.15 if bway else .12), a, b, z(-.86 if bway else -.80), z(-.83 if bway else -.75), 'steel' if bway else 'cream', 1, 'd+d-', 10); [p.box(q - .13, q + .13, d - .03, d + .03, low, z(-.86), 'iron', 1, 'h+h-', 6) for d in np.arange(a + 1, b, 3.05)] if bway else None
    step=.57 if bway else .75
    for i in range(int((b - a) / step)): d = a + i * step + .2; [p.box(c+q-(.4 if bway else .3),c+q+(.4 if bway else .3),d,d+(.3 if bway else .24),low,z(-1.00),'stair' if bway else 'tie',1,'x+x-',8) for q in (-.72,.72)]
    for x in (lo+.25,hi-.25): p.tube((x,a,z(-1.08)),'d',.025,b-a,'iron',6,10)
def cap(p, lo, hi, d, way, up): p.quad(*(((lo, d, -1.15), (hi - lo, 0, 0)) if way > 0 else ((hi, d, -1.15), (lo - hi, 0, 0))), (0, 0, up + 1.15), 'dark', ((0, 0), (1, 0), (0, 1)), 6)   # where the tunnel goes off into the dark
def over_track(p, lo, hi, a, b, up, m='iron'):
    plate(p, lo, hi, a, b, up, m, True, den=12)
    for i in range(int((b - a) / 1.5)): d = a + .75 + i * 1.5; p.box(lo, hi, d - .06, d + .06, up - .22, up, 'iron', 1, 'h+x+x-', 10)
def lip(p, x, side, a, b, T=None, low=-1.15):
    """The edge of the platform, from the track: dirty concrete with low arches in it, every 4.5 m.  side is which way the track is."""
    face = lambda h, t, m, uv, s=a, e=b, x=x: p.quad(*(((x, e, h), (0, s - e, 0)) if side < 0 else ((x, s, h), (0, e - s, 0))), (0, 0, t), m, uv, 12)
    stone = lambda s, e, lo, hi: face(lo, hi - lo, 'stair', ((s / 2, 0), ((e - s) / 2, 0), (0, (lo - hi) / 2)), s, e)
    if low > -.5: stone(a, b, low, 0); T and face(T - .02, .22, 'cream', ((0, 0), ((b - a) / 3, 0), (0, .3))); return
    d = a; SPRING, CROWN, W, IN = -.62, -.34, 1., x - side * .5
    while d < b - .01:
        e = min(b, d + 4.5); c = (d + e) / 2
        if e - d < 2.4: stone(d, e, -1.15, 0); d = e; continue
        stone(d, c - W, -1.15, 0); stone(c + W, e, -1.15, 0); stone(c - W, c + W, CROWN, 0); face(-1.15, .82, 'dark', ((0, .5), (1, 0), (0, -.5)), c - W, c + W, IN); p.quad((min(x, IN), c - W, -1.15), (abs(IN - x), 0, 0), (0, 2 * W, 0), 'stair', ((0, 0), (.25, 0), (0, 1)), 8)
        for q, way in ((c - W, 1), (c + W, -1)): f, g = (x, IN) if way * side > 0 else (IN, x); p.quad((f, q, -1.15), (g - f, 0, 0), (0, 0, SPRING + 1.15), 'stair', ((0, 0), (.25, 0), (0, .25)), 8)
        arch = [(c - W + 2 * W * k / 10, SPRING + (CROWN - SPRING) * math.sin(math.pi * k / 10)) for k in range(11)]
        for (y0, z0), (y1, z1) in zip(arch, arch[1:]):
            f = [((x, y0, z0), (x, y1, z1), (x, y1, CROWN), (x, y0, CROWN)), ((x, y1, z1), (x, y0, z0), (IN, y0, z0), (IN, y1, z1))]
            for n, q in enumerate(f):
                A, B, C, D = (p.put(*v) for v in (q if side > 0 else q[::-1])); max(np.linalg.norm(A - D), np.linalg.norm(B - C), np.linalg.norm(A - B)) > .012 and p.room.face(A, B, C, D, 'stair', ((0, 0), (.1, 0), (.1, .1), (0, .1)), 10)
        d = e
    if T: face(T - .02, .22, 'cream', ((0, 0), ((b - a) / 3, 0), (0, .3)))
def track_wall(p, x, side, a, b, up, name, tab=None, post='cream', stripe=True, posts=1.5, braces=False, low=-1.15):
    """The far side of a track: tiles in steel frames, black above, and a red and white stripe along the bottom.  side is which way it is from the train."""
    along = lambda s, t: ((x, s), (x, t)) if side < 0 else ((x, t), (x, s)); top = min(3.05, up); wall(p, *along(a, b), top, name, low=0, den=26); wall(p, *along(a, b), 0, 'stair', low=low, den=12)
    if up > 3.06: wall(p, *along(a, b), up, 'iron', low=3.05, den=10)
    for i in range(round((b - a) / posts) + 1):
        d = a + i * (b - a) / round((b - a) / posts); w = x - side * .12; p.box(min(x, w), max(x, w), d - .07, d + .07, low, top, post, 1, 'h+h-' + ('x-' if side < 0 else 'x+'), 14)
        if braces: p.rod((x - side * .10, d, 2.32), (x - side * 1.15, d, up - .08), .065, 'iron', 5, 12)   # from the mosaic out to the beam over the track
    for z in (2.85, 2.95) if braces else (): p.tube((x - side * .18, a, z), 'd', .025, b - a, 'iron', 6, 10)   # conduit over the mosaic
    if tab is not None:
        for i in range(1, int((b - a) / BAY), 3): tablet(p, (x - side * .108, a + (i + .5) * BAY), (0, 1) if side < 0 else (0, -1), tab)
def island(p, wide, L, zone, floor='floor_tile', edge=.62):
    """The platform itself: floor and yellow edges."""
    X = wide / 2; plate(p, -X + edge, X - edge, 0, L, 0, floor); walk(p, -X, X, 0, L, zone)
    for a, b in cuts(0, L, 3.72):
        for x in (-X, X - edge): p.quad((x, a, .004), (edge, 0, 0), (0, b - a, 0), 'tactile', ((0, a / 1.24), (1, 0), (0, (b - a) / 1.24)))
def roof(p, wide, a, b, T, m='ceiling_flat', holes=(), lamps=(('edge', 3.9), ('middle', 2.4)), pipes=True, inset=1.07):
    """What is over a platform.  holes are where stairs go up through it."""
    X = wide / 2; plate(p, -X, X, a, b, T, m, True, holes, 34)
    for d in np.arange(a, b, 4.57):
        for o,deep,wide_ in ((0,.09,.46),(1.52,.05,.13),(3.05,.05,.13)):
            if d+o<b and not over(-X,X,d+o-wide_/2,d+o+wide_/2,holes): p.box(-X,X,d+o-wide_/2,d+o+wide_/2,T-deep,T,'cream',1.2,'h+x+x-',14)
    for s, t in cuts(a, b):
        d = (s + t) / 2
        for what, ln in lamps:
            if what == 'edge': [lamp(p, x, d + o, T - .22, T, ln=min(ln / 2, (t - s) / 2 - .3), holes=holes, parts=1) for x in (-X + .45, X - .45) for o in (-(t - s) / 4, (t - s) / 4)]
            else: full = 2 * X - 2.6; lamp(p, 0, d, T - .24, T, True, ln, holes, house=None if over(-full / 2, full / 2, d - .2, d + .2, holes) else full)
        if pipes:
            for x, r in ((-X + 1.42, .024), (-X + 1.49, .018), (X - 1.42, .024), (X - 1.50, .018), (X - 1.57, .022)): over(x - .1, x + .1, s, t, holes) or p.tube((x, s, T - .10 - r), 'd', r, t - s, 'cream', 6)

# ---- fare control
def gates(room, high, zones, middle, out, lanes, wide=.95):
    """A row of turnstiles with its middle here.  out points to the street, and whoever comes in from there has the reader of their lane on the right."""
    p = Place(room, *middle, high(*middle), math.atan2(-out[0], out[1])); half = lanes * wide / 2
    for i in range(lanes + 1):
        x = -half + i * wide; prop(p, 'turnstile' if i < lanes else 'turnstile_end', x, 0, zones[0], 180); [PLAN.block(z, p.area(x - .115, x + .115, -.75, .75), .07) for z in zones]
        if i < lanes: PLAN.spot(f'gate @ {out[0]:.3f} {out[1]:.3f}', zones[0], *p.put(x + wide / 2, 0)[:2])
    for a, b, v in ((0, half, 1), (-half, 0, -1)): [PLAN.lane(z, p.area(a, b, -1.6, 1.6), PLAN.side(p.spin((v, 0, 0)))) for z in zones]
def tall_gate(room, high, zones, at, out):
    p = Place(room, *at, high(*at), math.atan2(-out[0], out[1])); prop(p, 'high_turnstile', 0, 0, zones[0]); PLAN.spot(f'gate @ {out[0]:.3f} {out[1]:.3f}', zones[0], *p.put(0, 0)[:2])
    for a, b in ((-.66, -.36), (.36, .66)): [PLAN.block(z, p.area(a, b, -.7, .7), .05) for z in zones]
def tall_pair(room, high, zones, at, out):
    p=Place(room,*at,high(*at),math.atan2(-out[0],out[1])); prop(p,'high_turnstile_2',0,0,zones[0])
    for x in (-1.55,0): PLAN.spot(f'gate @ {out[0]:.3f} {out[1]:.3f}',zones[0],*p.put(x,0)[:2])
    for a,b in ((-2.32,-1.91),(-1.19,-.36),(.36,1.73)): [PLAN.block(z,p.area(a,b,-.7,.7),.05) for z in zones]
def fare_line(room, high, zones, line, banks, tall, street, fancy=False, pair=None):
    """Turnstiles, tall ones, and a black fence along the rest of a line, which can have corners in it.  street is the outline of the room on the street side."""
    for a, b in zip(line, line[1:]):
        q, ln = toward(BLANK, a, b); u = V(b[0] - a[0], b[1] - a[1]) / ln; n = V(u[1], -u[0]); m = (V(*a[:2]) + V(*b[:2])) / 2; n = n if inside(m + n * min(.4, ln / 4), street) else -n; taken = []; along = lambda p: float((V(*p[:2]) - V(*a)) @ u); off = lambda p: abs(float((V(*p[:2]) - V(*a)) @ n)); spot = lambda s: tuple(V(*a) + u * s)
        for g, h in banks:
            m = ((g[0] + h[0]) / 2, (g[1] + h[1]) / 2)
            if off(m) < 1.2 and 0 < along(m) < ln: lanes = max(1, round(abs(along(h) - along(g)) / .95)); half = lanes * .475; c = min(ln - half - .12, max(half + .12, along(m))); gates(room, high, zones, spot(c), n, lanes); taken.append((c - half - .12, c + half + .12))
        for t in tall:
            if off(t) < 1.2 and 0 < along(t) < ln: c = min(ln - .68, max(.68, along(t))); tall_gate(room, high, zones, spot(c), n); taken.append((c - .67, c + .67))
        if pair: c=pair; tall_pair(room,high,zones,spot(c),n); taken.append((c-2.32,c+1.73))
        s = 0.
        for g, h in [*sorted(taken), (ln, ln)]: (grille if fancy and g - s > .8 else bars)(room, spot(s), spot(max(s, g)), high, *(() if fancy and g - s > .8 else (zones,))); fancy and g - s > .8 and [PLAN.block(z, q.area(-.05, .05, s, g)) for z in zones]; s = max(s, h)

# ---- trains
class Rail:
    """The middle of a track every two metres, and where cars stand on it.  This is the game's Berth, sum for sum."""
    WHEELS = 5.5
    def __init__(self, pts, before): self.p, self.before = pts, before
    def way(self, i): a, b = self.p[max(0, i - 1)], self.p[min(len(self.p) - 1, i + 1)]; return math.atan2(a[0] - b[0], b[1] - a[1])
    def at(self, s): k = (s + self.before) / 2; i = int(min(max(k, 0), len(self.p) - 1.001)); return self.p[i] + (self.p[i + 1] - self.p[i]) * (k - i)
    def car(self, i, long, room=BLANK):
        """The back of a car, looking the way it points."""
        ln = long - BETWEEN; s = i * long + ln / 2; a, b = self.at(s - self.WHEELS), self.at(s + self.WHEELS); t = math.atan2(a[0] - b[0], b[1] - a[1]); tilt = (b[2] - a[2]) / (2 * self.WHEELS); m = (a + b) / 2; return Place(room, m[0] + math.sin(t) * ln / 2, m[1] - math.cos(t) * ln / 2, m[2] - tilt * ln / 2, t, tilt)
def train(p, name, edge, side, L, kind, drives, zone, stop, services, count, shared=False, off=0.):
    """Cars beside the edge of a platform, which is on that side of them.  They point uptown, and the middle of the train is at the middle of the
    platform.  Two kinds of train that take turns on one track each get a sheet of their own."""
    long, half, doors, _ = CARS[kind]; PLAN.zone(zone, None if shared else PLAN.sheet[stop[1]]); x = edge - side * (half + GAP + off); pts = np.array([p.put(x, d) for d in np.arange(-70, L + 70, .25)]); far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts[:, :2], axis=0).T))]); even = np.arange(0, far[-1], 2.)
    r = Rail(np.stack([np.interp(even, far, pts[:, i]) for i in range(3)], 1), 0.); r.before = float(np.interp(L / 2, np.arange(-70, L + 70, .25), far)) - (count * long - BETWEEN) / 2; PLAN.spot(f'train {name} {side} {count} {drives} {zone} {stop[0]} {kind}', zone, 0, 0); PLAN.paths.append((name, zone, r.before, r.p))
    for s in services: PLAN.spot(f'service {name} ' + ' '.join(map(str, s)), zone, 0, 0)
    aisle = half - (.55 if kind != 'r68' else .85); edges = [.45, *(v for c in doors for v in (c - .95, c + .95)), long - BETWEEN - .45]
    for i in range(count):
        q = r.car(i, long); by = lambda k: p.back(*q.put(side * (half + GAP + off + .7), k)[:2]); fits = [k for k in doors if .9 < by(k)[1] < L - .9 and abs(by(k)[0]) < abs(edge)]
        if not fits: continue
        for a, b in zip(edges[::2], edges[1::2]): PLAN.floor(zone, q.area(-aisle, aisle, a, b), q.level); PLAN.spot(f'seat {name} @', zone, *q.put(0, (a + b) / 2)[:2])
        for k in doors: PLAN.floor(zone, q.area(-half + .1, half - .1, k - 1., k + 1.), q.level)
        for k in fits:
            strip = lambda a, b, w: q.area(*sorted((side * (half + a), side * (half + b))), k - w, k + w); gap = GAP + off; sill = strip(-.15, gap + (0 if shared else .40), .6)
            PLAN.floor(zone, sill, q.level); PLAN.mark('sill', zone, sill, name); PLAN.spot(f'door {name} @', zone, *q.put(side * (half + .05), k)[:2])
            if shared: PLAN.floor(zone, strip(gap, gap + 1, .6), p.level); PLAN.hop(zone, stop[1], strip(gap, gap + 1, .6)); PLAN.twin(zone, stop[1], strip(gap - 2.2, gap + 1, 1.2)); PLAN.floor(stop[1], strip(gap - .5, gap + .05, .55), p.level); PLAN.mark('onto', stop[1], strip(gap - .5, gap + .05, .55), ('to', zone), name)
    if shared: PLAN.mark('beside', stop[1], p.area(*sorted((edge, edge + side * 1.6)), 0, L), name)
    return r
def lit_train(cars, r, kind, count):
    """A stand-in, so the platforms are lit the way they are with a train in."""
    long, half, _, _ = CARS[kind]; ln = long - BETWEEN
    for i in range(count):
        q = r.car(i, long, cars)
        for s in (-1, 1): q.quad((s * half, 0 if s > 0 else ln, 0), (0, ln * s, 0), (0, 0, 2.55), 'train', ((0, 1), (1, 0), (0, -1)), 20)
        q.quad((-half, 0, 2.6), (2 * half, 0, 0), (0, ln, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); q.quad((-half, ln, 2.3), (2 * half, 0, 0), (0, -ln, 0), 'steel', ((0, 0), (1, 0), (0, 6)), 8); q.quad((-half, 0, 0), (2 * half, 0, 0), (0, ln, 0), 'dark', ((0, 0), (1, 0), (0, 6)), 8)
        for o in (-.6, .6): q.quad((o - .1, ln - .4, 2.28), (.2, 0, 0), (0, .8 - ln, 0), 'lamp', ((0, 0), (1, 0), (0, 1)), 8)

# ---- pipes and wires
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

# ---- so that signs can be read
class Sight:
    """What can be seen from where, in the station as it stands so far.  Signs get hung where the most of them can be read."""
    def __init__(self, rooms):
        from mathutils import Vector; from mathutils.bvhtree import BVHTree
        up = [(id(r), a, b) for r, a, b, _, spare, held in HANGING if spare > .06 or held]; skip = {(i, k) for i, a, b in up for k in range(a, b)}; pts, faces = [], []   # lamps that can go up out of the way do not count
        for r in rooms:
            for k, (P, U, W, m, *_) in enumerate(r.q):
                if (id(r), k) in skip: continue
                n = len(pts); pts += [P, P + U, P + W] if m.endswith('*') else [P, P + U, P + U + W, P + W]; faces.append(tuple(range(n, len(pts))))
        self.V = Vector; self.T = BVHTree.FromPolygons([tuple(p) for p in pts], faces); self.boards = []
    def hit(self, a, b):
        """Is anything between a and b?  Sheets are only solid from the front."""
        a, b = self.V(a), self.V(b); way = (b - a).normalized(); left = (b - a).length - .004
        for _ in range(9):
            q, n, _, far = self.T.ray_cast(a, way, left)
            if q is None: break
            if n.dot(way) < 0: return True
            a = q + way * .003; left -= far + .003
            if left <= 0: break
        return False
    def past(self, a, b):
        for c, u, n, w, z0, z1 in self.boards:   # the signs that hang already
            p, q = float((a - c) @ n), float((b - c) @ n)
            if p * q >= 0 or abs(p) > 12: continue
            m = a + (b - a) * (p / (p - q))
            if abs(float((m - c) @ u)) < w and z0 < m[2] < z1: return True
        return False
    def floor(self, x, d, z):
        q = self.T.ray_cast(self.V((x, d, z)), self.V((0, 0, -1)), 4.6)[0]; return None if q is None else q.z
    def read(self, c, u, n, w, enough=0.):
        """How much of a sign people in front of it can read.  c is its middle, u runs along it, n is the way it looks."""
        seen = total = 0
        for back in (2.6, 4.4, 7.4):
            for side in (-.8, 0, .8):
                e = c + n * back + u * side; z = self.floor(e[0], e[1], c[2] - .45)
                if z is None or not .8 < c[2] - z < 4.2: continue
                e = V(e[0], e[1], z + 1.62)
                for s in (-.42, 0, .42):
                    for t in (-.13, .13): a = c + u * (w * s) + V(0, 0, t) + n * .02; total += 1; seen += not (self.hit(e, a) or self.past(e, a))
        return seen / total if total >= 12 else None
    def fits(self, c, u, w):
        a, b = c - u * (w / 2 + .07), c + u * (w / 2 + .07); return not any(self.hit(p + V(0, 0, z), q + V(0, 0, z)) for z in (-.21, -.07, .07, .21) for p, q in ((a, b), (b, a))) and not any(abs(float((c - o) @ n)) < .5 and abs(float((c - o) @ u_)) < (w / 2 + w_) and abs(float(u @ u_)) > .7 or np.linalg.norm(c - o) < .5 for o, u_, n, w_, _, _ in self.boards)
def clear_view(far=8.):
    """Lamps go up against the ceiling where they would be in front of a sign."""
    lifted = 0; boxes = []
    for r, a, b, c, spare, _ in HANGING: pts = np.array([v for q in r[a:b] for v in (q[0], q[0] + q[1], q[0] + q[2], q[0] + q[1] + q[2])]); boxes.append((pts.min(0), pts.max(0)))
    for n, (r, a, b, c, spare, _) in enumerate(HANGING):
        lo, hi = boxes[n]; m = (lo + hi) / 2; half = float(np.hypot(*(hi - lo)[:2])) / 2
        for room, at_, along, face, w, z0, z1, zone in READABLE:
            if spare <= .01 or room.q is not r and getattr(room, 'room', room).q is not r: continue
            e = m - at_; u, v = float(e[:2] @ along[:2]) / float(np.hypot(*along[:2])), float(e[:2] @ face[:2]) / float(np.hypot(*face[:2]))
            if abs(v) > far or abs(u) > w + half + .3 or lo[2] > z1 + .02 or hi[2] < z0: continue
            for q in r[a:b]: q[0][2] += spare
            for q in r[b:c]: q[0][2] += spare; q[2][2] = max(.002, q[2][2] - spare)
            lifted += 1; break
    print('lamps lifted out of the way of signs:', lifted, 'of', len(HANGING), flush=True)
def step_aside(free, bay=1.524, near=2.4):
    """Lamps that pipes keep down move over to between the next two beams instead."""
    moved = stuck = 0; unit = lambda v: V(v[0], v[1], 0) / np.hypot(v[0], v[1])
    boards = [(getattr(room, 'room', room).q if not hasattr(room, 'q') else room.q, V(*at_), unit(along), unit(face), w, z1) for room, at_, along, face, w, _, z1, _ in READABLE]
    for r, a, b, c, _, held in HANGING:
        if not held: continue
        pts = np.array([v for q in r[a:b] for v in (q[0], q[0] + q[1], q[0] + q[2], q[0] + q[1] + q[2])]); lo, hi = pts.min(0), pts.max(0); m = (lo + hi) / 2; half = float(np.hypot(*(hi - lo)[:2])) / 2
        mine = [t for t in boards if t[0] is r and np.hypot(*(t[1] - m)[:2]) < 9 and lo[2] < t[5] + .05]
        hides = lambda at_: next((t for t in mine if abs((at_ - t[1]) @ t[3]) < near and abs((at_ - t[1]) @ t[2]) < t[4] + half), None); first = hides(m)
        if first is None: continue
        long = pts[np.argmax(((pts - m) ** 2)[:, :2].sum(1))] - m
        by = next((k * bay * first[3] for k in (1, -1, 2, -2) if hides(m + k * bay * first[3]) is None and all(free(*(m + long * e + k * bay * first[3])[:2]) for e in (-1, -.5, 0, .5, 1))), None)
        if by is None: stuck += 1; continue
        for q in r[a:c]: q[0][:2] += by[:2]
        moved += 1
    print('lamps moved over from in front of signs:', moved, 'and still there:', stuck, flush=True)

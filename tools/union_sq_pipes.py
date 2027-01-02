# What hangs from the ceilings: beams, pipes, trays, cables and boxes.  union_sq.py runs this once the lamps are up.
# What goes where comes from the walk-through videos.  A drop is how far under the ceiling something is.
import random
DICE = random.Random(14); THIN = []   # and pieces of wall with pipes up them

# ---- parts
def bent(P, bend):
    """The same line with its corners rounded off."""
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = a - b, c - b; k, l = np.linalg.norm(u), np.linalg.norm(v)
        if min(k, l) < 1e-6: continue
        u, v = u / k, v / l; t = min(bend, k * .49, l * .49)
        out += [b] if u @ v < -.995 else [b + u * t * (1 - q) ** 2 + v * t * q ** 2 for q in (0, .25, .5, .75, 1)]
    return out + [P[-1]]
def pipe(room, P, r, m=None, sides=6, bend=.16, den=8):
    """A pipe through these points, without the side nobody can see.  Most of them got painted along with the ceiling."""
    P = bent([V(*p) for p in P], bend); m = m or 'pipe_paint'
    for a, b in zip(P, P[1:]):
        w = b - a; ln = np.linalg.norm(w)
        if ln < .004: continue
        flat = abs(w[2]) < .7 * ln; e = np.cross(w, V(0, 0, 1) if flat else V(1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(w / ln, e)
        for i in range(sides):
            g, h = ((e * math.cos(t) + f * math.sin(t)) * r for t in (2 * math.pi * k / sides for k in (i, i + 1)))
            if not flat or (g + h)[2] < r: room.quad(a + g, h - g, w, m, ((i / sides, 0), (1 / sides, 0), (0, ln / .6)), den)
def bar(room, a, b, wide, tall, m, den=14, ends=True):
    """A square rail between two points, which are the middle of its underside."""
    a, b = V(*a), V(*b); w = b - a; ln = np.linalg.norm(w); n = V(-w[1], w[0], 0) / np.hypot(w[0], w[1]) * wide / 2; up = V(0, 0, tall)
    for P, U, W, u, v in ((a - n, 2 * n, w, wide, ln), (b + n, -w, up, ln, tall), (a - n, w, up, ln, tall), *(((a + n, -2 * n, up, wide, tall), (b - n, 2 * n, up, wide, tall)) if ends else ())):
        o = (P[0] * .37 + P[1] * .23) % 1; room.quad(P, U, W, m, ((o, v), (u, 0), (0, -v)), den)
def hang(top, p, drop): return V(p[0], p[1], top(p[0], p[1]) - drop)
def crate(room, top, p, way, long, wide, tall, m, drop=0.):
    """A box under the ceiling, on rods if it does not touch it."""
    w = V(way[0], way[1], 0) * long / 2; z = top(p[0], p[1]) - drop - tall; c = V(p[0], p[1], z); bar(room, c - w, c + w, wide, tall, m, 16); long > .4 and claim(room, [c + w * k for k in (-1, -.5, 0, .5, 1)], BOXES)
    if drop > .03: [room.rod(c + w * s + V(0, 0, tall), c + w * s + V(0, 0, tall + drop), .006, 'steel', 4, 8) for s in (-.8, .8)]
class Line:
    """A line over the floor for things to follow: so many metres along it, and so many to its right."""
    def __init__(self, P): self.P = [V(p[0], p[1], 0) for p in P]; self.long = [0.]; [self.long.append(self.long[-1] + np.linalg.norm(b - a)) for a, b in zip(self.P, self.P[1:])]; self.ln = self.long[-1]
    def on(self, s): j = max(0, min(len(self.P) - 2, sum(v <= s for v in self.long) - 1)); return self.P[j] + (self.P[j + 1] - self.P[j]) * (s - self.long[j]) / (self.long[j + 1] - self.long[j])
    def way(self, s): w = self.on(min(self.ln, s + .5)) - self.on(max(0, s - .5)); return w / np.linalg.norm(w)
    def at(self, s, o=0.): w = self.way(s); return self.on(s) + V(w[1], -w[0], 0) * o
def stretches(line, ok, least=2., step=.3):
    """The parts of a line where there is room."""
    out, first, last = [], None, None
    for s in np.arange(0, line.ln + .01, step):
        if ok(s): first, last = s if first is None else first, s
        elif first is not None: out.append((first, last)); first = None
    return [(a, b) for a, b in out + ([(first, last)] if first is not None else []) if b - a > least]
def beside(o, sizes, gap=.024, way=1):
    """The middle of each of these pipes, laid next to each other from o on."""
    out = []
    for r in sizes: o += r * way; out.append((o, r)); o += (r + gap) * way
    return out
def follow(room, line, top, s0, s1, o, drop, r, m=None, jogs=(), step=6., **how):
    """A pipe along a line.  Every jog is where it steps over, and how far."""
    P = [(s, o + sum(by * min(1, max(0, (s - t) / .3)) for t, by in jogs)) for s in sorted({s0, s1, *np.arange(s0 + step, s1 - .5, step), *(v for t, _ in jogs for v in (t, t + .3) if s0 < v < s1)})]
    pipe(room, [hang(top, line.at(s, k), drop + r) for s, k in P], r, m, **how)
def cable(room, line, top, s0, s1, o, drop, r=.011):
    """Black, never quite straight, and here and there with a yellow sleeve on it."""
    P = [hang(top, line.at(s, o + DICE.uniform(-.05, .05)), drop + DICE.uniform(0, .05)) for s in (*np.arange(s0, s1 - .4, 1.15), s1)]; pipe(room, P, r, 'dark', 4, .3, 6)
    for a, b in zip(P[3::7], P[4::7]): w = (b - a) / np.linalg.norm(b - a); pipe(room, [a + w * .3, a + w * .54], r + .009, 'ochre', 6)

# ---- the pipes that follow a row of columns
UNDER = .168   # just clear of the beams
def spine(line, top, ok, heavy=True, side=1, room=mezz, girder=.30, under=UNDER, step=6., reach=5.2, rail='steel', branches=True):
    """Conduits on both sides of a girder, and if it is a heavy one a wide tray with ribs, a fat pipe and some black cable.  side is where the tray goes."""
    a_, b_ = (-.92, 1.24) if heavy else (-.62, .5)
    for s0, s1 in stretches(line, lambda s: all(ok(line.at(s, o * side)) for o in (a_, 0, b_))):
        P = lambda s, o, drop=0.: hang(top, line.at(s, o * side), drop); mine = lambda s, o, d, r, m=None, **k: follow(room, line, top, s0, s1, o * side, d, r, m, step=step, **k)
        if girder: [bar(room, P(a, 0, girder), P(b, 0, girder), .34, girder, 'ceiling_mezz', 18) for a, b in cuts(s0, s1, min(4.5, step))]
        claim(room, [line.at(s, o * side) for s in np.arange(s0, s1, .4) for o in np.arange(a_, b_ + .01, .3)])
        for a, b in cuts(s0, s1, min(4.5, step)):   # not much light gets up behind them
            u_, v_ = sorted((a_ * side, b_ * side)); q = [hang(top, line.at(s, o), under - .045) for s, o in ((a, v_), (a, u_), (b, u_), (b, v_))]; SHADE.append((room, len(room.q))); room.face(*q, 'ceiling_mezz', ((0, 0), (.6, 0), (.6, 1.5), (0, 1.5)), 14); SHADE[-1] = (*SHADE[-1], len(room.q))
        left, right = beside(-.24, (.024, .018, .030, .018, .024, .034) if heavy else (.022, .018, .028, .018), way=-1), beside(.24, (.024, .024, .034) if heavy else (.024, .018)); jogs, s = [], s0 + DICE.uniform(3, 6)
        while s < s1 - 6: out = DICE.uniform(4, 8); jogs += [(s, -.20 * side), (s + out, .20 * side)]; s += out + DICE.uniform(4, 9)
        for o, r in left: mine(None, o, under, r, jogs=jogs if heavy else ())
        for o, r in right: mine(None, o, under, r)
        for v in np.arange(s0 + .7, s1 - .2, 2.1): bar(room, P(v, a_ + .02, under), P(v, b_ - .02, under), .041, .036, rail)
        for k, (o, r) in enumerate((*left, *right)):   # where one length is joined to the next
            for v in np.arange(s0 + 1.1 + .37 * k, s1 - .3, 3.05):
                shift = sum(by * side for t, by in jogs if v > t + .15) if o < 0 and heavy else 0.; any(abs(v - t - .15) < .35 for t, _ in jogs) or pipe(room, [P(v - .035, o + shift, under + r), P(v + .035, o + shift, under + r)], r + .007)
        if heavy:
            for a, b in cuts(s0, s1, min(4.5, step)):
                bar(room, P(a, .84, under + .107), P(b, .84, under + .107), .44, .10, 'cream', 14); [bar(room, P(a, .84 + k * .083, under + .111), P(b, .84 + k * .083, under + .111), .009, .003, 'dark', 6, False) for k in (-2, -1, 0, 1, 2)]
            for v in np.arange(s0 + 1.3, s1 - .3, 3.05): bar(room, P(v - .08, .84, under + .12), P(v + .08, .84, under + .12), .49, .12, 'housing')
            mine(None, 1.13, under, .05, sides=8); [pipe(room, [P(v - .05, 1.13, under + .05), P(v + .05, 1.13, under + .05)], .063, sides=8) for v in np.arange(s0 + 2, s1 - .4, 2.6)]
            for o in (-.40, -.66, .43): cable(room, line, top, s0 + .2, s1 - .2, o * side, under + .067)
        if not branches: continue
        for i, v in enumerate(np.arange(s0 + 2.4, s1 - .8, 4.6 if heavy else 6.1)):   # and some leave the others, and go off across the ceiling
            w = 1 if i % 2 else -1; o = (b_ + .10 if w > 0 else a_ - .06); far = next((k for k in np.arange(abs(o) + .3, reach, .15) if not ok(line.at(v, w * side * k))), reach) - .12; sizes = ((.022, .022), (.018, .024, .018), (.030,), (.024, .018), (.018, .018, .024, .018))[i % 5]
            if far < abs(o) + 1.2: continue
            crate(room, top, P(v - 1.5, o + w * .08), line.way(v), .26, .2, .1, 'housing', .09)
            claim(room, [P(v - .05, k) for k in np.arange(o, w * far, w * .35)])
            for k, r in beside(0, sizes, .03): pipe(room, [P(v - 1.42, o + w * k, under + r), P(v - k, o + w * k, under + r), P(v - k, w * far, under + r)], r, bend=.26)

# ---- along the walls
def by_the_walls(n, sizes, drop=UNDER, off=.05, least=2.4, facing=lambda w: True, tray=0.):
    """Pipes along the top of every long wall of a room.  A wall has the room on its right."""
    room, top = PIECE[n], LID[n]
    for a, b, f0, f1, tall in list(FLAT_WALLS):
        ln = math.dist(a, b); w = ((b[0] - a[0]) / max(ln, 1e-6), (b[1] - a[1]) / max(ln, 1e-6)); m = mid(a, b); q = (m[0] + w[1] * .3, m[1] - w[0] * .3)
        if ln < least or not inside(q, RING[n]) or abs(f0 - HIGH[n](*a)) > .5 or abs(f0 + tall - top(*a)) > .3 or not facing((w[1], -w[0])): continue
        line = Line([a, b]); w_ = off + sum(2 * r + .024 for r in sizes)
        for o, r in beside(off, sizes):
            for s_, t_ in stretches(line, lambda v, o=o: not in_shaft(*line.at(v, o)[:2]), least=.4): follow(room, line, top, max(.03, s_), min(ln - .03, t_), o, drop, r)
        for v in np.arange(.8, ln - .3, 2.3): bar(room, hang(top, line.at(v, .02), drop), hang(top, line.at(v, w_), drop), .041, .03, 'steel')
        if tray:
            for s, t in cuts(.03, ln - .03, 4.5): bar(room, hang(top, line.at(s, w_ + .05 + tray / 2), drop + .10), hang(top, line.at(t, w_ + .05 + tray / 2), drop + .10), tray, .09, 'cream', 14); [bar(room, hang(top, line.at(s, w_ + .05 + tray * k / 5), drop + .104), hang(top, line.at(t, w_ + .05 + tray * k / 5), drop + .104), .008, .003, 'dark', 6, False) for k in range(1, 5)]

# ---- beams, one every five feet, all painted over with the ceiling
BEAMED = {}
for n, deep, wide in (('north', .35, .24), ('strip', .35, .24), ('head', .35, .24), ('ramp', .35, .24), ('hall', .35, .24), ('link', .35, .24), ('link_e', .35, .24), ('west', .35, .28), ('out_lw', .12, .24), ('north_out', .07, .22), ('out_pw', .07, .2), ('out_pk', .07, .2), ('west_n', .07, .3), ('main', .32, .2), ('cut', .32, .2), ('out_se', .09, .2), ('out_15', .09, .2), ('out_sw', .09, .2)):
    lo, hi = spread(n, False); BEAMED[n] = 1.524 if n != 'west_n' else 3.048; beams(n, np.arange(lo + .8, hi - .3, BEAMED[n]), deep, wide)

# ---- the Broadway side.  Its rows of columns run on from one room into the next
GRID_ = TILES['hall']; turn_ = lambda x, y: (x * math.cos(GRID_) - y * math.sin(GRID_), x * math.sin(GRID_) + y * math.cos(GRID_)); roomy_ = lambda *names: (lambda p: any(inside((p[0], p[1]), RING[n]) for n in names) and not in_shaft(p[0], p[1]) and not any(inside((p[0], p[1]), r) for r in WALLED))
wide_open = roomy_('north', 'strip', 'head', 'ramp', 'hall'); high_ = lambda x, d: over_bway(*uv(x, d))
for x, y0, y1, heavy, side in ((-1.91, 31.5, 173.2, True, 1), (2.71, 31.5, 66., True, -1), (2.71, 130.4, 173.2, True, 1), (7.33, 31.5, 71., False, 1), (7.33, 130.4, 173.2, False, -1), (-6.6, 31.5, 62., True, 1)): spine(Line([turn_(x, y0), turn_(x, y1)]), high_, wide_open, heavy, side, girder=None if x < -5 else .30)
for x in (-1.91, 7.33): spine(Line([turn_(x, 174.), turn_(x, 192.)]), LID['north_out'], roomy_('north_out'), x < 0, under=.075, girder=.16)
for n in ('north', 'strip', 'head', 'ramp', 'hall'): by_the_walls(n, (.020, .026, .018))
by_the_walls('north_out', (.020, .026), .08); by_the_walls('out_pw', (.020, .026), .08)

for n in ('s3', 's4'):   # beside the doorways in the south wall pipes come up from the floor: five fat ones, which cross the hall to a big box, and four thin ones
    for a, b in pairs(RING['hall']):
        s = on_line(a, b, *STAIR[n].mouth(True), .7)
        if not s: continue
        q, ln = toward(mezz, a, b, HIGH['hall']); top_ = lambda x, v: LID['hall'](*q.put(x, v)[:2]) - q.put(x, v)[2]; k = s[1] + .42 if ln - s[1] > 1.8 else s[0] - 1.42
        if STAIR[n].lower == 'bway_up':
            for i in range(5): v = k + .18 + i * .16; h = top_(.2, v) - .24; pipe(mezz, [q.put(.13, v, 0), q.put(.13, v, h), q.put(4.4, v, h)], .055, sides=10, bend=.42, den=14); [pipe(mezz, [q.put(.13, v, z), q.put(.13, v, z + .09)], .066, sides=10) for z in (.02, .72, 1.85)]
            for x in (.9, 2.3, 3.7): bar(mezz, q.put(x, k + .06, top_(x, k) - .175), q.put(x, k + .96, top_(x, k) - .175), .041, .03, 'steel')
            crate(mezz, LID['hall'], q.put(4.95, k + .5)[:2], q.spin((1, 0, 0)), 1.2, 1.3, .36, 'ceiling_mezz'); claim(mezz, [q.put(x, k + v) for x in np.arange(.2, 5.7, .4) for v in (0, .4, .8, 1.1)])
        v0 = (s[0] - .30 if k > s[1] else s[1] + .30); way = -1 if k > s[1] else 1
        for i in range(4): v = v0 + way * i * .075; pipe(mezz, [q.put(.06, v, 0), q.put(.06, v, top_(.06, v))], .024, den=14); [pipe(mezz, [q.put(.06, v, z), q.put(.06, v, z + .06)], .032) for z in (.7, 1.9)]
        THIN.append((tuple(q.put(0, v0 - way * .1)[:2]), tuple(q.put(0, v0 + way * .33)[:2])))

# ---- the corridor
over_link = lambda x, d: next((LID[n](x, d) for n in ('link', 'link_e') if inside((x, d), RING[n])), LID['link'](x, d))
spine(Line([at(p) for p in S.CORRIDOR]), over_link, roomy_('link', 'link_e'), True, 1, step=1.6)
for n in ('link', 'link_e'): by_the_walls(n, (.026, .022))
def main_pipe(P, top, r=.08, drop=UNDER, m='red_steel'):
    """The big dark red one, with a collar at every joint."""
    P = [hang(top, at(p), drop + r) for p in P]; pipe(mezz, P, r, m, 10, .3, 12)
    for a, b in zip(P, P[1:]): w = (b - a) / np.linalg.norm(b - a); [pipe(mezz, [a + w * (s - .05), a + w * (s + .05)], r + .018, m, 10) for s in np.arange(.8, np.linalg.norm(b - a) - .3, 2.7)]
main_pipe([(379.5, 676.5), (383.2, 684.4), (347.3, 693.5), (306., 704.6)], lambda x, d: min(high_(x, d), over_link(x, d)) if inside((x, d), RING['link']) else high_(x, d))

# ---- the passage to the L
by_the_walls('west_n', (.024, .03, .02, .024), .08, tray=.26); fares = lambda k: Line([at(p) for p in S.FARE[k]['line']])
spine(Line([at((226, 859)), at((283, 859))]), LID['west'], roomy_('west'), True, 1); by_the_walls('west', (.024, .02, .03)); by_the_walls('out_lw', (.024, .02))
for k, n, near in (('lw', 'west', -1), ('se', 'out_se', 1), ('pw', 'hall', -1), ('sw', 'main', 1), ('pk', 'link', 1), ('15', 'bridge_n', 1)):   # over every line of turnstiles, where the wires come down to them
    line = fares(k); top = lambda x, d, n=n: next((LID[r](x, d) for r in S.FARE[k]['rooms'] if inside((x, d), RING[r])), LID[n](x, d)); drop = .17
    for o, r in beside(.12, (.024, .018, .03, .018)): follow(mezz, line, top, .15, line.ln - .15, o * near, drop, r, step=1.2)
    for o in (.14, .24, .34, -.02): cable(mezz, line, top, .3, line.ln - .3, o * near, drop + .06)

# ---- the 4 5 6 side
s0_, s1_ = S.ENDS['lex_down']; far_down = lambda s: E['lex_down'][0](s) + 1.07
for k in range(1, 6): spine(Line([SX.put(s, far_down(s) - k * 5.1)[:2] for s in np.arange(s0_ - 6, s0_ + 62, 2.)]), LID['main'], roomy_('main'), k in (1, 3), 1 if k % 2 else -1, step=2., girder=.28)
by_the_walls('main', (.024, .03, .018)); by_the_walls('out_se', (.024, .03, .02, .018)); by_the_walls('out_sw', (.024, .02)); by_the_walls('out_15', (.024, .02)); by_the_walls('out_pk', (.024, .02), .08)
by_the_walls('cut', (.03, .024, .036, .024, .03)); q, ln = toward(mezz, at(S.PIERS[0][0]), at(S.PIERS[-1][0]))
for x in (-.36, -.30, .26, .33, .41): follow(mezz, Line([q.put(x, 0)[:2], q.put(x, ln)[:2]]), LID['cut'], .1, ln - .1, 0, .15, .024)   # on top of the red beam
by_the_walls('bridge_n', (.03, .024, .045, .03, .024, .036), .05, facing=lambda w: w[1] < 0, tray=.34)
LB = Line([at((519, 686)), at((608, 640))])
for v, o in ((6., 1.), (19., 1.2)): pipe(mezz, [hang(LID['bridge_n'], LB.at(v, k), d) for k, d in ((-2.2, .12), (o, .12), (o + .5, .12), (o + .5, .5))], .024)
galley = lambda s, o: SX.put(s, E['lex_up'][0](s) + o)[:2]; up_u = lambda x, d: LID['gallery_u'](x, d) + .30
for s in np.arange(CUT_S + 2, S.ENDS['lex_up'][1] - 2, 1.9):
    a, b = galley(s, 2.96), galley(s, 3.58); inside(a, RING['gallery_u']) and inside(b, RING['gallery_u']) and bar(mezz, hang(up_u, a, .0), hang(up_u, b, .0), .041, .03, 'steel')
for s in np.arange(CUT_S + 5, S.ENDS['lex_up'][1] - 3, 9.):   # the big white one crosses under the others, and turns down beside the girder
    P_ = [galley(s, o) for o in (3.9, 2.78)]
    if all(inside(p, RING['gallery_u']) for p in P_): z = up_u(*P_[0]) - .15; pipe(mezz, [(*P_[0], z), (*P_[1], z), (*P_[1], z - .55)], .055, 'housing', 8); [pipe(mezz, [np.array((*galley(s, o - .06), z)), np.array((*galley(s, o + .06), z))], .07, 'housing', 8) for o in (3.0, 3.5)]
L_ = Line([at(p) for p in ((514, 541), (515.6, 553), (519.4, 566), (526, 590), (532, 613), (541, 656))])
for o, r in beside(.85, (.018, .024, .016)): follow(mezz, L_, LID['gallery_d'], 1., L_.ln - 1, o, .03, r, step=1.5)
cable(mezz, L_, LID['gallery_d'], 1., L_.ln - 1, .78, .06)

# ---- what is bolted to them
def discs(n, u, v, way, room=None, top=None):
    """Three white discs under a white plate."""
    room, top, p = room or PIECE[n], top or LID[n], at((u, v)); w = V(math.sin(math.radians(way)), math.cos(math.radians(way)), 0); crate(room, top, p, w, .92, .30, .07, 'white_paint', .07); z = top(*p) - .14
    for k in (-.31, 0, .31): c = V(*p, z) + w * k; room.tube(c - V(0, 0, .09), 'h', .02, .09, 'white_paint', 6, 10); room.tube(c - V(0, 0, .125), 'h', .10, .035, 'white_paint', 12, 14); disc(room, c[0], c[1], c[2] - .125, .10, 'white_paint', 12)
B_ = 90 - math.degrees(UPTOWN)   # straight across Broadway, as a compass has it
for n, u, v, way in (('north', 178.7, 267.5, B_), ('strip', 219.9, 411.2, B_), ('strip', 257.5, 541., B_), ('link', 424.5, 671.6, 60.), ('west', 263.7, 855.6, 90.)): discs(n, u, v, way)
O_ = Place(mezz, 0, 0, 0, GRID_); c_ = O_.back(*at((315.4, 667.4))); c_ = (c_[0] - 1.0, c_[1]); print('the boxes in the hall stand at', c_); east = O_.spin((1, 0, 0)); spot_ = lambda dx, dy=0.: O_.put(c_[0] + dx, c_[1] + dy); claim(mezz, [spot_(k * .3, e) for k in range(-5, 9) for e in (-.2, .2)], BOXES)
crate(mezz, high_, spot_(-.75), east, 1.2, .46, .34, 'white_paint', .12); crate(mezz, high_, spot_(.42), east, .50, .40, .16, 'dark', .20); crate(mezz, high_, spot_(1.75), east, 1.45, .52, .36, 'housing', .08)
for s in (-1, 1):   # the slots along the top of the first one, and the wires between them
    for k in range(17): p = spot_(-1.28 + k * .066, s * .232); bar(mezz, hang(high_, p, .23) - east * .012, hang(high_, p, .23) + east * .012, .004, .07, 'dark', 6)
    pipe(mezz, [hang(high_, spot_(x, s * .09), d) for x, d in ((-.15, .30), (.17, .28))], .016, 'ochre'); pipe(mezz, [hang(high_, spot_(x, s * .09), d) for x, d in ((.67, .28), (1.02, .30))], .014, 'dark', 5)
crate(mezz, LID['west'], at((268.7, 855.4)), (1, 0, 0), .86, .56, .17, 'white_paint', .05); crate(mezz, LID['west'], at((262., 853.2)), (1, 0, 0), .5, .36, .15, 'white_paint', .05)

# ---- over the platforms
under_l = lambda x, d: TL; clear_l = lambda p: (lambda q: abs(q[0]) < XL and .3 < q[1] < LEN - .3 and shut(q[0] - .12, q[0] + .12, q[1] - .12, q[1] + .12))(P.back(p[0], p[1]))
for sgn in (-1, 1): spine(Line([P.put(sgn * (XL - .95), .3)[:2], P.put(sgn * (XL - .95), LEN - .3)[:2]]), under_l, clear_l, sgn < 0, 1 if sgn < 0 else -1, low, None, .145, reach=4.2)
line = Line([P.put(.62, .3)[:2], P.put(.62, LEN - .3)[:2]])
for s, t in stretches(line, lambda s: clear_l(line.at(s, .3)) and clear_l(line.at(s, -.1))):
    for o, r in beside(0, (.022, .03, .018, .026)): follow(low, line, under_l, s, t, o, .135, r)
    cable(low, line, under_l, s, t, -.1, .19)
discs('l', 441., 852.6, 0., low, under_l); discs('l', 571., 852.6, 0., low, under_l)

in_a_stair = lambda p, m=.25: any(st.x0 - m < q[0] < st.x1 + m and -.3 < q[1] < st.ln + .4 for st in STAIR.values() if st.name[0] in 'xyz' for q in [st.p.back(p[0], p[1])])
for n, off in (('lex_up', -.35), ('lex_down', .55)):
    line = Line([SX.put(s, (E[n][0](s) + E[n][1](s)) / 2 + off)[:2] for s in np.arange(S.ENDS[n][0] + 1, S.ENDS[n][1] - 1, 2.)]); edge = 1 if E[n][1](line.ln / 2) > E[n][0](line.ln / 2) else -1
    free = lambda p: over(*p[:2]) - lexh(*p[:2]) > 2.6 and not in_a_stair(p)
    for s, t in stretches(line, lambda s: free(line.at(s, .4)) and free(line.at(s, -.1))):
        for o, r in beside(0, (.020, .024, .018, .024, .020), .034): follow(lex, line, over, s, t, o, .004, r, step=2.)
        for v in np.arange(s + .5, t, 2.2): bar(lex, hang(over, line.at(v, -.02), .054), hang(over, line.at(v, .40), .054), .024, .006, 'steel')
        for i, v in enumerate(np.arange(s + 3, t - 1, 6.4)):   # gray boxes, and the wires that loop over to them from the lamps
            w = 1 if i % 2 else -1; o = w * DICE.uniform(.8, 1.15) + .2
            if not all(free(line.at(v, k)) for k in (o, o + w * .4)): continue
            crate(lex, over, line.at(v, o), line.way(v), .36, .26, .11, 'housing', .012); P_ = [line.at(v + a, b) for a, b in ((-.35, -w * 1.3), (-.2, -w * .7), (.05, -w * .1), (-.05, o - w * .3), (0, o))]
            if all(free(p) for p in P_): pipe(lex, [hang(over, p, .068) for p in P_], .011, 'dark', 4, .3, 6)

# The signs at Union Sq, worded and placed the way the photos show them.  Run by union_sq.py.
# A board is (letters, words, arrow, side of the arrow, platforms it leads to).  Every arrow is checked by the game's tests:
# follow it and you have to get closer to the trains it promises.
B_DN, B_UP, X_DN, X_UP, EL = ('bway_down',), ('bway_up',), ('lex_down',), ('lex_up',), ('l',)
def board_(letters, words, arrow='up', to=None, side='left'): return letters, words, arrow, side, to
pair = lambda a, wa, b, wb: (a, wa, 'both', 'left', None, b, wb)       # one arrow at each end, for the two sides of a platform
def clear(n, x, d): return (over(x, d) if n in PX else HIGH[n](x, d) + TL if n == 'l' else HIGH[n](x, d) + (2.65 if S.south_of(*uv(x, d)) > STEP_S else 3.15) if n in SPAN else LID[n](x, d)) - HIGH[n](x, d)
SIGHT = Sight([low, bway, lex, mezz]); SHIFTED = []
def hang_at(n, x, d, angle, front, back=None, w=2.6, h=2.2, free=(1.6, .9), least=-9., eras=('old','old'), tag=None, readers=None):
    """front is for people walking the way angle says, back for people coming the other way.  It hangs where the most of it can be read,
    at most that far along and to the side of the spot, and not at all if that is less than least."""
    fwd, u = V(-math.sin(angle), math.cos(angle), 0), V(math.cos(angle), math.sin(angle), 0); best = None; steps = lambda m: [0, *(s * m * k / 4 for k in (1, 2, 3, 4) for s in (1, -1))] if m else [0]
    def how(a, b, dz):
        q = V(x, d, 0) + fwd * a + u * b; z = HIGH[n](q[0], q[1]); up = clear(n, q[0], q[1]); g = min(h, up - .52); g_ = max(min(g, 2.), g + dz)
        if (a or b) and (PLAN.sheet.get(n) == 'M' and not inside(q[:2], RING[n]) or abs((SIGHT.floor(q[0], q[1], z + 1.9) or -99) - z) > .12): return None
        c = V(q[0], q[1], z + g_ + .225)
        if not SIGHT.fits(c, u, w): return (-1. - abs(a) - abs(b), a, b, g_)
        got = [r for r in (SIGHT.read(c - fwd * .0, u, -fwd, w) if front else None, SIGHT.read(c + fwd * .06, u, fwd, w) if back and eras[1] != 'new' else None) if r is not None]
        return ((sum(got) / len(got) + min(got)) / 2 if got else 0.) - .06 * abs(a) - .08 * abs(b) - .5 * (g - g_), a, b, g_
    first = how(0, 0, 0); best = first or (-2., 0, 0, h)
    if best[0] < .93:
        for a, b in sorted(((a, b) for a in steps(free[0]) for b in steps(free[1])), key=lambda v: abs(v[0]) + abs(v[1])): r = how(a, b, 0); best = r if r and r[0] > best[0] + 1e-6 else best
        for dz in (-.07, -.14, -.21): r = how(best[1], best[2], dz); best = r if r and r[0] > best[0] + 1e-6 else best
        if best[0] < least: return None
        first and best[0] > first[0] + .1 and SHIFTED.append((first[0], best[0]))
    q = V(x, d, 0) + fwd * best[1] + u * best[2]; x, d = q[0], q[1]; g = min(best[3], clear(n, x, d) - .47); z = HIGH[n](x, d); SIGHT.boards.append((V(x, d, z + g + .225), u, fwd, w / 2, z + g, z + g + .45))
    rods = [clear(n, x + u[0] * q, d + u[1] * q) for q in (-w / 2 + .3, 0, w / 2 - .3)]; sign(Place(ROOM_PIECE[n], x, d, z, angle), 0, 0, front, back, (rods[0], rods[2]), g, n, w, eras=eras, tag=tag, readers=readers)  # rods stop at the lowest ceiling or floor over either rod, not the centre
    return x, d
def hang(n, a, b, front, back=None, **k): (x, d), t = at(a), turned(a, b); hang_at(n, x, d, t, front, back, **k)     # over the spot a on the map, for people walking from there toward b
def above(n, front, back=None, w=None, **k):
    """Over the top of some stairs, for people about to go down them."""
    st = STAIR[n]; q = st.p.put(0, st.ln + .3); hang_at(st.upper, q[0], q[1], math.atan2(st.u[0], -st.u[1]), front, back, w=w or min(2.7, st.x1 * 2 + .5), free=(.5, 0), tag=n+':top', readers=(st.upper,n), **k)
def below(n, front, back=None, w=None, **k):
    """Over the foot of them, for people about to climb."""
    st = STAIR[n]; q = st.p.put(0, -.45); hang_at(st.lower, q[0], q[1], math.atan2(-st.u[0], st.u[1]), front, back, w=w or min(2.7, st.x1 * 2 + .5), free=(.7, 0), tag=n+':foot', readers=(st.lower,n), **k)
def on_edge(n, w, items):
    """On the edge of the floor above, where you see it all the way down the stairs."""
    st = STAIR[n]; m, lo, hi = st.brow; q = st.p.put(0, m + .015); p = Place(ROOM_PIECE[st.lower], q[0], q[1], st.h0, math.atan2(-st.u[0], st.u[1]) + math.pi); flat_board(p, 0, 0, B_(w, *items), lo + max(.02, (hi - lo - .45) / 2), st.lower, tag=n, kind='edge', reader=n)
DOWNTOWN, UPTOWN_Q = board_(NQRW, 'Downtown &\nBrooklyn', 'down', B_DN), board_(NQRW, 'Uptown &\nQueens', 'down', B_UP); DOWN_L, UP_L = board_(NQRW, 'Downtown & Brooklyn\nL two levels down', 'down', B_DN), board_(NQRW, 'Uptown & Queens\nL two levels down', 'down', B_UP)
LEX_DN, LEX_UP_ = board_(LEXI, 'Downtown &\nBrooklyn', 'down', X_DN), board_(LEXI, 'Uptown &\nThe Bronx', 'down', X_UP); L_DOWN = board_(ELL, 'To 8 Avenue\n& Brooklyn', 'down', EL)
EXIT_16, EXIT_14 = board_((), 'Exit 16 St &\nUnion Sq West @'), board_(LEXI, 'Exit 14 St &\nUnion Sq', 'up', X_DN + X_UP); EXIT_4AV, EXIT_15 = board_((), 'Exit 14 St & 4 Av @'), board_((), 'Exit 15 St &\nUnion Sq East'); EXIT_BWAY = board_((), 'Exit 14 St &\nBroadway')
BROADWAY, LEXINGTON = board_(NQRW + ELL, 'Exit 14 St-16 St\nUnion Sq West', 'up', B_DN + B_UP), board_(LEXI, 'Lexington Av\nExit 14 St & 4 Av', 'up', X_DN + X_UP)

B_ = long_board
def face_at(n, u, v, facing, w, front, back=None, h=2.25, to=(), back_to=(), fixed=False, eras=('old','old')):
    """A board near the spot u, v on the map.  Its front looks the way facing says, in degrees from uptown."""
    x, d = at((u, v)); hang_at(n, x, d, -math.radians(facing + 180), B_(w, *front, to=to), back and B_(w, *back, to=back_to), w=w, h=h, free=(0, 0) if fixed else (2.4, 1.2) if PLAN.sheet.get(n) == 'M' else (2.4, .6), eras=eras)
def on_stairs(n, w, front, back=None, to=(), top=True, back_to=(), eras=('old','old')): (above if top else below)(n, B_(w, *front, to=to), back and B_(w, *back, to=back_to), w=w, eras=eras)
def on_fence(n, a, b, k, w, items, to=(), h=2.30):
    """On the girder over a fence that runs from a to b, looking into the room."""
    a, b = at(a), at(b); q, ln = toward(ROOM_PIECE[n], a, b, HIGH[n]); m = q.put(0, ln * k); t = math.atan2(q.s, q.c) + math.pi / 2; s = Place(ROOM_PIECE[n], *m, t); t += 0 if inside(s.put(0, -.5)[:2], RING[n]) else math.pi
    flat_board(Place(ROOM_PIECE[n], *m, t), 0, -.13, B_(w, *items, to=to), h, n)

# Blank backs only. A transfer back carries no arrow, because the same face can hang between stairs
# where the nearest one is behind you; stair boards can point, because the opening is right there.
AWAY = {'bway_down': ('Exit', '((L456))', '|', 'Uptown', '((NQRW))'), 'bway_up': ('Exit', '((L456))', '|', 'Downtown', '((NQRW))'),
    'lex_down': ('Exit', '((LNQRW))', '|', 'Uptown', '(456)'), 'lex_up': ('Exit', '((LNQRW))', '|', 'Downtown', '(456)')}
FILLED = ('old', 'new')
def sides_of(n, up=False):
    st = STAIR[n]; going = st.u if up else -st.u; left = V(-going[1], going[0]); lower = st.upper if up else st.lower
    if lower in PX:
        a, b = {'lex_down': (('Local', '(6)'), ('Express', '(45)')), 'lex_up': (('Express', '(45)'), ('Local', '(6)'))}[lower]
        way = SX.smooth_way(SX.find(*st.f)[0]); a, b = (a, b) if float(going @ way) > 0 else (b, a); return ('v<', *a, '|', *b, 'v>')
    if lower in SPAN:
        p = DECK[lower]; across = p.put(1, 0) - p.put(0, 0); local = across[:2] * (-1 if lower == 'bway_down' else 1)
        a, b = (('Local', '(RW)'), ('Express', '(NQ)')); a, b = (a, b) if float(local @ left) > 0 else (b, a); return ('v<', *a, '|', *b, 'v>')
    across = P.put(1, 0) - P.put(0, 0); a, b = 'Brooklyn', '8 Avenue'; a, b = (a, b) if float(across[:2] @ left) > 0 else (b, a); return ('v<', a, '|', '(L)', '|', b, 'v>')

# ---- Broadway's mezzanine.  Down to the trains
for ns, words, to_ in ((('n1', 'n2', 'm1', 's1'), ('v', 'Downtown\n& Brooklyn', '|', '((NQRW))'), B_DN), (('n3', 'n4', 'm2', 's2'), ('v', 'Uptown &\nQueens', '|', '((NQRW))'), B_UP)):   # over the open ones they read from both sides
    for n in ns: on_stairs(n, 2.6, words, words if n[0] == 's' else AWAY[STAIR[n].lower], to=[('v', to_)], eras=('old','old') if n[0]=='s' else FILLED)
on_stairs('s3', 3.1, ('v', 'Downtown\n& Brooklyn', '((NQRW))', '|', '(L)', 'Two\nlevels\ndown', 'v'), AWAY['bway_down'], to=[('v', B_DN + EL)], eras=FILLED); on_stairs('s4', 3.1, ('v', 'Uptown &\nQueens', '((NQRW))', '|', '(L)', 'Two\nlevels\ndown', 'v'), AWAY['bway_up'], to=[('v', B_UP + EL)], eras=FILLED)
# and along it
SOUTHWARD, SIXTEEN = ('^', 'Exit', '14 St & Union Sq', '(L456)', '|', '((NQRW))'), ('^', 'Exit', '16 St &\nUnion Sq West', '@')   # Broadway's stairs are beside/behind the first boards
for n, u, v, w in (('north', 178, 322, 3.4), ('north', 202, 318, 3.4), ('strip', 216, 410, 3.6), ('strip', 238, 480, 3.6), ('strip', 272, 585, 3.6)): face_at(n, u, v, 341, w, SOUTHWARD, SIXTEEN, to=[('^', X_DN + X_UP + EL)])
for n, u, v, f, way, back in (('north', 192, 350, 341, '^', 'uturn'), ('strip', 258, 566, 341, '<', '>'), ('ramp', 322, 672, 341, 'uturn', '^'), ('link_e', 440, 672, 90, '^', 'uturn')): face_at(n, u, v, f, 1.3, (way, 'POLICE\nTransit Bureau'), back and (back, 'POLICE\nTransit Bureau'), h=2.3)
for u, v in ((313, 702), (329.5, 696)): face_at('ramp' if inside(at((u, v)), RING['ramp']) else 'hall', u, v, 341, 3.8, ('<', 'Exit', '@', '(L456)', '|', '(L)', '^'), SIXTEEN, to=[('<', X_DN + X_UP), ('^', EL)])
face_at('hall', 358, 708, 71, 3.8, ('v<', '(L)', 'Two levels\ndown', '|', 'Uptown &\nQueens', '((NQRW))', 'v>'), ('v<', 'Uptown &\nQueens', '((NQRW))', '|', '(L)', 'Two levels\ndown', 'v>'))
face_at('hall', 312, 718, 71, 3.8, ('v<', '(L)', 'Two levels\ndown', '|', 'Downtown\n& Brooklyn', '((NQRW))', 'v>'), ('v<', 'Downtown\n& Brooklyn', '((NQRW))', '|', '(L)', 'Two levels\ndown', 'v>'))

# ---- the way across: one pair of boards over each side of it
EASTWARD, WESTWARD = ('^', 'Exit', '@', '#', '14 St-15 St, 4 Av\nUnion Sq East', '(L)', '|', '^', '(456)'), ('^', 'Exit', '14 St-16 St\nUnion Sq West', '@', '#', '(NQRW)', '|', '^', '(L)')
for u, v in ((475, 669.5), (472, 684)): face_at('link_e', u, v, 270, 3.6, EASTWARD, WESTWARD, to=[('^', X_DN + X_UP)], back_to=[('^', B_DN + B_UP)])
face_at('link', 382, 675, 90, 3.2, ('uturn', '(456)', '|', '<^', '(L)', '|', '^', '@', '(NQRW)'), ('^', 'Exit', '(456)', '|', 'Elevator', '@', '#'), to=[('^', B_DN + B_UP)], back_to=[('^', X_DN + X_UP)]); face_at('link', 380, 692, 90, 3.6, ('^', 'Exit', '16 St &\nUnion Sq West', '(NQRW)'), ('^', 'Exit', '14 St-15 St, 4 Av\nUnion Sq East', '(456)'), to=[('^', B_DN + B_UP)], back_to=[('^', X_DN + X_UP)])

# ---- the crossing over the 4 5 6
on_fence('bridge_n', (530.3, 704), (620.3, 642), .30, 4.4, ('<', 'Exit', '14 St-16 St\nUnion Sq East\nUptown & Bronx', '(456)', '|', '14 St-16 St\nUnion Sq West', '((LNQRW))', 'Exit', '>'), to=[('<', X_UP), ('>', B_DN + B_UP)])
on_stairs('z1', 2.8, ('v', 'Downtown\n& Brooklyn', '(456)'), AWAY['lex_down'], to=[('v', X_DN)], eras=FILLED); on_stairs('x2', 2.9, ('v', 'Downtown & Brooklyn', '(456)'), AWAY['lex_down'], to=[('v', X_DN)], eras=FILLED)
on_fence('bridge_n', (549, 659.3), (554, 669.7), .5, 2.95, ('v<', 'Downtown\n& Brooklyn', '(456)', '|', 'Exit', '15 St & Union Sq East\nUptown & The Bronx', '(456)', '^>'))
face_at('bridge_n', 600, 653, 240, 3.4, ('<^', 'Exit', '15 St & Union Sq East', '|', 'Uptown', '(456)', 'v>'), ('^', 'Exit', '14 St-16 St\nUnion Sq West', '(LNQRW)'), back_to=[('^', B_DN + B_UP)])
# the walks beside the platforms
for u, v in ((614, 692), (650, 754)):   # over the walk, between the columns and the fence
    s_ = SX.find(*at((u, v)))[0]; q = SX.put(s_, (E['lex_up'][0](s_) + 2.75 + min(E['lex_up'][1](s_), 9.2)) / 2 + .1); way = SX.smooth_way(s_); hang_at('gallery_u', q[0], q[1], math.atan2(way[0], -way[1]), B_(2.4, '^', 'Exit', '14 Street &\n4 Avenue'), B_(2.4, '^', 'Exit', '15 St', '|', '(NQRW)'), w=2.4)
face_at('gallery_d', 521, 583, 0, 1.8, ('^', 'Exit', '14 St-16 St'), ('v', 'Downtown', '(456)'), eras=FILLED)
for n in ('y1', 'y2', 'y3'): on_stairs(n, 1.9, ('v', '(456)', 'Uptown'), AWAY['lex_up'], to=[('v', X_UP)], eras=FILLED)
for n in ('y4', 'y5'): on_stairs(n, 2.1, ('v', '(456)', 'Uptown'), AWAY['lex_up'], to=[('v', X_UP)], eras=FILLED)
for n in ('x1', 'x3', 'x4', 'x5'): on_stairs(n, 2.1, ('v', '(456)', 'Downtown'), AWAY['lex_down'], to=[('v', X_DN)], eras=FILLED)

# ---- 14 St & 4 Av
hang('cut', (565, 786), (573, 802), B_(2.6, '^', '(L456)', '14 St & 4 Av', to=[('^', X_DN)]), B_(2.6, 'Exit', '((NQRW))'), w=2.6, eras=FILLED)
face_at('main', 558, 808, 170, 3.6, ('^', 'Exit', '@', '15 St & 16 St\nUnion Sq', '|', '^', '(NQRW)'), ('Exit', '14 St & 4 Av', '((L456))'), to=[('^', B_DN + B_UP)], eras=FILLED)
face_at('main', 690, 838, 90, 3.6, ('^', '(NQRW)', '(L)', '|', 'Uptown &\nThe Bronx', '(456)', '^>'), ('^', 'Exit', '14 St & 4 Av', '@'), to=[('^', B_DN + B_UP + EL), ('^>', X_UP)]); hang('main', (660, 832), (640, 834), B_(3.2, '^', 'Downtown\n& Brooklyn', '(456)', '|', '(LNQRW)', to=[('^', X_DN)]), B_(3.2, '^', 'Exit', '14 St & 4 Av', '@'), w=3.2)
hang('main', (580, 832), (572, 818), B_(3.4, '^', '@', '(NQRW)', '|', 'Exit', 'Union Sq West', to=[('^', B_DN + B_UP)]), B_(3.4, '^', 'Exit', '14 St & 4 Av', '@'), w=3.4)
on_stairs('k1', 3.0, ('v', '(L)', 'To 8 Avenue & Brooklyn'), ('Exit', '((456))'), to=[('v', EL)], eras=FILLED); face_at('main', 552, 812, 90, .7, ('(L)', 'v'), ('v', '(L)'), fixed=True)
q = min((c for c in STANDING if inside(c, RING['main'])), key=lambda c: math.dist(c, at((568, 814)))); flat_board(Place(mezz, *q, HIGH['main'](*q), 0.), 0, -.15, B_(.42, '<', '((NQRW))'), 1.75, 'main')

# ---- the L and what leads to it
face_at('west_n', 280.6, 754.5, 345, 2.5, ('^', 'Exit', '14 St & Broadway', '(L)'), ('(NQRW)', 'Broadway', '^>'), h=2.15, back_to=[('^>', B_DN + B_UP)]); face_at('west_s', 278.6, 838, 0, .7, ('Exit',), ('((NQRW))',), h=2.05, eras=FILLED)
face_at('west', 230, 868, 90, 3.0, ('v', '(L)', 'To 8 Avenue & Brooklyn'), ('^', 'Exit', '14 St & Broadway', '|', '(NQRW)'), to=[('v', EL)], back_to=[('^', B_DN + B_UP)]); above('w3', L_DOWN, B_(2.4, 'Exit', '((NQRW))'), eras=FILLED)
for n in ('w1', 'w2'): on_stairs(n, 2.4, ('^', 'Exit', '14 Street\nBroadway'), sides_of(n), top=False, eras=FILLED)
WEST_, EAST_ = ('v<', 'Brooklyn', '|', '(L)', '|', '8 Avenue', 'v>'), ('v<', '8 Avenue', '|', '(L)', '|', 'Brooklyn', 'v>')
for u in (110, 148, 239, 310, 632): face_at('l', u, 851.9, 90, 3.4, WEST_, EAST_, h=2.3)
for u in (366, 425): face_at('l', u, 851.9, 90, 3.4, ('<', 'East Side &\nBrooklyn', '|', '(L)', '|', '8 Av', '>'), ('<', '8 Av', '|', '(L)', '|', 'East Side &\nBrooklyn', '>'), h=2.3)
face_at('l', 412, 847.5, 270, 2.2, ('blue', '@', 'Boarding Area'), ('blue', '@', 'Boarding Area'), h=2.2); face_at('l', 435, 846, 270, .8, ('@', '^'), ('^', '@'), h=2.2, eras=FILLED)
face_at('l', 441, 851.9, 270, 3.0, ('^', 'Exit', '14 St, 4 Av &\nUnion Sq East', '(456)'), ('^', '(NQRW)', 'Broadway'), h=2.3, to=[('^', X_DN + X_UP)], back_to=[('^', B_DN + B_UP)]); face_at('l', 610, 851.9, 90, 3.0, ('^', 'Exit', '14 St, 4 Av &\nUnion Sq East', '(456)'), ('uturn', '(NQRW)', 'Broadway'), h=2.3, to=[('^', X_DN + X_UP)], eras=FILLED)
face_at('l', 268, 851.9, 90, 3.0, ('^', 'Exit', '14 St & Broadway'), ('^', '(NQRW)', 'Broadway'), h=2.3, back_to=[('^', B_DN + B_UP)])
for n in ('b1a', 'b2a'): on_stairs(n, 2.4, ('v', '(L)', 'To 8 Avenue &\nBrooklyn'), tuple('<' if t=='v<' else '>' if t=='v>' else t for t in sides_of(n, up=True)), to=[('v', EL)], eras=FILLED)
on_stairs('b1c', 2.3, ('^', 'Downtown\n& Brooklyn', '(NQRW)'), sides_of('b1c'), top=False, to=[('^', B_DN)], eras=FILLED); on_stairs('b2c', 2.3, ('^', 'Uptown &\nQueens', '(NQRW)'), sides_of('b2c'), top=False, to=[('^', B_UP)], eras=FILLED)
for n in ('k3', 'k4'): on_stairs(n, 2.7, ('^', 'Exit', '14 St & 4 Av', '(456)'), sides_of(n), top=False, to=[('^', X_DN + X_UP)], eras=FILLED)

# ---- up from the platforms
for n in ('n1', 'n2', 'n3', 'n4'): on_stairs(n, 3.0, ('^', 'Exit', '16 St &\nUnion Sq West'), sides_of(n), top=False, eras=FILLED)
for n in ('m1', 'm2', 's1', 's2'): on_stairs(n, 2.7, ('^', 'Exit', '14 St &\nUnion Sq', '(L456)'), sides_of(n), top=False, to=[('^', X_DN + X_UP)], eras=FILLED)
for n in ('x1', 'x2'): on_stairs(n, 2.6, ('^', 'Exit', '15 St', '(LNQRW)'), sides_of(n), top=False, to=[('^', B_DN + B_UP)], eras=FILLED)
for n in ('y1', 'y2'): on_stairs(n, 2.8, ('^', 'Exit', '14 St-15 St', '(LNQRW)'), sides_of(n), top=False, to=[('^', B_DN + B_UP)], eras=FILLED)
for n in ('x3', 'x4', 'x5', 'y3', 'y4', 'y5'): on_stairs(n, 2.7, ('^', 'Exit', '14 St & 4 Av', '(LNQRW)'), sides_of(n), top=False, to=[('^', B_DN + B_UP + EL)], eras=FILLED)

# ---- across the platforms: which side is which.  Broadway's say so without the words
for n, s in (('bway_down', (240, 400, 560, 700)), ('bway_up', (235, 440, 560, 700))):
    t = SPAN[n][0]; L_, R_ = ('(RW)', '(NQ)') if n == 'bway_down' else ('(NQ)', '(RW)'); a, b = ('Local', 'Express') if n == 'bway_down' else ('Express', 'Local')
    for v in s:
        v = min((v + o for o in range(-48, 49, 4)), key=lambda c: abs(c - v) + 99 * any(taken(*at(S.B(t, c + k)), .7, on=n) or any(inside(S.B(t, c + k), r) for r in S.PLATFORM_ROOMS.values()) for k in range(-26, 27, 4)))   # where people have room to read it
        hang(n, S.B(t, v), S.B(t, v - 20), B_(3., '<', L_, a, '|', b, R_, '>'), B_(3., '<', R_, b, '|', a, L_, '>'), w=3.)
for n, u, v, l, r in (('bway_up', 365, 748, '(RW)', '(NQ)'), ('bway_down', 318, 762, '(NQ)', '(RW)')): face_at(n, u, v, 341, 3.2, ('<', l, '|', 'v', '(L)', 'Next\nstairway', '|', r, '>'), ('^', 'Exit', '14 St &\nUnion Sq', '(456)', '|', '(L)'), to=[('v', EL)], back_to=[('^', X_DN + X_UP)])
for n, u, v in (('bway_up', 220, 332), ('bway_down', 168, 345)): face_at(n, u, v, 161, 3.6, ('^', 'Exit', '16 St & Union Square West', '|', '@', 'uturn'), AWAY[n], eras=FILLED)
CROSSWISE = {}
def in_view(n, s, reach):
    """Is there a staircase or a room on the middle of this platform, this close?"""
    return any(taken(*SX.put(s + k, (E[n][0](s + k) + E[n][1](s + k)) / 2)[:2], .5, on=n) or inside(SX.put(s + k, (E[n][0](s + k) + E[n][1](s + k)) / 2)[:2], [at(c) for c in S.SIGNAL_ROOM]) for k in np.arange(-reach, reach + .1, 1.))
SIDES = {'lex_down': (('Local', '(6)'), ('Express', '(45)')), 'lex_up': (('Express', '(45)'), ('Local', '(6)'))}   # left and right, walking uptown
for n, marks in (('lex_down', (124, 143, 178, SX.find(*at((527, 622)))[0], 206, 228)), ('lex_up', (12, 34, 56, 76, 133, 152))):
    a, b = SIDES[n]; CROSSWISE[n] = []
    for s in marks:
        s = min((s + o for o in np.arange(-9, 9.1, .75)), key=lambda c: abs(c - s) + 40 * in_view(n, c, .8) + 12 * in_view(n, c, 2.) + 60 * any(abs(c - m) < 5 for m in CROSSWISE[n])); CROSSWISE[n].append(s); q = SX.put(s, (E[n][0](s) + E[n][1](s)) / 2); way = SX.smooth_way(s)
        w = 3.2 if E[n][1](s) - E[n][0](s) > 5.4 else 2.8; hang_at(n, q[0], q[1], math.atan2(-way[0], way[1]), B_(w, '<', *a, '|', *b, '>'), B_(w, '<', *b, '|', *a, '>'), w=w, h=2.2, free=(2., 0))
for n in ('x2', 'x4', 'x5', 'y1', 'y2', 'y3', 'y4', 'y5'):   # and in big letters over the foot of the stairs, for whoever comes down them
    st = STAIR[n]; a, b = SIDES[st.lower]; way = SX.smooth_way(SX.find(*st.f)[0]); a, b = (a, b) if -float(st.u[0] * way[0] + st.u[1] * way[1]) > 0 else (b, a); on_edge(n, 2.8 if n == 'x2' else 1.4, ('<' if n == 'x2' else 'v<', *a, '|', *b, '>' if n == 'x2' else 'v>'))
# along the edges, where each side goes, and the station's name
def beside_track(n, x, d, angle, items, w=3.4): hang_at(n, x, d, angle, B_(w, *items), None, w=w, h=2.2, free=(0, 3.), least=.5, eras=('old','plain'))   # track side stays plain; nobody reads it from the floor
NAME_ = ('|', '14 Street-Union Square', '|'); GOES = {('bway_down', -1): ('Downtown via\nBroadway Local', '|', '(R)', 'To Bay Ridge-95 St', '(W)', 'Whitehall St'), ('bway_down', 1): ('Downtown via\nBroadway Express', '|', '(NQ)', 'To Coney Island'), ('bway_up', 1): ('Uptown & Queens\nvia Bway Local', '|', '(R)', 'Forest Hills', '(W)', 'Astoria'), ('bway_up', -1): ('Uptown via\nBway Express', '|', '(N)', 'Astoria', '(Q)', '96 St'),
    ('lex_down', 0): ('Downtown via\nLexington Av Local', '|', '(6)', 'To Brooklyn Bridge\nLate nights 4 to\nBrooklyn stops here'), ('lex_down', 1): ('Downtown via\nLex Av Express', '|', '(4)', 'Utica Av', '(5)', 'Flatbush Av'), ('lex_up', 0): ('Uptown via\nLex Av Express', '|', '(4)', 'Woodlawn', '(5)', 'Dyre Av'), ('lex_up', 1): ('Uptown via\nLexington Av Local', '|', '(6)', 'To Pelham Bay Park')}
for (n, side), items in GOES.items():
    if n in SPAN:
        p = DECK[n]; L = (SPAN[n][2] - SPAN[n][1]) * S.UNIT
        for k, d in enumerate(np.arange(14, L - 10, 27.)):
            q = p.put(side * (WB / 2 - 1.42), d); taken(q[0], q[1], .9, on=n) or beside_track(n, q[0], q[1], UPTOWN - side * math.pi / 2, NAME_ if k % 2 else items)
    else:
        for k, s in enumerate(np.arange(S.ENDS[n][0] + 11, S.ENDS[n][1] - 9, 24.)):
            s = next((s + o for o in (0, 1.5, -1.5, 3, -3, 4.5, -4.5, 6, -6, 7.5, -7.5) if not any(abs(s + o - m) < 3.6 for m in CROSSWISE[n]) and not in_view(n, s + o, 1.)), None)
            if s is None or E[n][1](s) - E[n][0](s) < 4.9: continue   # nobody could stand back far enough to read it
            q = SX.put(s, E[n][side](s) + (1.42 if side == 0 else -1.42)); way = SX.smooth_way(s); taken(q[0], q[1], .9, on=n) or any(inside(q[:2], [at(c) for c in S.SIGNAL_ROOM]) for _ in (0,)) or beside_track(n, q[0], q[1], math.atan2(-way[0], way[1]) + (math.pi / 2 if side == 0 else -math.pi / 2), NAME_ if k % 2 else items)
for side, items in ((1, ('East Side\n& Brooklyn', '|', '(L)', 'To Canarsie-\nRockaway Pkwy')), (-1, ('14 Street\nLocal', '|', '(L)', 'To 8 Avenue'))):   # the L says it once in a while
    for d in np.arange(20, LEN - 10, 34.): q = P.put(side * (XL - .62), d); f = (V(*P.put(1, 0)) - V(*P.put(0, 0))) * side; taken(q[0], q[1], .9, on='l') or any(inside(q[:2], c) for c in CASES) or beside_track('l', q[0], q[1], math.atan2(-f[0], f[1]), items, 3.2)
s_, t_ = SX.find(*at((572, 728))); q = SX.put(s_, E['lex_down'][0](s_) + 1.42); way = SX.smooth_way(s_); beside_track('lex_down', q[0], q[1], math.atan2(-way[0], way[1]) + math.pi / 2, ('red', '|', 'Stand clear of moving platform', '|'), 2.6)

# ---- over the turnstiles, for people coming in, and at the foot of every way up to the street
for k, f in S.FARE.items():
    words = ('|', '14 Street & Broadway', '(L)', '|') if k == 'lw' else ('|', 'Entry', '(456LNQRW)' if k in ('se', 'sw', 'sw_e', '15') else '(NQRWL456)', '|')
    for a, b in f['banks']:
        t = turned(a, b) + math.pi / 2; (x, d) = at(mid(a, b)); v = (-math.sin(t), math.cos(t)); t += math.pi if inside((x + v[0], d + v[1]), RING[f['rooms'][0]]) else 0
        ln = math.dist(at(a), at(b)); two = ln > 4.4 and k != 'se'; w = min(2.6, ln * .46) if two else 3.0 if k == 'se' else 2.6; low_ = min(clear(m, x, d) for m in f['rooms'])
        for o in ((.26, .74) if two else (.5,)): x, d = at((a[0] + (b[0] - a[0]) * o, a[1] + (b[1] - a[1]) * o)); n = f['rooms'][1]; hang_at(n if inside((x, d), RING[n]) else f['rooms'][0], x, d, t, B_(w, *words), B_(w, '|', 'Exit', '|'), w=w, h=min(2.35, max(1.95, low_ - .53)))
done = set()
for name, (e, me, steps) in EXITS.items():
    st = steps[0]; q = st.p.put(0, -.4); w = min(2.6, st.x1 * 2 + .7); mate = next((m for m, (f_, _, o) in EXITS.items() if m != name and f_['frm'] == e['frm'] and math.dist(o[0].p.put(0, -.4)[:2], q[:2]) < 3.4), None)
    if mate:   # two flights that start back to back share one board, which looks at the people coming to them
        if mate not in done:
            r = EXITS[mate][2][0].p.put(0, -.4); m = ((q[0] + r[0]) / 2, (q[1] + r[1]) / 2); c = [sum(p[k] for p in RING[e['frm']]) / len(RING[e['frm']]) for k in (0, 1)]; u = (-st.u[1], st.u[0]); u = u if (m[0] - c[0]) * u[0] + (m[1] - c[1]) * u[1] > 0 else (-u[0], -u[1]); w = min(2.4, math.dist(q[:2], r[:2]) + .5); hang_at(e['frm'], m[0] - u[0] * .9, m[1] - u[1] * .9, math.atan2(-u[0], u[1]), B_(w, '<', 'Exit', e['at'].replace(' & ', ' &\n'), '>'), B_(w, 'Entry', '((NQRW456L))'), w=w, h=2.2, eras=FILLED)
    else: hang_at(e['frm'], q[0], q[1], math.atan2(-st.u[0], st.u[1]), B_(w, '^', 'Exit', e['at'].replace(' & ', ' &\n')), B_(w, 'Entry', '((NQRW456L))'), w=w, h=2.2, eras=FILLED)
    done.add(name); st = steps[-1]; p = Place(STREETS['up_' + name[7:]], *st.f, e['to'], math.atan2(-st.u[0], st.u[1])); w = max(2.2, min(3.4, st.x1 * 2 + .3)); STREET_KIND[e['kind']] == 'sidewalk' or sign(p, 0, max(.2, st.ln - .1), B_(w, '14 Street-\nUnion Sq', '((NQRW456L))'), B_(w, '14 Street-\nUnion Sq', '((NQRW456L))'), 0, 2.45, 'up_' + name[7:], w=w, eras=('new','old'), tag=name)

# when the trains come
for n, spots in (('l', ((185, 858), (428, 851.9), (582, 846))), ('bway_down', (S.B(45.5, 250), S.B(45.5, 520), S.B(45.5, 755))), ('bway_up', (S.B(95.9, 240), S.B(95.9, 490), S.B(95.9, 650))), ('lex_down', ((602, 793), (513.5, 556))), ('lex_up', ((590, 650), (700, 840)))):
    for q in spots: (x, d) = at(q); a = 0. if n != 'l' else -math.pi / 2; a = UPTOWN if n in SPAN else math.atan2(-SX.smooth_way(SX.find(x, d)[0])[0], SX.smooth_way(SX.find(x, d)[0])[1]) if n in PX else a; prop(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), a), 'clock', 0, 0, n)

for n, u, v, f in (('hall', 319.3, 719.8, 161), ('north', 186, 300, 161), ('link', 418, 664, 90), ('link_e', 502, 680, 270), ('main', 612, 822, 110), ('main', 696, 838, 80)): (x, d) = at((u, v)); prop(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), -math.radians(f)), 'clock', 0, 0, n)   # and before you get to the platforms
clear_view(); step_aside(lambda x, d: any(inside((x, d), RING[n]) for n in FLAT) and not any(inside((x, d), o) for o in WALLED) and not crowded(mezz, [(x, d)], .5, BOXES))
print('signs moved to where they can be read:', len(SHIFTED), 'of', len(SIGHT.boards), flush=True)

# The signs at Union Sq, worded and placed the way the photos show them.  Run by union_sq.py.
# A board is (letters, words, arrow, side of the arrow, platforms it leads to).  Every arrow is checked by the game's tests:
# follow it and you have to get closer to the trains it promises.
B_DN, B_UP, X_DN, X_UP, EL = ('bway_down',), ('bway_up',), ('lex_down',), ('lex_up',), ('l',)
def board_(letters, words, arrow='up', to=None, side='left'): return letters, words, arrow, side, to
pair = lambda a, wa, b, wb: (a, wa, 'both', 'left', None, b, wb)       # one arrow at each end, for the two sides of a platform
def clear(n, x, d): return (over(x, d) if n in PX else HIGH[n](x, d) + TL if n == 'l' else HIGH[n](x, d) + (2.65 if S.south_of(*uv(x, d)) > STEP_S else 3.15) if n in SPAN else LID[n](x, d)) - HIGH[n](x, d)
def hang_at(n, x, d, angle, front, back=None, w=2.6, h=2.2):
    """front is for people walking the way angle says, back for people coming the other way."""
    up = clear(n, x, d); sign(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), angle), 0, 0, front, back, up, min(h, up - .52), n, w)
def hang(n, a, b, front, back=None, **k): (x, d), t = at(a), turned(a, b); hang_at(n, x, d, t, front, back, **k)     # over the spot a on the map, for people walking from there toward b
def above(n, front, back=None, w=None):
    """Over the top of some stairs, for people about to go down them."""
    st = STAIR[n]; q = st.p.put(0, st.ln + .3); hang_at(st.upper, q[0], q[1], math.atan2(st.u[0], -st.u[1]), front, back, w=w or min(2.7, st.x1 * 2 + .5))
def below(n, front, back=None, w=None):
    """Over the foot of them, for people about to climb."""
    st = STAIR[n]; q = st.p.put(0, -.45); hang_at(st.lower, q[0], q[1], math.atan2(-st.u[0], st.u[1]), front, back, w=w or min(2.7, st.x1 * 2 + .5))
DOWNTOWN, UPTOWN_Q = board_(NQRW, 'Downtown &\nBrooklyn', 'down', B_DN), board_(NQRW, 'Uptown &\nQueens', 'down', B_UP); DOWN_L, UP_L = board_(NQRW, 'Downtown & Brooklyn\nL two levels down', 'down', B_DN), board_(NQRW, 'Uptown & Queens\nL two levels down', 'down', B_UP)
LEX_DN, LEX_UP_ = board_(LEXI, 'Downtown &\nBrooklyn', 'down', X_DN), board_(LEXI, 'Uptown &\nThe Bronx', 'down', X_UP); L_DOWN = board_(ELL, 'To 8 Avenue\n& Brooklyn', 'down', EL)
EXIT_16, EXIT_14 = board_((), 'Exit 16 St &\nUnion Sq West @'), board_(LEXI, 'Exit 14 St &\nUnion Sq', 'up', X_DN + X_UP); EXIT_4AV, EXIT_15 = board_((), 'Exit 14 St & 4 Av @'), board_((), 'Exit 15 St &\nUnion Sq East'); EXIT_BWAY = board_((), 'Exit 14 St &\nBroadway')
BROADWAY, LEXINGTON = board_(NQRW + ELL, 'Exit 14 St-16 St\nUnion Sq West', 'up', B_DN + B_UP), board_(LEXI, 'Lexington Av\nExit 14 St & 4 Av', 'up', X_DN + X_UP)

B_ = long_board
def face_at(n, u, v, facing, w, front, back=None, h=2.25, to=(), back_to=()):
    """A board over the spot u, v on the map.  Its front looks the way facing says, in degrees from uptown."""
    x, d = at((u, v)); hang_at(n, x, d, -math.radians(facing + 180), B_(w, *front, to=to), back and B_(w, *back, to=back_to), w=w, h=h)
def on_stairs(n, w, front, back=None, to=(), top=True, back_to=()): (above if top else below)(n, B_(w, *front, to=to), back and B_(w, *back, to=back_to), w=w)
def on_fence(n, a, b, k, w, items, to=(), h=2.30):
    """On the girder over a fence that runs from a to b, looking into the room."""
    a, b = at(a), at(b); q, ln = toward(ROOM_PIECE[n], a, b, HIGH[n]); m = q.put(0, ln * k); t = math.atan2(q.s, q.c) + math.pi / 2; s = Place(ROOM_PIECE[n], *m, t); t += 0 if inside(s.put(0, -.5)[:2], RING[n]) else math.pi
    flat_board(Place(ROOM_PIECE[n], *m, t), 0, -.13, B_(w, *items, to=to), h, n)

# ---- Broadway's mezzanine.  Down to the trains
for n in ('n1', 'n2', 'm1', 's1'): on_stairs(n, 2.6, ('v', 'Downtown\n& Brooklyn', '(NQRW)'), ('^', 'Exit', '14 St &\nBroadway') if n == 's1' else None, to=[('v', B_DN)])
for n in ('n3', 'n4', 'm2', 's2'): on_stairs(n, 2.6, ('v', 'Uptown &\nQueens', '(NQRW)'), to=[('v', B_UP)])
on_stairs('s3', 3.1, ('v', 'Downtown\n& Brooklyn', '((NQRW))', '|', '(L)', 'Two\nlevels\ndown', 'v'), to=[('v', B_DN + EL)]); on_stairs('s4', 3.1, ('v', 'Uptown &\nQueens', '((NQRW))', '|', '(L)', 'Two\nlevels\ndown', 'v'), to=[('v', B_UP + EL)])
# and along it
SOUTHWARD, SIXTEEN = ('^', 'Exit', '14 St & Union Sq', '(NQRWL456)'), ('^', 'Exit', '16 St &\nUnion Sq West', '@')
for n, u, v, w in (('north', 178, 322, 3.4), ('north', 202, 318, 3.4), ('strip', 216, 410, 3.6), ('strip', 238, 480, 3.6), ('strip', 272, 585, 3.6)): face_at(n, u, v, 341, w, SOUTHWARD, SIXTEEN, to=[('^', X_DN + X_UP + EL)])
for n, u, v, f, way, back in (('north', 192, 350, 341, '^', 'uturn'), ('strip', 258, 566, 341, '<', None), ('ramp', 322, 672, 341, 'uturn', '^'), ('link_e', 440, 672, 90, '^', 'uturn')): face_at(n, u, v, f, 1.3, (way, 'POLICE\nTransit Bureau'), back and (back, 'POLICE\nTransit Bureau'), h=2.3)
for u, v in ((313, 702), (329.5, 696)): face_at('ramp' if inside(at((u, v)), RING['ramp']) else 'hall', u, v, 341, 3.8, ('<', 'Exit', '@', '(L456)', '|', '(L)', '^'), SIXTEEN, to=[('<', X_DN + X_UP), ('^', EL)])
face_at('hall', 358, 708, 71, 3.8, ('v<', '(L)', 'Two levels\ndown', '|', 'Uptown &\nQueens', '(NQRW)', 'v>'), ('v<', 'Uptown &\nQueens', '(NQRW)', '|', '(L)', 'Two levels\ndown', 'v>'))
face_at('hall', 312, 718, 71, 3.8, ('v<', '(L)', 'Two levels\ndown', '|', 'Downtown\n& Brooklyn', '(NQRW)', 'v>'), ('v<', 'Downtown\n& Brooklyn', '(NQRW)', '|', '(L)', 'Two levels\ndown', 'v>'))

# ---- the way across: one pair of boards over each side of it
EASTWARD, WESTWARD = ('^', 'Exit', '@', '14 St-15 St, 4 Av\nUnion Sq East', '(L)', '|', '^', '(456)'), ('^', 'Exit', '14 St-16 St\nUnion Sq West', '@', '(NQRW)', '|', '^', '(L)')
for u, v in ((475, 672), (472, 690)): face_at('link_e', u, v, 270, 3.8, EASTWARD, WESTWARD, to=[('^', X_DN + X_UP)], back_to=[('^', B_DN + B_UP)])
face_at('link', 382, 675, 90, 3.2, ('uturn', '(456)', '|', '<^', '(L)', '|', '^', '@', '(NQRW)'), ('^', 'Exit', '(456)', '|', 'Elevator', '@'), to=[('^', B_DN + B_UP)], back_to=[('^', X_DN + X_UP)]); face_at('link', 380, 692, 90, 3.6, ('^', 'Exit', '16 St &\nUnion Sq West', '(NQRW)'), ('^', 'Exit', '14 St-15 St, 4 Av\nUnion Sq East', '(456)'), to=[('^', B_DN + B_UP)], back_to=[('^', X_DN + X_UP)])

# ---- the crossing over the 4 5 6
on_fence('bridge_n', (530.3, 704), (620.3, 642), .30, 4.4, ('<', 'Exit', '14 St-16 St\nUnion Sq East\nUptown & Bronx', '(456)', '|', '14 St-16 St\nUnion Sq West', '((LNQRW))', 'Exit', '>'), to=[('<', X_UP), ('>', B_DN + B_UP)])
on_stairs('z1', 2.8, ('v', 'Downtown\n& Brooklyn', '(456)'), to=[('v', X_DN)]); on_stairs('x2', 2.9, ('v', 'Downtown & Brooklyn', '(456)'), to=[('v', X_DN)])
on_fence('bridge_n', (549, 659.3), (554, 669.7), .5, 2.9, ('v<', 'Downtown\n& Brooklyn', '(456)', '|', 'Exit', '^>', '15 St\nUptown', '(456)'))
face_at('bridge_n', 600, 653, 240, 3.4, ('^', 'Exit', '15 St & Union Sq East', '|', 'Uptown', '(456)', 'v>'), ('^', 'Exit', '14 St-16 St\nUnion Sq West', '(LNQRW)'), back_to=[('^', B_DN + B_UP)])
# the walks beside the platforms
face_at('gallery_u', 614, 692, 330, 2.6, ('^', 'Exit', '14 Street & 4 Avenue'), ('^', 'Exit', '15 St', '|', '(NQRW)')); face_at('gallery_u', 650, 754, 330, 2.6, ('^', 'Exit', '14 Street & 4 Avenue'), ('^', 'Exit', '15 St', '|', '(NQRW)')); face_at('gallery_d', 521, 583, 0, 1.8, ('^', 'Exit', '14 St-16 St'), None)
for n in ('y1', 'y2', 'y3'): on_stairs(n, 1.9, ('v', '(456)', 'Uptown'), to=[('v', X_UP)])
for n in ('y4', 'y5'): on_stairs(n, 2.1, ('v', '(456)', 'Uptown'), to=[('v', X_UP)])
for n in ('x1', 'x3', 'x4', 'x5'): on_stairs(n, 2.1, ('v', '(456)', 'Downtown'), to=[('v', X_DN)])

# ---- 14 St & 4 Av
hang('cut', (550, 778), (552, 800), B_(2.8, '^', '(L456)', '14 St & 4 Av', to=[('^', X_DN)]), None, w=2.8)
face_at('main', 558, 808, 170, 3.6, ('^', '@', '(NQRW)', '|', '^', 'Exit', '@', '15 St & 16 St\nUnion Sq'), None, to=[('^', B_DN + B_UP)])
face_at('main', 690, 838, 90, 3.6, ('^', '(NQRW)', '(L)', '|', 'Uptown &\nThe Bronx', '(456)', '^>'), ('^', 'Exit', '14 St & 4 Av', '@'), to=[('^', B_DN + B_UP + EL), ('^>', X_UP)]); hang('main', (660, 832), (640, 834), B_(3.2, '^', 'Downtown\n& Brooklyn', '(456)', '|', '(LNQRW)', to=[('^', X_DN)]), B_(3.2, '^', 'Exit', '14 St & 4 Av', '@'), w=3.2)
hang('main', (580, 832), (572, 818), B_(3.4, '^', '@', '(NQRW)', '|', 'Exit', 'Union Sq West', to=[('^', B_DN + B_UP)]), B_(3.4, '^', 'Exit', '14 St & 4 Av', '@'), w=3.4)
on_stairs('k1', 3.0, ('v', '(L)', 'To 8 Avenue & Brooklyn'), to=[('v', EL)])
q = min((c for c in STANDING if inside(c, RING['main'])), key=lambda c: math.dist(c, at((568, 814)))); flat_board(Place(mezz, *q, HIGH['main'](*q), 0.), 0, -.15, B_(.42, '<', '((NQRW))'), 1.75)

# ---- the L and what leads to it
face_at('west_n', 281.5, 757, 341, 2.4, ('^', 'Exit', '14 St & Broadway', '(L)'), ('^', '(NQRW)', 'Broadway'), h=2.1, back_to=[('^', B_DN + B_UP)]); face_at('west_s', 278.6, 838, 0, .7, ('Exit',), None, h=2.05)
face_at('west', 230, 868, 90, 3.0, ('v', '(L)', 'To 8 Avenue & Brooklyn'), ('^', 'Exit', '14 St & Broadway', '|', '(NQRW)'), to=[('v', EL)], back_to=[('^', B_DN + B_UP)]); above('w3', L_DOWN)
for n in ('w1', 'w2'): on_stairs(n, 2., ('v', '(L)', '8 Av & Brooklyn'), to=[('v', EL)]); on_stairs(n, 2.4, ('^', 'Exit', '14 Street\nBroadway'), top=False)
WEST_, EAST_ = ('v<', 'Brooklyn', '|', '(L)', '|', '8 Avenue', 'v>'), ('v<', '8 Avenue', '|', '(L)', '|', 'Brooklyn', 'v>')
for u in (110, 150, 232, 310, 580, 632): face_at('l', u, 851.9, 90, 3.4, WEST_, EAST_, h=2.3)
for u in (370, 425): face_at('l', u, 851.9, 90, 3.4, ('<', 'East Side &\nBrooklyn', '|', '(L)', '|', '8 Av', '>'), ('<', '8 Av', '|', '(L)', '|', 'East Side &\nBrooklyn', '>'), h=2.3)
face_at('l', 412, 847.5, 270, 2.2, ('blue', '@', 'Boarding Area'), ('blue', '@', 'Boarding Area'), h=2.35)
face_at('l', 441, 851.9, 270, 3.0, ('^', 'Exit', '14 St, 4 Av &\nUnion Sq East', '(456)'), ('^', '(NQRW)', 'Broadway'), h=2.3, to=[('^', X_DN + X_UP)], back_to=[('^', B_DN + B_UP)]); face_at('l', 610, 851.9, 90, 3.0, ('^', 'Exit', '14 St, 4 Av &\nUnion Sq East', '(456)'), None, h=2.3, to=[('^', X_DN + X_UP)])
face_at('l', 268, 851.9, 90, 3.0, ('^', 'Exit', '14 St & Broadway'), ('^', '(NQRW)', 'Broadway'), h=2.3, back_to=[('^', B_DN + B_UP)])
on_stairs('b1a', 2.2, ('v', '(L)', 'Two levels\ndown'), to=[('v', EL)]); on_stairs('b2a', 2.2, ('v', '(L)', 'Two levels\ndown'), to=[('v', EL)])
on_stairs('b1c', 2.3, ('^', 'Downtown\n& Brooklyn', '(NQRW)'), top=False, to=[('^', B_DN)]); on_stairs('b2c', 2.3, ('^', 'Uptown &\nQueens', '(NQRW)'), top=False, to=[('^', B_UP)])
for n in ('k3', 'k4'): on_stairs(n, 2.7, ('^', 'Exit', '14 St & 4 Av', '(456)'), top=False, to=[('^', X_DN + X_UP)])

# ---- up from the platforms
for n in ('n1', 'n2', 'n3', 'n4'): on_stairs(n, 3.0, ('^', 'Exit', '16 St &\nUnion Sq West'), top=False)
for n in ('m1', 'm2', 's1', 's2', 's3', 's4'): on_stairs(n, 2.7, ('^', 'Exit', '14 St &\nUnion Sq', '(L456)'), top=False, to=[('^', X_DN + X_UP)])
for n in ('x1', 'x2'): on_stairs(n, 2.6, ('^', 'Exit', '15 St', '(LNQRW)'), top=False, to=[('^', B_DN + B_UP)])
for n in ('y1', 'y2'): on_stairs(n, 2.8, ('^', 'Exit', '14 St-15 St', '(LNQRW)'), top=False, to=[('^', B_DN + B_UP)])
for n in ('x3', 'x4', 'x5', 'y3', 'y4', 'y5'): on_stairs(n, 2.7, ('^', 'Exit', '14 St & 4 Av', '(LNQRW)'), top=False, to=[('^', B_DN + B_UP + EL)])

# ---- across the platforms: which side is which.  Broadway's say so without the words
for n, s in (('bway_down', (240, 400, 560, 700)), ('bway_up', (235, 440, 560, 700))):
    t = SPAN[n][0]; L_, R_ = ('(RW)', '(NQ)') if n == 'bway_down' else ('(NQ)', '(RW)'); a, b = ('Local', 'Express') if n == 'bway_down' else ('Express', 'Local')
    for v in s: hang(n, S.B(t, v), S.B(t, v - 20), B_(3., '<', L_, a, '|', b, R_, '>'), B_(3., '<', R_, b, '|', a, L_, '>'), w=3.)
for n, u, v, l, r in (('bway_up', 365, 748, '(RW)', '(NQ)'), ('bway_down', 318, 762, '(NQ)', '(RW)')): face_at(n, u, v, 341, 3.2, ('<', l, '|', 'v', '(L)', 'Next\nstairway', '|', r, '>'), ('<', r, '|', l, '>'), to=[('v', EL)])
for n, u, v in (('bway_up', 220, 332), ('bway_down', 168, 345)): face_at(n, u, v, 161, 3.4, ('^', 'Exit', '16 St & Union Sq West', '|', '@', 'uturn'), None)
for n, marks in (('lex_down', (104, 124, 143, 178, 206, 228)), ('lex_up', (12, 34, 56, 76, 108, 133, 152))):
    a, b = (('Local', '(6)'), ('Express', '(45)')) if n == 'lex_down' else (('Express', '(45)'), ('Local', '(6)'))
    for s in marks: q = SX.put(s, (E[n][0](s) + E[n][1](s)) / 2); way = SX.smooth_way(s); hang_at(n, q[0], q[1], math.atan2(-way[0], way[1]), B_(3.2, '<', *a, '|', *b, '>'), B_(3.2, '<', *b, '|', *a, '>'), w=3.2, h=2.2)
# along the edges, where each side goes, and the station's name
def beside_track(n, x, d, angle, items, w=3.4): hang_at(n, x, d, angle, B_(w, *items), None, w=w, h=2.2)
NAME_ = ('|', '14 Street-Union Square', '|'); GOES = {('bway_down', -1): ('Downtown via\nBroadway Local', '|', '(R)', 'To Bay Ridge-95 St', '(W)', 'Whitehall St'), ('bway_down', 1): ('Downtown via\nBroadway Express', '|', '(NQ)', 'To Coney Island'), ('bway_up', 1): ('Uptown & Queens\nvia Bway Local', '|', '(R)', 'Forest Hills', '(W)', 'Astoria'), ('bway_up', -1): ('Uptown via\nBway Express', '|', '(N)', 'Astoria', '(Q)', '96 St'),
    ('lex_down', 0): ('Downtown via\nLexington Av Local', '|', '(6)', 'To Brooklyn Bridge'), ('lex_down', 1): ('Downtown via\nLex Av Express', '|', '(4)', 'Utica Av', '(5)', 'Flatbush Av'), ('lex_up', 0): ('Uptown via\nLex Av Express', '|', '(4)', 'Woodlawn', '(5)', 'Dyre Av'), ('lex_up', 1): ('Uptown via\nLexington Av Local', '|', '(6)', 'To Pelham Bay Park')}
for (n, side), items in GOES.items():
    if n in SPAN:
        p = DECK[n]; L = (SPAN[n][2] - SPAN[n][1]) * S.UNIT
        for k, d in enumerate(np.arange(14, L - 10, 27.)):
            q = p.put(side * (WB / 2 - 1.42), d); taken(q[0], q[1], .9, on=n) or beside_track(n, q[0], q[1], UPTOWN - side * math.pi / 2, NAME_ if k % 2 else items)
    else:
        for k, s in enumerate(np.arange(S.ENDS[n][0] + 11, S.ENDS[n][1] - 9, 24.)):
            q = SX.put(s, E[n][side](s) + (1.42 if side == 0 else -1.42)); way = SX.smooth_way(s); taken(q[0], q[1], .9, on=n) or any(inside(q[:2], [at(c) for c in S.SIGNAL_ROOM]) for _ in (0,)) or beside_track(n, q[0], q[1], math.atan2(-way[0], way[1]) + (math.pi / 2 if side == 0 else -math.pi / 2), NAME_ if k % 2 else items)
s_, t_ = SX.find(*at((572, 728))); q = SX.put(s_, E['lex_down'][0](s_) + 1.42); way = SX.smooth_way(s_); beside_track('lex_down', q[0], q[1], math.atan2(-way[0], way[1]) + math.pi / 2, ('red', '|', 'Stand clear of moving platform', '|'), 2.6)

# ---- over the turnstiles, for people coming in, and at the foot of every way up to the street
for k, f in S.FARE.items():
    words = ('|', '14 Street & Broadway', '(L)', '|') if k == 'lw' else ('|', 'Entry', '(456LNQRW)' if k in ('se', 'sw', 'sw_e', '15') else '(NQRWL456)', '|')
    for a, b in f['banks']:
        t = turned(a, b) + math.pi / 2; (x, d) = at(mid(a, b)); v = (-math.sin(t), math.cos(t)); t += math.pi if inside((x + v[0], d + v[1]), RING[f['rooms'][0]]) else 0
        for o in ((.27, .75) if math.dist(at(a), at(b)) > 4.4 else (.5,)): w = 2.6; x, d = at((a[0] + (b[0] - a[0]) * o, a[1] + (b[1] - a[1]) * o)); n = f['rooms'][1]; hang_at(n if inside((x, d), RING[n]) else f['rooms'][0], x, d, t, B_(w, *words), B_(w, '|', 'Exit', '|'), w=w, h=2.35)
for name, (e, me, steps) in EXITS.items():
    st = steps[0]; q = st.p.put(0, -.4); w = min(2.6, st.x1 * 2 + .7); hang_at(e['frm'], q[0], q[1], math.atan2(-st.u[0], st.u[1]), B_(w, '^', 'Exit', e['at'].replace(' & ', ' &\n')), w=w, h=2.2)
    st = steps[-1]; p = Place(STREETS['up_' + name[7:]], *st.f, e['to'], math.atan2(-st.u[0], st.u[1])); w = max(2.2, min(3.4, st.x1 * 2 + .3)); sign(p, 0, max(.2, st.ln - .1), None, B_(w, '14 Street-\nUnion Sq', '((NQRW456L))'), 0, 2.45, None, w=w)

# when the trains come
for n, spots in (('l', ((185, 858), (428, 851.9), (582, 846))), ('bway_down', (S.B(45.5, 250), S.B(45.5, 520), S.B(45.5, 755))), ('bway_up', (S.B(95.9, 240), S.B(95.9, 490), S.B(95.9, 650))), ('lex_down', ((602, 793), (513.5, 556))), ('lex_up', ((590, 650), (700, 840)))):
    for q in spots: (x, d) = at(q); a = 0. if n != 'l' else -math.pi / 2; a = UPTOWN if n in SPAN else math.atan2(-SX.smooth_way(SX.find(x, d)[0])[0], SX.smooth_way(SX.find(x, d)[0])[1]) if n in PX else a; prop(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), a), 'clock', 0, 0, n)

for n, u, v, f in (('hall', 319.3, 719.8, 161), ('north', 186, 300, 161), ('link', 418, 664, 90), ('link_e', 502, 680, 270), ('main', 612, 822, 110), ('main', 696, 838, 80)): (x, d) = at((u, v)); prop(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), -math.radians(f)), 'clock', 0, 0, n)   # and before you get to the platforms

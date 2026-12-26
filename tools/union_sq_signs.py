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
BROADWAY, LEXINGTON = board_(NQRW, 'Broadway\nExit 16 St', 'up', B_DN + B_UP), board_(LEXI, 'Lexington Av\nExit 14 St & 4 Av', 'up', X_DN + X_UP)

# stairs down from the mezzanines, and what they say to people coming up out of them
for n in ('n1', 'n2'): above(n, DOWNTOWN)
for n in ('n3', 'n4'): above(n, UPTOWN_Q)
above('m1', DOWNTOWN); above('m2', UPTOWN_Q); above('s1', DOWN_L); above('s2', UP_L); above('s3', DOWNTOWN); above('s4', UPTOWN_Q)
for n in ('x1', 'x2', 'x3', 'x4', 'x5'): above(n, LEX_DN, w=2.1 if n != 'x2' else None)
for n in ('y1', 'y2', 'y3', 'y4', 'y5'): above(n, LEX_UP_, w=2.1)
above('k1', L_DOWN); above('w3', L_DOWN); above('w1', board_(ELL, '8 Av & Brooklyn', 'down', EL), w=2.0); above('w2', board_(ELL, '8 Av & Brooklyn', 'down', EL), w=2.0)
above('b1a', L_DOWN, w=2.2); above('b2a', L_DOWN, w=2.2)
# and up from the platforms
for n in ('n1', 'n2', 'n3', 'n4'): below(n, EXIT_16)
for n in ('m1', 'm2', 's1', 's2', 's3', 's4'): below(n, EXIT_14, w=2.7)
for n in ('x1', 'x2'): below(n, EXIT_15, w=2.1)
for n in ('y1', 'y2'): below(n, EXIT_15, w=2.1)
for n in ('x3', 'x4', 'x5', 'y3', 'y4', 'y5'): below(n, board_(NQRW + ELL, 'Exit 14 St & 4 Av', 'up', B_DN + B_UP + EL), w=2.6)
below('b1c', board_(NQRW, 'Downtown &\nBrooklyn', 'up', B_DN), w=2.3); below('b2c', board_(NQRW, 'Uptown &\nQueens', 'up', B_UP), w=2.3); below('w1', EXIT_BWAY, w=2.0); below('w2', EXIT_BWAY, w=2.0); below('k3', LEXINGTON, w=2.7); below('k4', LEXINGTON, w=2.7)
hang('l', (455, 851.5), (520, 851.5), LEXINGTON, h=2.3)                     # over the escalator

# across the platforms: which side is which
LOC, EXP = (('R', 'W'), 'Local'), (('N', 'Q'), 'Express')
for n, s in (('bway_down', (225, 280, 400, 470, 560, 640, 720, 800, 850)), ('bway_up', (215, 270, 380, 450, 530, 625, 700, 768, 840))):
    t = SPAN[n][0]; up_, dn_ = (pair(*LOC, *EXP), pair(*EXP, *LOC)) if n == 'bway_down' else (pair(*EXP, *LOC), pair(*LOC, *EXP))
    for v in s: hang(n, S.B(t, v), S.B(t, v - 20), up_, dn_, w=2.4)
LOC, EXP = (('6',), 'Local'), (('4', '5'), 'Express')
for n, marks in (('lex_down', (104, 122, 150, 178, 206, 228)), ('lex_up', (12, 34, 56, 76, 108, 133, 152))):
    up_, dn_ = (pair(*LOC, *EXP), pair(*EXP, *LOC)) if n == 'lex_down' else (pair(*EXP, *LOC), pair(*LOC, *EXP))
    for s in marks: q = SX.put(s, (E[n][0](s) + E[n][1](s)) / 2); way = SX.smooth_way(s); hang_at(n, q[0], q[1], math.atan2(-way[0], way[1]), up_, dn_, w=2.4, h=2.15)
for u in (110, 150, 245, 300, 370, 432, 580, 632): hang('l', (u, 851.9), (u + 20, 852), pair(ELL, '8 Avenue', ELL, 'Brooklyn'), pair(ELL, 'Brooklyn', ELL, '8 Avenue'), w=2.4, h=2.3)
# along the L, which stairs come next
hang('l', (270, 858), (300, 858), board_(NQRW, 'Broadway', 'up', B_DN + B_UP), EXIT_BWAY, h=2.3); hang('l', (366, 846), (386, 846), board_(NQRW, 'Uptown &\nQueens', 'up', B_UP), board_(NQRW, 'Downtown &\nBrooklyn', 'up'), h=2.3)
hang('l', (418, 858), (450, 858), LEXINGTON, board_(NQRW, 'Broadway', 'up', B_DN + B_UP), h=2.3); hang('l', (610, 852), (580, 852), LEXINGTON, h=2.3)

# Broadway's mezzanine, walking south and walking north
SOUTH_ = board_(LEXI + ELL, 'Exit 14 St &\nUnion Sq', 'up', X_DN + X_UP); hang('north', (176, 305), (196, 362), SOUTH_, EXIT_16); hang('strip', (217, 420), (228, 452), SOUTH_, EXIT_16); hang('strip', (250, 520), (261, 552), SOUTH_, EXIT_16); hang('head', (292, 617), (300, 640), SOUTH_, EXIT_16, w=3.0)
hang('hall', (338, 678), (346, 700), board_(LEXI, 'Lexington Av\nExit 14 St & 4 Av', 'left', X_DN + X_UP), EXIT_16, w=3.0); hang('hall', (372, 700), (345, 712), board_(NQRW, 'Uptown &\nQueens', 'up', B_UP), w=2.6); hang('hall', (290, 733), (283, 755), board_(ELL, 'Exit 14 St & Broadway', 'up'), w=2.6)
hang('hall', (296, 700), (330, 688), LEXINGTON, w=2.8)
# the way across
hang('link', (378, 688), (400, 680), LEXINGTON, BROADWAY, w=3.0); hang('link', (425, 668), (445, 668), LEXINGTON, BROADWAY, w=3.0); hang('link_e', (468, 677), (490, 683), LEXINGTON, BROADWAY, w=3.0)
hang('link_e', (503, 688), (520, 684), board_(LEXI, 'Uptown &\nThe Bronx', 'up', X_UP), BROADWAY, w=2.8); hang('bridge_n', (533, 683), (545, 675), board_(LEXI, 'Downtown &\nBrooklyn', 'up left', X_DN), BROADWAY, w=2.8); hang('bridge_n', (575, 660), (592, 650), board_(LEXI, 'Uptown &\nThe Bronx', 'up right', X_UP), BROADWAY, w=2.8)
hang('bridge_n', (603, 643), (612, 635), EXIT_15, BROADWAY); hang('cut', (520, 708), (528, 728), board_((), 'Exit 14 St & 4 Av @\nL two levels down', 'up'), BROADWAY); hang('cut', (550, 778), (552, 800), board_(LEXI + ELL, '14 St & 4 Av', 'up', X_DN), BROADWAY)
hang('gallery_u', (614, 686), (624, 704), EXIT_4AV, EXIT_15, w=2.0); hang('gallery_u', (648, 748), (656, 762), EXIT_4AV, EXIT_15, w=2.0); hang('gallery_d', (519, 575), (523, 592), board_((), 'Exit 14 St-16 St'), w=1.8)
# 14 St & 4 Av
hang('main', (706, 838), (690, 838), board_(LEXI, 'Uptown &\nThe Bronx', 'up', X_UP), EXIT_4AV, w=2.8); hang('main', (672, 832), (650, 834), board_(LEXI, 'Downtown &\nBrooklyn', 'up', X_DN), EXIT_4AV, w=2.8); hang('main', (628, 846), (600, 846), board_(ELL + NQRW, 'Broadway', 'up', EL), EXIT_4AV, w=2.8); hang('main', (572, 838), (566, 815), board_(NQRW, 'Broadway\nExit Union Sq West', 'up', B_DN + B_UP), EXIT_4AV, w=2.8)
hang('main', (556, 846), (530, 848), board_(ELL, 'To 8 Avenue\n& Brooklyn', 'up'), LEXINGTON, w=2.4)
# the west end
hang('west_n', (281, 768), (281, 780), EXIT_BWAY, board_(NQRW, 'Broadway', 'up', B_DN + B_UP), w=2.0); hang('west_s', (279, 820), (279, 835), EXIT_BWAY, board_(NQRW, 'Broadway', 'up', B_DN + B_UP), w=2.0); hang('west', (262, 868), (262, 874), EXIT_BWAY, board_(NQRW, 'Broadway', 'right', B_DN + B_UP), w=2.4)
# over the turnstiles, for people coming in, and at the foot of every way up to the street
ENTRY = board_(NQRW + LEXI + ELL, 'Entry', None)
for k, f in S.FARE.items():
    for a, b in f['banks']:
        (x, d), t = at(mid(a, b)), turned(a, b) + math.pi / 2; v = (-math.sin(t), math.cos(t)); t += math.pi if inside((x + v[0], d + v[1]), RING[f['rooms'][0]]) else 0; n = f['rooms'][1]; hang_at(n if inside((x, d), RING[n]) else f['rooms'][0], x, d, t, ENTRY, board_((), 'Exit', 'up'), w=3.0, h=2.3)
for name, (e, me, steps) in EXITS.items():
    st = steps[0]; q = st.p.put(0, -.4); hang_at(e['frm'], q[0], q[1], math.atan2(-st.u[0], st.u[1]), board_((), 'Exit ' + e['at'].replace(' & ', ' &\n')), w=min(2.6, st.x1 * 2 + .7), h=2.2)
    st = steps[-1]; p = Place(STREETS['up_' + name[7:]], *st.f, e['to'], math.atan2(-st.u[0], st.u[1])); sign(p, 0, max(.2, st.ln - .1), None, board_(NQRW + LEXI + ELL, '14 St-Union Sq', None), 0, 2.45, None, w=max(2.2, min(3.4, st.x1 * 2 + .3)))
# when the trains come
for n, spots in (('l', ((185, 858), (428, 851.9), (582, 846))), ('bway_down', (S.B(45.5, 250), S.B(45.5, 520), S.B(45.5, 755))), ('bway_up', (S.B(95.9, 240), S.B(95.9, 490), S.B(95.9, 650))), ('lex_down', ((602, 793), (548, 676))), ('lex_up', ((590, 650), (700, 840)))):
    for q in spots: (x, d) = at(q); a = 0. if n != 'l' else -math.pi / 2; a = UPTOWN if n in SPAN else math.atan2(-SX.smooth_way(SX.find(x, d)[0])[0], SX.smooth_way(SX.find(x, d)[0])[1]) if n in PX else a; prop(Place(ROOM_PIECE[n], x, d, HIGH[n](x, d), a), 'clock', 0, 0, n)

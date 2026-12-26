# The signs at Union Sq.  Run by union_sq.py.  A board is (letters, words, arrow, side of the arrow, platforms it leads to).
b_dn, b_up, x_dn, x_up, l_pl = ('bway_down',), ('bway_up',), ('lex_down',), ('lex_up',), ('l',)
DOWN = (NQRW, 'Downtown &\nBrooklyn', 'up', 'left', b_dn); UPT = (NQRW, 'Uptown &\nQueens', 'up', 'left', b_up); LEXU = (LEXI, 'Lexington Av\nExit 14 St & 4 Av @', 'up', 'left', x_dn + x_up); BWAY = (NQRW, 'Broadway\nExit Union Sq West @', 'up', 'left', b_dn + b_up); LL = (ELL, 'To 8 Avenue\n& Brooklyn', 'down', 'left', l_pl)
# over the stairs up from the L
for p, b in ((W1, (NQRW, 'Exit 14 St\n& Broadway', 'up', 'left', None)), (B1, DOWN), (B2, UPT), (E1, (LEXI, 'Exit 14 St\n& 4 Av', 'up', 'left', x_dn + x_up)), (E2, LEXU)): sign(p, 0, -.07, b, None, 0, 2.42, 'l')
# along the L platform, both ways
for x, east, west in ((-30, UPT, DOWN), (-6, LEXU, UPT), (46, None, LEXU), (20, LEXU, BWAY), (-56, DOWN, None)): sign(P, 2.65, at(x), east, west, TOP, 2.2, 'l')
pair = lambda a, wa, b, wb: (a, wa, 'both', 'left', None, b, wb)
for x in (-72.5, -30, -9, 19, 41, 58): sign(P, 0, at(x), pair(ELL, '8 Avenue', ELL, 'Brooklyn'), pair(ELL, 'Brooklyn', ELL, '8 Avenue'), TOP, 2.2)
# the little mezzanine
sign(I, 15.8, 5.9, ((), 'Exit 14 St & Broadway', 'up', 'left', None), None, 0, 2.05, 'im', w=3.0); q = Part(low, 27.1, 4., IM, 3); sign(q, 0, 0, LEXU, None, 0, 2.05, 'im'); q = Part(low, 27.1, 0, IM, 3); sign(q, 0, 0, LL, None, 0, 2.05, 'im'); q = Part(low, 13.3, 0, IM, 1); sign(q, 0, 0, (NQRW + ELL, 'Broadway & L\none level down', 'down', 'left', b_dn + b_up + l_pl), None, 0, 2.05, 'im', w=3.2)
# Broadway platforms: up to the mezzanine, down to the L
for x, n, w in ((BX - BO, 'bway_down', 'Downtown &\nBrooklyn'), (BX + BO, 'bway_up', 'Uptown &\nQueens')):
    p = Part(bway, x, 0, PL); sign(p, 0, BD + .10, None, LL, 0, 2.36, n); s = 1 if n == 'bway_up' else -1
    for d, way in SPOTS: q = Part(bway, x, d, PL, 0 if way > 0 else 2); sign(q, 0, -.5, LEXU if d in (16., 40.) else ((), 'Exit 16 St &\nUnion Sq West @', 'up', 'left', None), None, TOP_B, 2.18, n, w=3.0)
    loc, exp = (('R', 'W'), 'Local'), (('N', 'Q'), 'Express'); up_, dn_ = (pair(*exp, *loc), pair(*loc, *exp)) if s > 0 else (pair(*loc, *exp), pair(*exp, *loc))
    for d in (44, 62, 87, 106, 140, 168, 184): sign(p, 0, d, up_, dn_, TOP_B, 2.18)
for x, n in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')):
    p = Part(bway, x, 0, PL); sign(p, 0, 118, (('R', 'W'), 'Next stairway\nExit 14 St-16 St @', 'uturn', 'left', None), ((), 'Exit 16 St &\nUnion Sq West @', 'up', 'left', None), TOP_B, 2.18, n, w=3.2)
# and at the top of those stairs
for x, b, z in ((BX - BO, (NQRW, 'Downtown & Brooklyn\nL two levels down', 'down', 'left', b_dn), 'd'), (BX + BO, (NQRW, 'Uptown & Queens\nL two levels down', 'down', 'left', b_up), 'u')):
    for i, (d, way) in enumerate(SPOTS): q = Part(mezz, x, d + 5.4 * way, MZ, 0 if way > 0 else 2); sign(q, 0, .25, None, b, CEIL, 2.20, UPS[i], w=3.4)
for x, spots, b, ups in ((xd, LEX_SPOTS['lex_down'], (LEXI, 'Downtown &\nBrooklyn', 'down', 'left', x_dn), ('bridge_s', 'bridge_n', 'bridge_n')), (xu, LEX_SPOTS['lex_up'], (LEXI, 'Uptown &\nThe Bronx', 'down', 'left', x_up), ('bridge_s', 'bridge_n', 'bridge_s'))):
    for (d, way), z in zip(spots, ups): q = Part(mezz, x, d + 5.1 * way, MX, 0 if way > 0 else 2); sign(q, 0, .1, None, b, 0, 2.3, z)
# Lexington platforms
for x, n, d0, spots, w, s in ((xd, 'lex_down', DN, LEX_SPOTS['lex_down'], 'Downtown &\nBrooklyn', -1), (xu, 'lex_up', UP, LEX_SPOTS['lex_up'], 'Uptown &\nThe Bronx', 1)):
    for d, way in spots: q = Part(lex, x, d, PX, 0 if way > 0 else 2); sign(q, 0, -.5, (NQRW + ELL, 'Exit 14 St & 4 Av', 'up', 'left', b_dn + b_up + l_pl), None, 0, 2.3, n, w=3.4)
    p = Part(lex, x, 0, PX); out, inn = ('right', 'left') if s > 0 else ('left', 'right')
    loc, exp = (('6',), 'Local'), (('4', '5'), 'Express'); up_, dn_ = (pair(*exp, *loc), pair(*loc, *exp)) if s > 0 else (pair(*loc, *exp), pair(*exp, *loc))
    for d in ((62, 84, 106) if s < 0 else (-20, -42, -64)): sign(p, 0, d, up_, dn_, TOP_X, 2.2); sign(p, s * 2.3, d + 11, ((), '!Stand clear of\nmoving platform', None, 'left', None), ((), '!Stand clear of\nmoving platform', None, 'left', None), TOP_X, 2.35)
# the mezzanine
q = Part(mezz, 0, 21, MZ, 3)
for x in (-14, 6, 26): sign(q, 0, x, LEXU, BWAY, 2.85, 2.18, 'link', w=3.8)
sign(Q, 15.8, L0 + .15, None, LL, 0, 2.05, 'link'); q = Part(mezz, 38.3, 4., MX, 3); sign(q, 0, 0, None, LL, 0, 2.05, 'corridor')
q = Part(mezz, x1 - .1, 21, MZ, 3); sign(q, 0, 0, (LEXI + ELL, 'Exit 14 St-16 St\nUnion Sq East @', 'up', 'left', x_dn + x_up), None, 0, 2.15, 'hall', w=3.6)
for d in (3.5, 35.5): q = Part(mezz, c1 - .8, d, MX, 3); sign(q, 0, 0, LEXU, None, CEIL, 2.15, 'corridor')
q = Part(mezz, c0 + .1, 21, MX, 3); sign(q, 0, 0, None, BWAY, 0, 2.15, 'corridor')
sign(QX, (c0 + c1) / 2, 14, (NQRW, 'Broadway\nExit Union Sq West @', 'up left', 'left', b_dn + b_up), (ELL, 'Exit 14 St & 4 Av', 'up', 'left', l_pl), CEIL, 2.20, 'corridor', w=3.4)
q = Part(mezz, x0 + .1, 30.2, MZ, 3); sign(q, 0, 0, None, (ELL, 'West end', 'up', 'left', None), 0, 2.06, 'hall'); q = Part(mezz, w1 + .1, 30.2, MZ, 3); sign(q, 0, 0, BWAY, None, 0, 2.02, 'west')
sign(Q, BX, 28, (NQRW, 'Downtown &\nBrooklyn', 'left', 'left', b_dn), (NQRW, 'Uptown &\nQueens', 'left', 'left', b_up), CEIL, 2.12, 'hall'); sign(Q, BX, 11.9, None, ((), 'Exit 14 St & Broadway', 'up', 'left', None), 0, 2.25); sign(Q, BX, MEZZ_N - .2, ((), 'Exit 16 St & Union Sq West @', 'up', 'left', None), None, 0, 2.25, w=3.4); sign(Q, BX, 96, ((), 'Exit 14 St-16 St\nUnion Sq West @', 'up', 'left', None), (NQRW, 'Next stairway', 'uturn', 'left', None), CEIL, 2.20, w=3.4)
# the plates that slide out to meet the curve of the train
for x, d0, side, ds in ((xd, DN, 1, tuple(range(0, 140, 15))),):   # downtown express, where the curve opens the gap
    p = Part(lex, x, 0, PX)
    for d in ds: X = side * (WL / 2 - .02); p.quad(*(((X, d, .012), (0, 2.4, 0), (1.2, 0, 0)) if side < 0 else ((X, d + 2.4, .012), (0, -2.4, 0), (-1.2, 0, 0))), 'gap', ((1, 0), (0, 1), (-1, 0)), 40)
sign(QX, 77.75, 37.8, ((), 'Exit 15 St &\nUnion Sq East', 'up', 'left', None), None, 0, 2.2, w=3.0); sign(Q, -69.5, -6.8, None, ((), 'Exit 14 St & Broadway', 'up', 'left', None), 0, 2.2, w=3.2)
sign(QX, 78.75, 1.2, None, ((), 'Exit 14 St & 4 Av @', 'up', 'left', None), 0, 2.2, w=3.2)
q = Part(mezz, x1 - .2, 26.2, MZ, 1); sign(q, 0, 0, ((), 'Transit District 4', None, 'left', None), None, 0, 2.35, w=2.6)

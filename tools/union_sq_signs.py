# The signs at Union Sq.  Run by union_sq.py.  A board is (letters, words, arrow, side of the arrow, platforms it leads to).
b_dn, b_up, x_dn, x_up, l_pl = ('bway_down',), ('bway_up',), ('lex_down',), ('lex_up',), ('l',)
DOWN = (NQRW, 'Downtown &\nBrooklyn', 'up', 'left', b_dn); UPT = (NQRW, 'Uptown &\nQueens', 'up', 'left', b_up); LEXU = (LEXI, '', 'up', 'left', x_dn + x_up); BWAY = (NQRW, '', 'up', 'left', b_dn + b_up); LL = (ELL, 'To 8 Avenue\n& Brooklyn', 'down', 'left', l_pl)
# over the stairs up from the L
for p, b in ((W1, (NQRW, 'Exit 14 St\n& Broadway', 'up', 'left', None)), (B1, DOWN), (B2, UPT), (E1, (LEXI, 'Exit 14 St\n& 4 Av', 'up', 'left', x_dn + x_up)), (E2, LEXU)): sign(p, 0, -.07, b, None, 0, 2.42, 'l')
# along the L platform, both ways
for x, east, west in ((-30, UPT, DOWN), (-6, LEXU, UPT), (46, None, LEXU), (20, LEXU, BWAY), (-56, DOWN, None)): sign(P, 2.65, at(x), east, west, 3.05, 2.2, 'l')
for x in (-52, -8, 24, 58): sign(P, -2.75, at(x), (ELL, '8 Av', 'left', 'left', None), (ELL, '8 Av', 'right', 'right', None), 3.05, 2.2); sign(P, 2.75, at(x) + 6, (ELL, 'Brooklyn', 'right', 'right', None), (ELL, 'Brooklyn', 'left', 'left', None), 3.05, 2.2)
# the little mezzanine
sign(I, 15.8, 5.9, (NQRW, '', 'up', 'left', b_dn + b_up), None, 0, 2.05, 'im'); q = Part(low, 27.1, 4., IM, 3); sign(q, 0, 0, LEXU, None, 0, 2.05, 'im'); q = Part(low, 27.1, 0, IM, 3); sign(q, 0, 0, LL, None, 0, 2.05, 'im'); q = Part(low, 13.3, 0, IM, 1); sign(q, 0, 0, LL, None, 0, 2.05, 'im')
# Broadway platforms: up to the mezzanine, down to the L
for x, n, w in ((BX - BO, 'bway_down', 'Downtown &\nBrooklyn'), (BX + BO, 'bway_up', 'Uptown &\nQueens')):
    p = Part(bway, x, 0, PL); sign(p, 0, BD + .10, None, LL, 0, 2.36, n); s = 1 if n == 'bway_up' else -1
    for d, way in SPOTS: q = Part(bway, x, d, PL, 0 if way > 0 else 2); sign(q, 0, -.5, (LEXI, '', 'up', 'left', x_dn + x_up) if d in (16., 40., 99.) else ((), 'Exit 16 St', 'up', 'left', None), None, 3.05, 2.3, n)
    for d in (28, 62, 86, 118): out, inn = ('right', 'left') if s > 0 else ('left', 'right'); sign(p, s * 2., d, (('R', 'W'), w, out, out, None), (('R', 'W'), w, inn, inn, None), 3.05, 2.2); sign(p, -s * 2., d + 5, (('N', 'Q'), w, inn, inn, None), (('N', 'Q'), w, out, out, None), 3.05, 2.2)
# and at the top of those stairs
for x, b, z in ((BX - BO, (NQRW, 'Downtown &\nBrooklyn', 'down', 'left', b_dn), 'd'), (BX + BO, (NQRW, 'Uptown &\nQueens', 'down', 'left', b_up), 'u')):
    for i, (d, way) in enumerate(SPOTS): q = Part(mezz, x, d + 7.2 * way, MZ, 0 if way > 0 else 2); sign(q, 0, .25, None, b, CEIL, 2.12, UPS[i])
for x, spots, b, ups in ((xd, ((13.2, -1), (25.8, 1), (45.2, -1)), (LEXI, 'Downtown &\nBrooklyn', 'down', 'left', x_dn), ('bridge_s', 'bridge_n', 'bridge_n')), (xu, ((13.2, -1), (25.8, 1), (-6.2, 1)), (LEXI, 'Uptown &\nThe Bronx', 'down', 'left', x_up), ('bridge_s', 'bridge_n', 'bridge_s'))):
    for (d, way), z in zip(spots, ups): q = Part(mezz, x, d + 7.2 * way, MZ, 0 if way > 0 else 2); sign(q, 0, .1, None, b, 0, 2.3, z)
# Lexington platforms
for x, n, d0, spots, w, s in ((xd, 'lex_down', DN, ((13.2, -1), (25.8, 1), (45.2, -1)), 'Downtown &\nBrooklyn', -1), (xu, 'lex_up', UP, ((13.2, -1), (25.8, 1), (-6.2, 1)), 'Uptown &\nThe Bronx', 1)):
    for d, way in spots: q = Part(lex, x, d, PL, 0 if way > 0 else 2); sign(q, 0, -.5, (NQRW + ELL, 'Exit', 'up', 'left', b_dn + b_up + l_pl), None, 0, 2.3, n)
    p = Part(lex, x, 0, PL); out, inn = ('right', 'left') if s > 0 else ('left', 'right')
    for d in ((62, 84, 106) if s < 0 else (-20, -42, -64)): sign(p, s * 2., d, (('6',), w, out, out, None), (('6',), w, inn, inn, None), 3.05, 2.2); sign(p, -s * 2., d + 5, (('4', '5'), w, inn, inn, None), (('4', '5'), w, out, out, None), 3.05, 2.2); sign(p, s * 2.3, d + 11, ((), '!Stand clear of\nmoving platform', None, 'left', None), ((), '!Stand clear of\nmoving platform', None, 'left', None), 3.05, 2.35)
# the mezzanine
q = Part(mezz, 0, 21, MZ, 3)
for x in (-14, 6, 26): sign(q, -2.2, x, LEXU, BWAY, 2.6, 2.05, 'link')
sign(Q, 15.8, 17.1, None, LL, 0, 2.05, 'link'); q = Part(mezz, 38.3, 4., MZ, 3); sign(q, 0, 0, None, LL, 0, 2.05, 'corridor')
q = Part(mezz, x1 - .1, 21, MZ, 3); sign(q, 0, 0, (LEXI + ELL, '', 'up', 'left', x_dn + x_up), None, 0, 2.15, 'hall')
for d in (3.5, 35.5): q = Part(mezz, c1 - .8, d, MZ, 3); sign(q, 0, 0, LEXU, None, CEIL, 2.15, 'corridor')
q = Part(mezz, c0 + .1, 21, MZ, 3); sign(q, 0, 0, None, BWAY, 0, 2.15, 'corridor')
sign(Q, (c0 + c1) / 2, 14, (NQRW, '', 'up left', 'left', b_dn + b_up), (ELL, 'Exit 14 St & 4 Av', 'up', 'left', l_pl), CEIL, 2.12, 'corridor')
q = Part(mezz, x0 + .1, 30.2, MZ, 3); sign(q, 0, 0, None, (ELL, 'West end', 'up', 'left', None), 0, 2.06, 'hall'); q = Part(mezz, w1 + .1, 30.2, MZ, 3); sign(q, 0, 0, BWAY, None, 0, 2.02, 'west')
sign(Q, BX, 28, (NQRW, 'Downtown &\nBrooklyn', 'left', 'left', b_dn), (NQRW, 'Uptown &\nQueens', 'left', 'left', b_up), CEIL, 2.12, 'hall'); sign(Q, BX, 11.9, None, ((), 'Exit 14 St & Broadway', 'up', 'left', None), 0, 2.25); sign(Q, BX, 152.1, ((), 'Exit 16 St', 'up', 'left', None), None, 0, 2.25); sign(Q, BX, 66.1, ((), 'Exit 16 St', 'up', 'left', None), None, 0, 2.25)
# the plates that slide out to meet the curve of the train
for x, d0, side, ds in ((xd, DN, -1, (58, 77, 96, 115)), (xu, UP, 1, (-22, -41, -60, -79))):
    p = Part(lex, x, 0, PL)
    for d in ds: X = side * (WL / 2 - .02); p.quad(*(((X, d, .012), (0, 2.4, 0), (1.2, 0, 0)) if side < 0 else ((X, d + 2.4, .012), (0, -2.4, 0), (-1.2, 0, 0))), 'gap', ((1, 0), (0, 1), (-1, 0)), 40)

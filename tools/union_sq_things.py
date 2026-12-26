# What stands around at Union Sq.  Run by union_sq.py.
BIN, HELP, BAGS, BENCH, KIOSK, PILLAR = (.62, .62), (.46, .32), (1.6, 1.0), (1.30, 2.44), (.80, .30), (.90, .30)
def furnish(p, zone, benches, clocks, bins, help_at, edges, bags=()):
    """Along the middle of an island platform.  edges are where the conductors' boards hang."""
    for d in benches:
        prop(p, 'bench', 0, d + 1.2, zone, 0, BENCH)
        for s in (-1, 1):   # room for eight, back to back
            for e in (.3, .9, 1.5, 2.1): q, f = p.o + p.spin((s * .10, d + e, 0)), p.spin((s, 0, 0)); PLAN.spot(f'stool {zone} @ {f[0]:.0f} {f[1]:.0f}', zone, q[0], q[1])
    for d in clocks: prop(p, 'clock', 0, d, zone)
    for d in bins: prop(p, 'bin', 0, d, zone, 0, BIN)
    for d in help_at: prop(p, 'help', 0, d, zone, 0, HELP)
    for x, d in edges: prop(p, 'zebra', x, d, zone)
    for d in bags: prop(p, 'bags', 0, d, zone, 0, BAGS)
furnish(P, 'l', [at(d) for d in (-74, -29, -11, 42, 60)], [at(d) for d in (-69, -26, -3, 50, 66)], [at(d) for d in (-71, -13.5, 45.6)], [at(-1), at(56)], ((-3., at(2)), (3., at(2))))
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')): furnish(Part(bway, x, 0, PL), z, (60, 88, 108, 164, 178), (29, 84, 116, 142, 172), (64, 92.5, 112, 168, 184), (70, 119, 176), ((-2.2, BD + LEN_B / 2), (2.2, BD + LEN_B / 2)))
furnish(Part(lex, xd, 0, PX), 'lex_down', (-16, 54, 70, 88, 104, 122), (-8, 57.5, 79, 100, 127), (-4, 74, 108, 134), (64,), ((-2.8, DN + LEN_X / 2), (2.8, DN + LEN_X / 2)))
furnish(Part(lex, xu, 0, PX), 'lex_up', (-88, -72, -54, -36, -20, 50), (-80, -66, -47, -26, 54), (-84, -50, -32, 58), (-61,), ((-2.8, UP + LEN_X / 2), (2.8, UP + LEN_X / 2)))
# elevators. Broadway gets one on each island and the same shaft up in the mezzanine, and
# the L one stands by the escalator landing, where the little mezzanine is over it.
ELEV_B = 74.25
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')):
    prop(Part(bway, x, 0, PL), 'elevator_bway', 0, ELEV_B, z, 0, (3.1, 2.5)); prop(Q, 'elevator', x, ELEV_B, 'gallery', 0, (3.1, 2.5))
    prop(Part(bway, x, 0, PL), 'boarding', 0, ELEV_B - 4.2, z)
prop(P, 'elevator', 0, at(74.5), 'l', 0, (3.1, 2.5)); prop(P, 'boarding', 0, at(16.5), 'l'); prop(P, 'boarding', 0, at(69), 'l')
# the mezzanine
zone_d = lambda d: 'hall' if d < 66 else 'gallery' if d < 134 else 'north'
prop(Q, 'newsstand', x0 + 1.05, 44, 'hall', 90, (2.8, 1.8))
prop(Q, 'hoarding', wall_x(93) - .95, 93, 'gallery', 270, (1.0, 3.7)); prop(Q, 'storefront', wall_x(144) - .02, 144, 'north', 270)
prop(Q, 'help', x1 - .25, 58, 'hall', 270, HELP); prop(Q, 'help', 2 * BX - wall_x(138) + .25, 138, 'north', 90, HELP); prop(Q, 'help', wall_x(82) - .25, 82, 'gallery', 270, HELP)
for x, d, z in ((x1 - .5, 62, 'hall'), (x0 + .5, 60, 'hall'), (2 * BX - wall_x(97) + .5, 97, 'gallery'), (wall_x(122) - .5, 122, 'gallery'), (2 * BX - wall_x(150) + .5, 150, 'north')): prop(Q, 'bin', x, d, z, 0, BIN)
prop(Q, 'bin', 20.2, L1 - .5, 'link', 0, BIN, LINK_Z(20.2)); prop(QX, 'bin', c0 + .5, -4.6, 'corridor', 0, BIN); prop(QX, 'bin', c0 + .5, 41, 'corridor', 0, BIN)
prop(I, 'bin', X0 + .5, -5.4, 'im', 0, BIN); prop(I, 'help', X1 - .25, -4.5, 'im', 270, HELP)
prop(I, 'red_recess', 24.5, D1 - .02, 'im', 0); prop(I, 'door_a', 15., D0 + .02, 'im', 180); prop(I, 'bench', 20.2, -5.2, 'im', 90, BENCH); prop(I, 'clock', 20.2, 0, 'l')
for x, d in ((BX - 3.6, 61.5), (BX + 3.6, 75.), (BX - 3.6, 88.5), (BX + 3.6, 111.), (BX - 3.6, 133.5), (BX + 3.6, 147.)): prop(Q, 'column_wrap', x, d, zone_d(d))
# shuttered shops by the Lexington stairs, and glass ones further north
for d in (9.5, 13.2): prop(QX, 'shutter', c0 + .02, d, 'corridor', 90)
prop(QX, 'storefront', c0 + .02, 40.5, 'corridor', 90)
# Framing Union Square: six old wall pieces in red frames along the west corridor, eagles and all
for a, b in ((-6.5, -1.5), (6.5, 11.5), (12.5, 17.), (25., 30.), (31., 36.), (37., 42.)):
    old_wall(QX, (c0, a), (c0, b), z=1.66, tall=.78)
for d in (9., 27.5, 39.5): prop(QX, 'eagle', c0 + .02, d, 'corridor', 90)
for a, b in ((58.2, 61.4), (15, 18.2)): old_wall(Q, (x0, a), (x0, b), z=1.66, tall=.78)
for x in (-6, 10, 26): tablet(Q, (x, L0 + .01), (-1, 0), 3, 1.25)
for d in (20, 60, 100, 140): tablet(Q, (wall_x(d) - .01, d), (0, -1), 3, 1.55)
for d in (50, 82, 112, 152): tablet(Q, (2 * BX - wall_x(d) + .01, d), (0, 1), 3, 1.55)
framed(Q, (x0, 53), (x0, 54.6), 'map', .75, 1.6); framed(Q, (wall_x(140), 140.6), (wall_x(140), 139), 'map', .75, 1.6)
for i, d in enumerate((105, 112.5, 130)): framed(Q, (wall_x(d), d + .52), (wall_x(d), d - .53), f'poster_{i}')
for p, s in ((OUT_SW, 5.), (OUT_N, 5.), (OUT_SE, 6.), (OUT_LW, 4.5), (OUT_15, 4.), (OUT_ZK, 4.5), (OUT_PK, 4.), (OUT_PW, 4.)):
    for d in (7.3, 8.5): prop(p, 'machine', s - .33, d, {id(OUT_SW): 'out_sw', id(OUT_N): 'out_n', id(OUT_SE): 'out_se', id(OUT_LW): 'out_lw', id(OUT_15): 'out_15', id(OUT_ZK): 'out_zk', id(OUT_PK): 'out_pk', id(OUT_PW): 'out_pw'}[id(p)], 270, (.96, .62))
# lit screens on the walls, and the ones that stand on the platforms. The corridor west is
# a row of the wide ones, all the same campaign, the way it is in the footage.
def ads(p, x, d, zone, turn, order=(0, 1, 2)):
    for i, k in enumerate(order): q = i * 1.18; prop(p, f'ad_{k}', x + (q if turn in (0, 180) else 0), d + (0 if turn in (0, 180) else q), zone, turn)
ads(Q, x0 + .02, 46.8, 'hall', 90); ads(Q, x1 - .02, 34, 'hall', 270, (1, 2, 0)); ads(Q, x1 - .02, 50, 'hall', 270, (2, 0))
ads(Q, 2 * BX - wall_x(68) + .02, 68, 'gallery', 90); ads(Q, 2 * BX - wall_x(136) + .02, 136, 'north', 90, (0, 2, 1)); ads(I, 22.4, D0 + .02, 'im', 180, (2, 0))
for x in np.arange(-12, 35, 5.5): prop(Q, 'ad_wide_0', x, L1 - .02, 'link', 0, h=LINK_Z(x))
for d in (78, 104, 124, 150): prop(Q, 'ad_wide_0' if d % 3 else 'ad_wide_1', wall_x(d) - .02, d, zone_d(d), 270)
for d in (86, 112, 144): prop(Q, 'ad_wide_1' if d == 112 else 'ad_wide_0', 2 * BX - wall_x(d) + .02, d, zone_d(d), 90)
prop(Q, 'ad_wide_1', -52, 31.98, 'west', 0); prop(Q, 'ad_wide_0', w0 + .02, 14, 'west', 90)
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')): [prop(Part(bway, x, 0, PL), 'kiosk', 0, d, z, 0, KIOSK) for d in (98, 140, 182)]
for d in (-31.6, 53): prop(P, 'pillar', 0, at(d), 'l', 0, PILLAR)
for x, z, d in ((xd, 'lex_down', 66), (xu, 'lex_up', -58)): prop(Part(lex, x, 0, PX), 'kiosk', 0, d, z, 0, KIOSK)
for d in (-76, -43.4, -12.8, 2, 54, 62, 72): prop(P, 'fan', 0, at(d), 'l')
# thirty-two fans over the Lexington platforms, sixteen to an island
for x, z, d0 in ((xd, 'lex_down', DN), (xu, 'lex_up', UP)): [prop(Part(lex, x, 0, PX), 'fan', 0, d0 + 6 + i * 9.8, z) for i in range(16)]
# small hardware: cameras, doors, cabinets, drains and the signs at the ends
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')):
    p = Part(bway, x, 0, PL)
    for d in (24, 66, 104, 144, 184): prop(p, 'cctv', 1.7, d, z, h=TOP_B - .56)
    for d, t in ((8.5, 0), (191., 0)): prop(p, 'do_not_enter', -1.8, d, z, t, (.3, .3))
    prop(p, 'door_a', -1.6, BD + .02, z, 180); prop(p, 'door_b', 1.6, BD + LEN_B - .02, z, 0); prop(p, 'emergency', 1.9, BD + .02, z, 180)
    for d in (36, 96, 160): prop(p, 'drain', 1.2, d, z); prop(p, 'cover', -1.2, d + 18, z)
for x, z, d0 in ((xd, 'lex_down', DN), (xu, 'lex_up', UP)):
    p = Part(lex, x, 0, PX)
    for i in range(5): prop(p, 'cctv', 2.2, d0 + 18 + i * 34, z, h=TOP_X - .56)
    for i in range(4): prop(p, 'cabinet', 3.3, d0 + 30 + i * 36, z, 0); prop(p, 'cabinet', -3.3, d0 + 48 + i * 36, z, 180)
    for d in (d0 + 3, d0 + LEN_X - 3): prop(p, 'do_not_enter', -2.2, d, z, 0, (.3, .3))
    prop(p, 'door_a', -2.0, d0 + .02, z, 180); prop(p, 'emergency', 2.2, d0 + LEN_X - .02, z, 0)
for d in (-66, -36, -6, 38, 68): prop(P, 'cctv', 2.6, at(d), 'l', h=TOP - .56)
for d in (-76, 76): prop(P, 'do_not_enter', -2.4, at(d), 'l', 0, (.3, .3)); prop(P, 'emergency', 2.8, at(d + (2 if d < 0 else -2)), 'l', 90)
for x, d, t, z in ((x0 + .02, 36, 90, 'hall'), (wall_x(68) - .02, 68, 270, 'gallery'), (2 * BX - wall_x(124) + .02, 124, 90, 'gallery'), (wall_x(154) - .02, 154, 270, 'north')):
    prop(Q, 'door_a' if d % 2 else 'door_b', x, d, z, t)
prop(QX, 'shutter', -73.98, 2, 'west', 90); prop(Q, 'door_a', -73.98, -4.5, 'west', 90); prop(Q, 'help', -64.45, -5, 'west', 270, HELP); prop(Q, 'bin', -65, 7.5, 'west', 0, BIN); prop(Q, 'red_recess', -66, 8.98, 'west', 0)
ads(Q, w1 - .02, 3.5, 'west', 270, (1, 0))
for d in (18, 27): prop(Q, 'red_recess', w0 + .02, d, 'west', 90)
for x in (-58, -44): prop(Q, 'red_recess', x, 31.98, 'west', 0)
prop(QX, 'door_b', c0 + .02, -4, 'corridor', 90); prop(Q, 'door_b', w1 - .02, 8, 'west', 270); prop(QX, 'red_recess', c0 + .02, 33.5, 'corridor', 90)
for x, d, z in ((BX, 24, 'hall'), (BX - 5, 58, 'hall'), (BX + 5, 96, 'gallery'), (BX, 130, 'gallery'), (BX - 5, 150, 'north'), (4, 21, 'link')):
    prop(Q, 'cctv', x, d, z, h=CEIL - .56 + (LINK_Z(x) if z == 'link' else 0)); prop(Q, 'drain', x + 1.5, d + 3, z, h=LINK_Z(x + 1.5) if z == 'link' else 0); prop(Q, 'cover', x - 1.5, d - 4, z, h=LINK_Z(x - 1.5) if z == 'link' else 0)
prop(QX, 'cctv', 40, 20, 'corridor', h=CEIL - .56); prop(QX, 'drain', 40.5, 16, 'corridor'); prop(QX, 'cover', 39.5, 30, 'corridor')
prop(QX, 'elevator', 81.0, 3.5, 'bridge_s', 270, (3.1, 2.5)); prop(QX, 'boarding', 76, 3.5, 'bridge_s', 90)
for d in (24.5, 27.8): prop(Q, 'storefront', x1 - .02, d, 'hall', 270)
prop(Q, 'bench', x1 - 1.2, 30.5, 'hall', 0, BENCH)
for d in (18, 38, 58, 78, 98, 122, 146):
    framed(Q, (2 * BX - wall_x(d), d), (2 * BX - wall_x(d), d + 1.1), 'poster_2', .85, 1.25)
    framed(Q, (wall_x(d + 6), d + 7.1), (wall_x(d + 6), d + 6), 'map', .8, 1.35)
for d in (28, 72, 108, 138): prop(Q, 'bags', wall_x(d) - .8, d, zone_d(d), 90, BAGS)
for d in (52, 92, 128): prop(Q, 'wet_floor', BX + 2, d, zone_d(d))
# the green mezzanine is busy even without people: paper on the walls, bins at the
# columns, benches and totems between the stair wells
for d in np.arange(20., 150, 9.):
    for x, u in ((2 * BX - wall_x(d) + .015, (0, 1)), (wall_x(d + 4) - .015, (0, -1))):
        y = d if u[1] > 0 else d + 4; Q.quad((x, y, 1.25), (0, u[1] * .32, 0), (0, 0, .44), 'notice', ((int(d / 9) % 4 / 4, 1), (.25, 0), (0, -1)), 40)
        Q.quad((x, y + u[1] * .42, 1.32), (0, u[1] * .26, 0), (0, 0, .36), 'notice', (((int(d / 9) + 2) % 4 / 4, 1), (.25, 0), (0, -1)), 40)
for d in (25.5, 43.5, 70.5, 88.5, 106.5, 124.5, 142.5):
    prop(Q, 'bin', BX - 3.6 + .45, d, zone_d(d), 0, BIN); prop(Q, 'bin', BX + 3.6 - .45, d + 9, zone_d(d + 9), 0, BIN)
for d in (34, 64, 98, 128, 152): prop(Q, 'bench', 2 * BX - wall_x(d) + 1.0, d, zone_d(d), 0, BENCH)
for d in (52, 84, 116, 146): prop(Q, 'kiosk', wall_x(d) - .8, d, zone_d(d), 180, KIOSK)
for d in (22, 56, 90, 120, 148): framed(Q, (wall_x(d), d + .8), (wall_x(d), d - .8), 'map', .75, 1.6)
# platform density: another bench, bin and totem in the long empty stretches
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')):
    p = Part(bway, x, 0, PL)
    for d in (34, 122): prop(p, 'bench', 0, d, z, 0, BENCH)
    for d in (48, 132, 190): prop(p, 'bin', .8, d, z, 0, BIN)
    for d in (80, 158): prop(p, 'kiosk', 0, d, z, 0, KIOSK)
for d in (-58, 24, 68): prop(P, 'bench', 0, at(d), 'l', 0, BENCH)
for d in (-44, 34, 76): prop(P, 'bin', .8, at(d), 'l', 0, BIN)

for d in (-70, -52, -20, 12, 30, 58): prop(P, 'bin', -1.2, at(d), 'l', 0, BIN)
for d in (-62, 20): prop(P, 'pillar', 0, at(d), 'l', 0, PILLAR)

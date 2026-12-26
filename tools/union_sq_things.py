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
furnish(P, 'l', [at(d) for d in (-74, -29, -11, 17, 42, 60)], [at(d) for d in (-69, -26, -3, 23, 50, 66)], [at(d) for d in (-71, -13.5, 20.8, 45.6)], [at(-1), at(56)], ((-3., at(2)), (3., at(2))), [at(76)])
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')): furnish(Part(bway, x, 0, PL), z, (60, 76, 108, 124), (29, 72, 79, 116), (64, 80.5, 112, 156), (70, 119), ((-2.5, BD + 78.75), (2.5, BD + 78.75)), (158,))
furnish(Part(lex, xd, 0, PL), 'lex_down', (-16, 54, 70, 88, 104, 122), (-8, 57.5, 79, 100, 127), (-4, 74, 108, 134), (64,), ((-2.8, DN + 78.75), (2.8, DN + 78.75)), (-17.5 + 153,)); furnish(Part(lex, xu, 0, PL), 'lex_up', (-88, -72, -54, -36, -20, 44), (-80, -66, -47, -26, 41), (-84, -50, -32, 48), (-61,), ((-2.8, UP + 78.75), (2.8, UP + 78.75)), (58,))
# the mezzanine
prop(Q, 'newsstand', x0 + 1.05, 44, 'hall', 90, (2.8, 1.8)); prop(Q, 'booth', x0 + 2.2, 13., 'hall', 180, (2.6, 1.7)); prop(Q, 'plywood', x1 - .85, 93, 'gallery', 270, (2.4, .9)); prop(Q, 'plywood', x1 - .85, 144, 'north', 270, (2.4, .9)); prop(Q, 'help', x1 - .25, 58, 'hall', 270, HELP); prop(Q, 'help', x0 + .25, 138, 'north', 90, HELP)
for x, d, z in ((x1 - .5, 62, 'hall'), (x0 + .5, 60, 'hall'), (x0 + .5, 97, 'gallery'), (20.2, 24.5, 'link'), (c0 + .5, -4.6, 'corridor'), (c0 + .5, 41, 'corridor')): prop(Q, 'bin', x, d, z, 0, BIN)
prop(Q, 'cage', x1 - .04, 13.1, 'hall', 270); prop(Q, 'cage', x0 + .04, 150.6, 'north', 90); prop(I, 'cage', 25.6, D1 - .04, 'im', 0)
prop(Q, 'bags', c0 + 1.1, 43, 'corridor', 0, BAGS); prop(Q, 'wet_floor', -6, 22.6, 'link', 20, (.4, .4)); prop(Q, 'wet_floor', BX + 1.2, 108, 'gallery', 340, (.4, .4)); prop(Q, 'barrier', x0 + 2.0, 64.6, 'hall', 0, (2.4, .4))
prop(I, 'bin', X0 + .5, -5.4, 'im', 0, BIN)
for d in (118, 126): old_wall(Q, (n0, d - 1.4), (n0, d + 1.4)); old_wall(Q, (n1, d + 4.4), (n1, d + 1.6))
for d in (72, 80): old_wall(Q, (n0, d - 1.4), (n0, d + 1.4))
for a, b in ((58.2, 61.4), (15, 18.2)): old_wall(Q, (x0, a), (x0, b))
old_wall(Q, (c0, 34.5), (c0, 38.2))
for x in (-12, 4, 30): tablet(Q, (x, 24.99), (1, 0), 3, 1.25)
for x in (-6, 10, 26): tablet(Q, (x, 17.01), (-1, 0), 3, 1.25)
for d in (20, 60): tablet(Q, (x1 - .01, d), (0, -1), 3, 1.25)
for d in (50, 64): tablet(Q, (x0 + .01, d), (0, 1), 3, 1.25)
for i, d in enumerate((105, 112.5, 130)): framed(Q, (n1, d + .52), (n1, d - .53), f'poster_{i}')
for i, d in enumerate((69, 76)): framed(Q, (n1, d + .52), (n1, d - .53), f'poster_{(i + 1) % 3}')
framed(Q, (x0, 53), (x0, 54.6), 'map', .75, 1.6); framed(Q, (x1, 140.6), (x1, 139), 'map', .75, 1.6)
for p, s in ((OUT_SW, 3.5), (OUT_N, 3.5), (OUT_SE, (c1 - c0) / 2)):
    for d in ((6.7, 7.9) if s == 3.5 else (8.6,)): prop(p, 'machine', s - .33, d, {id(OUT_SW): 'out_sw', id(OUT_N): 'out_n', id(OUT_SE): 'out_se'}[id(p)], 270, (.96, .62))
# lit screens on the walls, and the ones that stand on the platforms
def ads(p, x, d, zone, turn, order=(0, 1, 2)):
    for i, k in enumerate(order): q = i * 1.18; prop(p, f'ad_{k}', x + (q if turn in (0, 180) else 0), d + (0 if turn in (0, 180) else q), zone, turn)
ads(Q, x0 + .02, 46.8, 'hall', 90); ads(Q, x1 - .02, 34, 'hall', 270, (1, 2, 0)); ads(Q, x1 - .02, 50, 'hall', 270, (2, 0)); ads(Q, x0 + .02, 88, 'gallery', 90, (0, 2)); ads(Q, 20, 24.98, 'link', 0, (1, 0, 2)); ads(Q, 0, 17.02, 'link', 180, (2, 1)); ads(Q, c0 + .02, -3.6, 'corridor', 90, (1, 0)); ads(Q, c0 + .02, 38.9, 'corridor', 90, (0, 1)); ads(I, 22.4, D0 + .02, 'im', 180, (2, 0))
for x, z in ((BX - BO, 'bway_down'), (BX + BO, 'bway_up')): [prop(Part(bway, x, 0, PL), 'kiosk', 0, d, z, 0, KIOSK) for d in (68, 103, 129.5)]
for d in (-36.5, 53): prop(P, 'pillar', 0, at(d) if d > 0 else at(-31.6), 'l', 0, PILLAR)
for x, z, d in ((xd, 'lex_down', 66), (xu, 'lex_up', -58)): prop(Part(lex, x, 0, PL), 'kiosk', 0, d, z, 0, KIOSK)
for d in (-76, -43.4, -12.8, 2, 15.4, 54, 62, 72): prop(P, 'fan', 0, at(d), 'l')
for x, z, ds in ((xd, 'lex_down', (70, 92.5, 113)), (xu, 'lex_up', (-74, -56, -34))): [prop(Part(lex, x, 0, PL), 'fan', 0, d, z) for d in ds]

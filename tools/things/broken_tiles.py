# A few floor tiles are up, inside cones and tape, and the hole has been that way a while.
def build(m):
    # the hole: dark screed, broken edges, tiles stacked beside it
    m.top(.007, -.62, .62, -.44, .44, 'decal_broken_tiles', (0, 0, 1, 1))
    rng = np.random.default_rng(6)
    for i in range(7):       # whole tiles lifted and stacked, adhesive still on them
        yaw = rng.uniform(-.12, .12); c, s = math.cos(yaw), math.sin(yaw); x, d = .86 + rng.uniform(-.02, .02), .18 + rng.uniform(-.02, .02)
        slab(m, V3((x - .15 * c + .15 * s, d - .15 * s - .15 * c, i * .016)), (.30 * c, .30 * s, 0), (0, 0, .014), (-.30 * s, .30 * c, 0),
             'flat_broken_tiles', r=(.5, .5, 1, 1), faces={'t': (0, 0, .5, .5) if i % 3 else (.5, 0, 1, .5)})
    for i in range(9):       # shards in and round the hole
        x, d = rng.uniform(-.55, .7), rng.uniform(-.5, .5); yaw = rng.random() * 3
        slab(m, V3((x, d, .008 + rng.random() * .01)), (.13 * math.cos(yaw), .13 * math.sin(yaw), .012), (0, 0, .010), (-.09 * math.sin(yaw), .09 * math.cos(yaw), 0),
             'flat_broken_tiles', r=(.5, .5, 1, 1), faces={'t': (0, 0, .5, .5)})
    rod(m, (-.3, .1, .03), (.05, -.05, .05), .011, 'wood', 7)       # the chisel somebody left
    rod(m, (.05, -.05, .05), (.20, -.11, .035), .008, 'brushed', 6, r2=.014)
    # cones: squashed, dirty, one on its side
    def cone(x, d, fallen=False):
        if fallen:
            for a, b, r, mat in (((x, d, .09), (x + .18, d + .05, .075), .085, 'flat_broken_tiles'), ((x + .18, d + .05, .075), (x + .30, d + .08, .06), .055, 'cream'), ((x + .30, d + .08, .06), (x + .46, d + .12, .045), .032, 'flat_broken_tiles')):
                rod(m, a, b, r, mat, 14, rr=(0, .5, .5, 1), r2=r * .66)
            m.box(x - .02, x + .02, d - .15, d + .15, 0, .30, 'flat_broken_tiles', r=(0, .5, .5, 1)); return
        m.box(x - .16, x + .16, d - .16, d + .16, 0, .028, 'flat_broken_tiles', r=(0, .5, .5, 1))
        tube(m, (x, d, .02), 'h', .105, .17, 'flat_broken_tiles', 16, rr=(0, .5, .5, 1), r2=.072)
        tube(m, (x, d, .19), 'h', .072, .11, 'cream', 16, r2=.054)
        tube(m, (x, d, .30), 'h', .054, .17, 'flat_broken_tiles', 16, rr=(0, .5, .5, 1), r2=.026)
        tube(m, (x, d, .47), 'h', .026, .035, 'flat_broken_tiles', 12, rr=(0, .5, .5, 1))
    spots = [(-.95, -.62), (.15, -.72), (1.12, -.55), (1.18, .42), (-.95, .55)]
    for x, d in spots: cone(x, d)
    cone(-.25, .78, True)
    # tape strung cone to cone, sagging, twisted where it wants to be
    ring = spots + [spots[0]]
    for j, (a, b) in enumerate(zip(ring, ring[1:])):
        if j == 3: continue          # the gap they step through
        for i in range(12):
            t0, t1 = i / 12, (i + 1) / 12
            def at(t, h): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, h - .10 * math.sin(math.pi * t) + .012 * math.sin(t * 22))
            pts = [at(t0, .42), at(t1, .42), at(t1, .495), at(t0, .495)]
            u0, u1 = .5 + (t0 * 4 % 1) * .5, .5 + (t0 * 4 % 1 + 1 / 3) * .5
            m.poly(pts, 'flat_broken_tiles', [(u0, .25), (u1, .25), (u1, 0), (u0, 0)])
            m.poly(pts[::-1], 'flat_broken_tiles', [(u0, .25), (u1, .25), (u1, 0), (u0, 0)][::-1])
def paint():
    rng = np.random.default_rng(23)
    hole = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); q = ImageDraw.Draw(hole)
    q.rectangle((18, 14, 494, 242), fill=(86, 80, 72, 255))
    for i in range(2600):
        x, y = 18 + rng.random() * 476, 14 + rng.random() * 228; s = rng.random() * 5 + 1
        q.rectangle((x, y, x + s, y + s * .7), fill=(70 + rng.integers(0, 50), 64 + rng.integers(0, 44), 56 + rng.integers(0, 36), 255))
    for x in range(18, 500, 79): q.line((x, 14, x, 242), fill=(58, 54, 48, 255), width=4)   # where the tiles were
    for y in (14, 90, 166, 242): q.line((18, y, 494, y), fill=(58, 54, 48, 255), width=4)
    for i in range(120):       # trowel ridges of old adhesive
        x, y = 30 + rng.random() * 440, 24 + rng.random() * 210; q.arc((x, y, x + 54, y + 30), 0, 180, fill=(112, 104, 92, 220), width=4)
    q.rectangle((0, 0, 512, 14), fill=(0, 0, 0, 0))
    pic = Image.new('RGB', (512, 512), (206, 200, 190)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 256), fill=(214, 208, 198))
    for i in range(3000):
        x, y = rng.random() * 256, rng.random() * 256; q.rectangle((x, y, x + 2, y + 2), fill=(180 + rng.integers(0, 50), 174 + rng.integers(0, 44), 160 + rng.integers(0, 40)))
    q.rectangle((256, 0, 512, 128), fill=(240, 196, 30)); q.text((384, 44), 'CAUTION', font=font(42), fill=(28, 28, 30), anchor='ma')
    q.rectangle((256, 128, 512, 256), fill=(148, 138, 124))
    for i in range(90): x, y = 256 + rng.random() * 220, 128 + rng.random() * 110; q.arc((x, y, x + 46, y + 26), 0, 180, fill=(122, 112, 98), width=5)
    q.rectangle((0, 256, 256, 512), fill=(214, 96, 34))
    for i in range(240):
        x, y = rng.random() * 256, 256 + rng.random() ** .6 * 256; q.line((x, y, x + rng.normal(0, 24), y + rng.normal(0, 5)), fill=(120, 86, 66) if rng.random() < .7 else (238, 132, 62), width=3)
    q.rectangle((256, 256, 512, 512), fill=(176, 168, 156))
    a = np.asarray(pic, 'f4') / 255; a *= (.86 + .14 * noise(512, 512, [(80, 1), (10, .4)], 9))[..., None]
    return {'decal_broken_tiles': hole, 'flat_broken_tiles': a}

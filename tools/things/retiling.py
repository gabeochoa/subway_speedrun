# A fold-up barrier in front of a wall being retiled, with the new tiles stacked behind it.
def build(m):
    # the bare stretch: backing, adhesive, a few new tiles already up and not yet grouted
    m.front(-.012, -1.35, 1.35, .06, 2.05, 'flat_retiling', (0, 0, .625, 1), -1)
    rng = np.random.default_rng(137)
    for r in range(7):
        for i in range(10):
            if r * 10 + i > 34 and not (r == 3 and i < 3): continue
            x = -1.28 + i * .155 + (r % 2) * .07; h = .12 + r * .082
            m.box(x, x + .148, -.030, -.012, h, h + .076, 'shiny_retiling', r=(0, 0, 1, 1))
    for x in (-.2, .35, .9): rod(m, (x, -.03, .72), (x, -.03, 2.0), .004, 'flat_retiling', 4, rr=(.7, .8, .75, 1))  # snapped chalk lines
    # barrier: hinged panels in a shallow zigzag, feet and sandbags
    panels = [((-1.45, -.62), (-.48, -.78)), ((-.48, -.78), (.48, -.66)), ((.48, -.66), (1.45, -.80))]
    for a, b in panels:
        for h in (.16, 1.02): rod(m, (a[0], a[1], h), (b[0], b[1], h), .014, 'steel', 8)
        for i in range(13):
            t = i / 12; x, d = a[0] + (b[0]-a[0])*t, a[1] + (b[1]-a[1])*t
            rod(m, (x, d, .16), (x, d, 1.02), .007, 'steel', 6)
        for x, d in (a, b):
            rod(m, (x, d, 0), (x, d, 1.08), .016, 'steel', 8)
            m.box(x - .20, x + .20, d - .06, d + .06, 0, .035, 'steel', scale=.2)
        slab(m, V3(((a[0]+b[0])/2 - .22, (a[1]+b[1])/2 - .025, .62)), (.44 * (b[0]-a[0]) / 1.0, .44 * (b[1]-a[1]) / 1.0, 0), (0, 0, .30), (0, -.010, 0),
             'flat_retiling', r=(.625, 0, 1, .45), faces={'f': (.625, 0, 1, .45)})
    for x, d in ((-1.45, -.62), (.48, -.66), (1.45, -.80)):
        ball(m, (x, d, .07), (.22, .13, .070), 'soft_retiling', (0, 0, 1, 1), 12, 7, wobble=.08, seed=int(abs(x)*30), flat=.6)
    # behind it: boxes of tile, a bucket of adhesive, a trowel, spacers, a level
    for i, (x, d, h) in enumerate(((.95, -.30, 0), (.95, -.30, .17), (.95, -.30, .34), (.55, -.28, 0), (.55, -.28, .17))):
        m.box(x - .19, x + .19, d - .14, d + .14, h, h + .165, 'flat_retiling', r=(.625, .5, 1, 1))
    tube(m, (-.85, -.32, 0), 'h', .15, .32, 'flat_retiling', 16, rr=(.625, .5, .8, 1), r2=.17)
    disc(m, (-.85, -.32, .30), .16, 'flat_retiling', (.8, .8, 1, 1), 16)
    slab(m, V3((-.80, -.30, .32)), (.24, .03, 0), (0, .02, .10), (0, .006, 0), 'brushed', r=(0, 0, .5, .5))
    rod(m, (-.70, -.28, .40), (-.62, -.24, .50), .013, 'wood', 7)
    rod(m, (-.35, -.18, .03), (.25, -.24, .03), .018, 'flat_retiling', 6, rr=(.7, .8, .75, 1))
    for i in range(16): m.box(-.4 + rng.random() * .8, -.38 + rng.random() * .8, -.45 + rng.random() * .2, -.43 + rng.random() * .2, .006, .018, 'cream', scale=.05)
def paint():
    rng = np.random.default_rng(139); pic = Image.new('RGB', (1024, 512), (128, 120, 108)); q = ImageDraw.Draw(pic)
    for i in range(3400):
        x, y = rng.random() * 640, rng.random() * 512; s = rng.random() * 6 + 1
        q.rectangle((x, y, x + s, y + s * .8), fill=(104 + rng.integers(0, 50), 98 + rng.integers(0, 44), 88 + rng.integers(0, 36)))
    for i in range(50):
        x, y = rng.random() * 600, rng.random() * 480; q.arc((x, y, x + 70, y + 38), 0, 180, fill=(136, 128, 116), width=4)
    for x in range(0, 640, 80): q.line((x, 0, x, 512), fill=(96, 90, 80), width=4)
    q.rectangle((640, 0, 1024, 230), fill=(240, 196, 30)); q.rectangle((640, 0, 1024, 58), fill=(28, 28, 32))
    q.text((832, 10), 'WORK AREA', font=font(40), fill=(250, 250, 250), anchor='ma')
    q.text((832, 86), 'KEEP OUT', font=font(56), fill=(28, 28, 32), anchor='ma')
    q.text((832, 160), 'tile work', font=font(30, False), fill=(60, 56, 44), anchor='ma')
    q.rectangle((640, 256, 1024, 512), fill=(186, 160, 124))
    q.rectangle((680, 300, 980, 390), outline=(90, 76, 58), width=5); q.text((832, 318), 'WALL TILE', font=font(42), fill=(80, 68, 52), anchor='ma')
    a = np.asarray(pic, 'f4') / 255; a *= (.88 + .12 * noise(512, 1024, [(90, 1), (12, .4)], 61))[..., None]
    tile = np.full((128, 256, 3), (.92, .93, .92), 'f4'); tile *= (.92 + .08 * noise(128, 256, [(40, 1)], 6))[..., None]
    s = np.full((128, 128, 3), (.30, .32, .26), 'f4'); s *= (.7 + .3 * noise(128, 128, [(24, 1)], 8))[..., None]
    return {'flat_retiling': a, 'shiny_retiling': tile, 'soft_retiling': s}

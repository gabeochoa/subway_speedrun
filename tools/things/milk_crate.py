# A milk crate and a folded blanket in a quiet corner, with a book and a bottle of water.
def build(m):
    # crate: real slats with gaps, a rim, hand holes
    for s in (-1, 1):
        for h in (.03, .13, .23): m.box(-.19, .19, s * .155 - .012, s * .155 + .012, h, h + .055, 'flat_milk_crate', r=(0, 0, .5, 1))
        for h in (.03, .13, .23): m.box(s * .19 - .012, s * .19 + .012, -.155, .155, h, h + .055, 'flat_milk_crate', r=(0, 0, .5, 1))
        for x in (-.14, -.05, .05, .14): m.box(x - .014, x + .014, s * .155 - .010, s * .155 + .010, 0, .33, 'flat_milk_crate', r=(0, 0, .5, 1))
    m.box(-.205, .205, -.175, .175, .325, .365, 'flat_milk_crate', r=(0, 0, .5, 1), skip='h+h-')
    m.box(-.19, .19, -.155, .155, 0, .025, 'flat_milk_crate', r=(0, 0, .5, 1))
    # blanket folded in thirds on the crate, another layer of it on the floor
    ball(m, (0, 0, .42), (.20, .16, .065), 'soft_milk_crate', (0, 0, .5, 1), 13, 8, wobble=.07, seed=5, flat=.45)
    ball(m, (.02, -.01, .50), (.18, .145, .055), 'soft_milk_crate', (0, 0, .5, 1), 13, 8, wobble=.09, seed=8, flat=.45)
    ball(m, (.48, -.12, .055), (.34, .24, .060), 'soft_milk_crate', (.5, 0, 1, 1), 13, 8, wobble=.10, seed=12, flat=.5)
    ball(m, (.72, -.20, .10), (.16, .12, .065), 'soft_milk_crate', (0, 0, .5, 1), 11, 7, wobble=.14, seed=15, flat=.4)  # rolled end for a head
    # shoes paired neatly, a book face down, water, a bag of everything else
    for s in (-1, 1):
        x = .30 + s * .075
        m.box(x - .05, x + .05, -.52, -.26, 0, .035, 'prop_rubber', scale=.15)
        ball(m, (x, -.40, .075), (.052, .13, .055), 'soft_milk_crate', (.5, .5, .75, 1), 10, 7, wobble=.06, seed=20 + s, flat=.55)
        m.box(x - .045, x + .045, -.30, -.26, .03, .13, 'soft_milk_crate', r=(.5, .5, .75, 1))
    slab(m, V3((.06, -.48, .012)), (.15, .03, 0), (0, 0, .035), (-.02, .22, 0), 'flat_milk_crate', r=(.5, 0, .75, .5), faces={'t': (.5, 0, .75, .5)})
    tube(m, (-.30, -.28, 0), 'h', .036, .20, 'shiny_milk_crate', 12); tube(m, (-.30, -.28, .20), 'h', .036, .05, 'shiny_milk_crate', 12, r2=.013)
    tube(m, (-.30, -.28, .25), 'h', .014, .025, 'flat_milk_crate', 9, rr=(.75, 0, .85, .2))
def paint():
    s = np.zeros((256, 512, 3), 'f4'); s[:, :256] = (.30, .34, .40); s[:, 256:] = (.52, .44, .34)
    pic = Image.fromarray((s * 255).astype('u1')); q = ImageDraw.Draw(pic)
    for x in range(0, 256, 36): q.rectangle((x, 0, x + 12, 256), fill=(196, 180, 150))
    q.rectangle((256, 128, 384, 256), fill=(70, 74, 82)); q.rectangle((384, 128, 512, 256), fill=(36, 42, 54))
    for y in range(0, 256, 5): q.line((0, y, 512, y), fill=(90, 90, 96), width=1)
    a = np.asarray(pic, 'f4') / 255; a *= (.76 + .24 * noise(256, 512, [(34, 1), (8, .6)], 11))[..., None]
    p = Image.new('RGB', (512, 256), (30, 70, 140)); q = ImageDraw.Draw(p)
    rng = np.random.default_rng(103)
    for i in range(200): x, y = rng.random() * 256, rng.random() * 256; q.line((x, y, x + rng.normal(0, 20), y + rng.normal(0, 8)), fill=(22, 54, 112) if rng.random() < .6 else (64, 104, 172), width=3)
    q.rectangle((256, 0, 384, 128), fill=(150, 44, 40)); q.text((320, 34), 'POEMS', font=font(28), fill=(246, 240, 226), anchor='ma')
    q.rectangle((384, 0, 512, 128), fill=(40, 110, 190))
    return {'soft_milk_crate': a, 'flat_milk_crate': np.asarray(p, 'f4') / 255,
            'shiny_milk_crate': np.full((128, 128, 3), (.55, .72, .86), 'f4')}

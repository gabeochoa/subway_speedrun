# The bag check table by the turnstiles, set up and waiting, tubs stacked at one end.
def build(m):
    # folding table, bare top, scuffed where bags land
    for x in (-.78, .78):
        for s in (-1, 1): rod(m, (x, s * .26, .72), (x + (0.07 if x < 0 else -.07), s * .32, 0), .013, 'steel', 8)
        rod(m, (x + (0.04 if x < 0 else -.04), -.30, .14), (x + (0.04 if x < 0 else -.04), .30, .14), .010, 'steel', 7)
    m.box(-.90, .90, -.37, .37, .70, .75, 'flat_bag_check', r=(0, .5, .5, 1))
    m.top(.753, -.90, .90, -.37, .37, 'flat_bag_check', (0, .5, .5, 1))
    m.box(-.90, .90, -.37, -.34, .66, .70, 'car_dark', scale=.4)
    # grey tubs, a stack and one ready on the table
    def tub(x, d, h):
        m.box(x - .26, x + .26, d - .18, d + .18, h, h + .13, 'flat_bag_check', r=(.5, .5, .75, 1))
        m.box(x - .28, x + .28, d - .20, d + .20, h + .12, h + .155, 'flat_bag_check', r=(.5, .5, .75, 1))
        m.top(h + .13, x - .24, x + .24, d - .16, d + .16, 'car_dark', (0, 0, 1, 1))
    tub(-.55, 0, .75)
    for i in range(5): tub(1.18, .05, i * .105)
    tub(1.18, -.42, 0)
    # a wand, gloves, and a clipboard nobody has opened
    rod(m, (.08, -.18, .775), (.46, -.10, .775), .013, 'car_dark', 8); m.box(.42, .56, -.16, -.05, .76, .80, 'car_dark', scale=.15)
    ball(m, (.70, .16, .775), (.10, .07, .025), 'soft_bag_check', (0, 0, 1, 1), 10, 6, wobble=.2, seed=5, flat=.4)
    m.box(-.02, .22, .12, .32, .75, .775, 'flat_bag_check', r=(.75, .5, 1, 1))
    # the stand-up sign, both faces, weighted with a sandbag
    x, d = -1.28, -.30
    for s in (-1, 1):
        slab(m, V3((x - .33, d + s * .22, 0)), (.66, 0, 0), (0, -s * .20, 1.06), (0, s * .018, 0), 'flat_bag_check', r=(0, 0, .5, .5), faces={'f': (0, 0, .5, .5), 'b': (0, 0, .5, .5)})
    rod(m, (x - .33, d, 1.07), (x + .33, d, 1.07), .012, 'steel', 8)
    ball(m, (x, d, .07), (.24, .13, .075), 'soft_bag_check', (0, 0, 1, 1), 12, 7, wobble=.08, seed=9, flat=.6)
    # a second table folded against the wall behind, and cones to make a lane
    m.box(-.70, .70, .48, .53, .06, .80, 'flat_bag_check', r=(0, .5, .5, 1))
    for x in (-.55, .55): rod(m, (x, .47, .10), (x, .40, .72), .011, 'steel', 7)
def paint():
    rng = np.random.default_rng(53); pic = Image.new('RGB', (512, 512), (244, 244, 246)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 256), fill=(246, 246, 248)); q.rectangle((0, 0, 256, 66), fill=(18, 32, 78))
    q.text((128, 10), 'POLICE', font=font(42), fill=(248, 248, 250), anchor='ma')
    q.text((128, 72), 'Transit Bureau', font=font(22), fill=(40, 44, 58), anchor='ma')
    q.text((128, 112), 'BAG', font=font(62), fill=(18, 32, 78), anchor='ma')
    q.text((128, 176), 'CHECK', font=font(62), fill=(18, 32, 78), anchor='ma')
    q.rectangle((0, 256, 256, 512), fill=(226, 226, 228))
    for i in range(300): x, y = rng.random() * 256, 256 + rng.random() * 256; q.line((x, y, x + rng.normal(0, 34), y + rng.normal(0, 7)), fill=(188, 188, 192) if rng.random() < .7 else (140, 142, 148), width=3)
    q.rectangle((256, 256, 384, 512), fill=(112, 118, 124))
    for i in range(120): x, y = 256 + rng.random() * 128, 256 + rng.random() * 256; q.line((x, y, x + rng.normal(0, 20), y), fill=(92, 98, 104), width=3)
    q.rectangle((384, 256, 512, 512), fill=(150, 124, 96)); q.rectangle((394, 276, 502, 500), fill=(246, 244, 238))
    for r in range(9): q.rectangle((406, 300 + r * 20, 490 - (r * 13) % 40, 306 + r * 20), fill=(170, 170, 168))
    a = np.asarray(pic, 'f4') / 255; a *= (.88 + .12 * noise(512, 512, [(80, 1), (10, .4)], 21))[..., None]
    s = np.full((128, 128, 3), (.24, .26, .20), 'f4'); s *= (.7 + .3 * noise(128, 128, [(22, 1)], 6))[..., None]
    return {'flat_bag_check': a, 'soft_bag_check': s}

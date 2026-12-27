# The holiday market in the park: striped booths with lit windows, a counter, and shelves of small expensive things.
def build(m):
    F = 'flat_market_booth'; G = 'glow_market_booth'
    m.top(.010, -1.5, 1.5, -1.0, 1.0, 'decal_market_shade', (0, 0, 1, 1))
    m.box(-1.25, 1.25, -.85, .85, 0, .10, 'wood', scale=.5)   # the pallet floor it stands on
    for s in (-1, 1):
        m.box(s * 1.22 - .035, s * 1.22 + .035, -.85, .85, .10, 2.35, F, faces={'x+': (.5, 0, 1, .6), 'x-': (.5, 0, 1, .6), 'd-': (0, 0, .08, .6), 'd+': (0, 0, .08, .6)})
    m.box(-1.25, 1.25, .78, .85, .10, 2.35, F, faces={'d+': (.5, 0, 1, .6), 'd-': (0, 0, .1, .6)})
    # the front: a counter, a wide lit opening, a door at one end, and the name board
    m.box(-1.25, .72, -.85, -.78, .10, .98, F, faces={'d-': (0, .6, .78, 1), 'h+': (0, 0, .2, .2)})
    m.box(-1.28, .75, -.92, -.70, .98, 1.04, 'wood', scale=.5)
    m.box(.78, 1.25, -.85, -.78, .10, 2.18, F, faces={'d-': (.78, .35, 1, 1), 'h+': (0, 0, .2, .2)})
    m.front(.74, -1.18, .70, .95, 2.20, G, (0, 0, 1, .72), -1)   # shelves inside, warm
    m.box(-1.25, 1.25, -.88, -.76, 2.18, 2.42, G, faces={'d-': (0, .72, 1, .86), 'h+': (0, .84, .1, .86), 'd+': (0, .84, .1, .86)})
    for x in (-1.22, -.26, .72): m.box(x - .03, x + .03, -.86, -.78, .98, 2.18, 'grass', scale=.3)
    # goods on the counter: stacked boxes, jars, a small tree
    for i, x in enumerate((-1.05, -.88, -.71)):
        for j in range(3 - i % 2): m.box(x, x + .15, -.82, -.68, 1.04 + j * .09, 1.13 + j * .09, G, faces={'d-': (i * .2, .86, i * .2 + .18, 1), 'h+': (i * .2, .86, i * .2 + .18, .95), 'x+': (i * .2, .86, i * .2 + .18, 1), 'x-': (i * .2, .86, i * .2 + .18, 1), 'd+': (i * .2, .86, i * .2 + .18, 1)})
    for i in range(7): tube(m, (-.35 + i * .11, -.76, 1.04), 'h', .038, .13, G, 10, rr=(.62, .86, .72, 1)); tube(m, (-.35 + i * .11, -.76, 1.17), 'h', .040, .02, 'dark', 10)
    tube(m, (.55, -.76, 1.04), 'h', .07, .10, 'red_steel', 10)
    for i in range(4): ball(m, (.55, -.76, 1.20 + i * .10), (.15 - i * .03, .15 - i * .03, .09), 'soft_market_fir', (0, 0, 1, 1), 12, 6, wobble=.25, seed=i + 5, flat=.5)
    for i in range(12):
        a = i * 2.4; ball(m, (.55 + .12 * math.cos(a), -.76 + .12 * math.sin(a), 1.22 + (i % 4) * .09), (.016, .016, .016), G, (.9, .86, 1, .95), 8, 6)
    # the roof, striped, overhanging the front, with garland and bulbs under the eave
    slab(m, (-1.42, -1.10, 2.48), (2.84, 0, 0), (0, 1.15, .42), (0, 0, .04), 'soft_market_stripes', (0, 0, 1, 1))
    slab(m, (-1.42, 1.02, 2.48), (2.84, 0, 0), (0, -.97, .42), (0, 0, .04), 'soft_market_stripes', (0, 0, 1, 1))
    m.box(-1.42, 1.42, -1.13, -1.08, 2.30, 2.50, 'soft_market_stripes', faces={'d-': (0, .8, 1, 1), 'd+': (0, .8, 1, 1)})
    for i in range(18):
        x = -1.36 + i * .16; ball(m, (x, -1.06, 2.32 - .05 * abs(math.sin(i * 1.6))), (.07, .055, .055), 'soft_market_fir', (0, 0, 1, 1), 8, 6, wobble=.35, seed=i + 40)
        if i % 2 == 0: ball(m, (x, -1.13, 2.26), (.022, .022, .028), G, (.9, .86, 1, .95), 8, 6)
    m.box(1.32, 1.68, -.70, -.34, 0, .36, 'wood', scale=.3); m.box(1.36, 1.64, -.66, -.38, .36, .62, 'wood', scale=.3)   # crates at the side

def paint():
    rng = np.random.default_rng(9)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.13, .30, .20))
    a *= (.78 + .36 * noise(512, 1024, [(60, 1), (9, .5)], 3))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in range(0, 1024, 64): d.line((x, 0, x, 512), fill=(18, 46, 32), width=4)
    for y in (306, 500): d.rectangle((0, y, 1024, y + 12), fill=(230, 226, 214))
    d.rectangle((800, 180, 1024, 512), fill=(26, 66, 44)); d.rectangle((828, 205, 996, 330), fill=(38, 44, 48))
    for i in range(5): d.line((828 + i * 42, 205, 828 + i * 42, 330), fill=(20, 50, 36), width=6)
    d.ellipse((968, 390, 994, 416), fill=(190, 190, 185))
    d.rectangle((60, 340, 300, 470), fill=(240, 236, 224)); d.text((82, 358), 'OPEN', font=font(46), fill=(160, 38, 32)); d.text((82, 416), '11 TO 8', font=font(32), fill=(40, 42, 45))
    g = Image.new('RGB', (1024, 512), (70, 50, 34)); e = ImageDraw.Draw(g)
    for y in range(369): e.line((0, y, 1024, y), fill=(int(205 - y * .32), int(160 - y * .26), int(105 - y * .16)))
    cols = [(178, 44, 38), (36, 96, 62), (232, 200, 140), (50, 80, 150), (240, 240, 235), (150, 100, 60), (210, 150, 60)]
    for row in range(4):
        y = 34 + row * 86; e.rectangle((16, y + 66, 1008, y + 76), fill=(96, 74, 54))
        for i in range(15):
            x = 30 + i * 66; c = cols[(i + row * 3) % 7]
            if (i + row) % 3 == 0: e.ellipse((x + 8, y + 18, x + 52, y + 66), fill=c); e.rectangle((x + 24, y + 8, x + 36, y + 20), fill=(210, 190, 140))
            elif (i + row) % 3 == 1: e.rectangle((x + 6, y + 16, x + 54, y + 66), fill=c); e.line((x + 30, y + 16, x + 30, y + 66), fill=(240, 235, 220), width=5); e.line((x + 6, y + 40, x + 54, y + 40), fill=(240, 235, 220), width=5)
            else: e.rectangle((x + 16, y + 24, x + 44, y + 66), fill=c); e.rectangle((x + 20, y + 12, x + 40, y + 26), fill=(70, 60, 50))
    e.rectangle((0, 369, 1024, 440), fill=(158, 36, 32))
    e.text((300, 386), 'HOLIDAY MARKET', font=font(42), fill=(250, 240, 214))
    for i, c in enumerate(cols[:5]): e.rectangle((i * 205, 440, i * 205 + 190, 512), fill=c)
    e.rectangle((920, 440, 1024, 488), fill=(255, 224, 160))
    u = np.zeros((512, 512, 3), 'f4')
    for i in range(14): u[:, i * 37:(i + 1) * 37] = (.62, .13, .12) if i % 2 == 0 else (.90, .88, .82)
    u *= (.72 + .40 * noise(512, 512, [(46, 1), (8, .5)], 5))[..., None]
    f = np.zeros((256, 256, 3), 'f4'); f[:] = (.04, .11, .06); fp = Image.fromarray((f * 255).astype('u1')); fd = ImageDraw.Draw(fp)
    for i in range(2400):
        x, y = rng.random() * 256, rng.random() * 256; t = rng.random()
        fd.line((x, y, x + (rng.random() - .5) * 12, y + 6), fill=(int(20 + t * 36), int(62 + t * 70), int(36 + t * 38)), width=2)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_market_booth': pic, 'glow_market_booth': g, 'soft_market_stripes': u, 'soft_market_fir': fp, 'decal_market_shade': sh}

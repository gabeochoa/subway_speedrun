# What's actually written on a New York road: covers, plates, patches, and spray paint in colors that mean something to somebody.
def build(m):
    # a stretch of road, twelve metres of it, laid a hair over the asphalt
    m.top(.014, -6.0, 6.0, -2.6, 2.6, 'decal_road_marks', (0, 0, 1, 1))
    for x, d, r in ((-4.2, .8, .42), (.6, -1.2, .38), (4.6, 1.4, .42)):
        tube(m, (x, d, .004), 'h', r + .05, .022, 'iron', 26)
        disc(m, (x, d, .028), r, 'flat_manhole_cover', (0, 0, 1, 1), 26)
    m.box(1.6, 3.4, .6, 1.9, .006, .030, 'steel', faces={'h+': (0, 0, 1, 1), 'd-': (0, 0, 1, .2), 'd+': (0, 0, 1, .2), 'x+': (0, 0, 1, .2), 'x-': (0, 0, 1, .2)})   # a steel plate over a hole
    for x in (1.8, 2.5, 3.2):
        for d in (.8, 1.7): tube(m, (x, d, .03), 'h', .035, .02, 'dark', 8)
    return []

def paint():
    rng = np.random.default_rng(13)
    pic = Image.new('RGBA', (1024, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(pic)
    # patches and tar seams first, under everything
    for i in range(9):
        x, y = rng.random() * 900, rng.random() * 430; w, h = 90 + rng.random() * 220, 40 + rng.random() * 90
        d.rectangle((x, y, x + w, y + h), fill=(22, 22, 24, 190))
        d.rectangle((x, y, x + w, y + h), outline=(12, 12, 13, 230), width=6)
    for i in range(7):
        y = rng.random() * 512; pts = [(x, y + 26 * np.sin(x / 130 + i) + (rng.random() - .5) * 20) for x in range(0, 1025, 64)]
        d.line(pts, fill=(14, 14, 15, 220), width=7)
    # lane paint, worn to nothing in the wheel tracks
    for y in (86, 426):
        for x in range(0, 1024, 128): d.rectangle((x, y, x + 72, y + 10), fill=(225, 222, 210, 200))
    d.rectangle((0, 250, 1024, 258), fill=(232, 190, 70, 190)); d.rectangle((0, 268, 1024, 276), fill=(232, 190, 70, 190))
    def spray(pts, color, width=9):
        for k in range(46):
            off = (rng.random() - .5) * width
            d.line([(x, y + off) for x, y in pts], fill=(*color, 26), width=3)
    # orange for the wires, blue for water, yellow for gas, white for where somebody means to dig
    spray([(x, 150 + 30 * np.sin(x / 200)) for x in range(0, 1025, 32)], (245, 110, 20))
    spray([(x, 340 - x * .06) for x in range(0, 1025, 32)], (40, 130, 245))
    spray([(180, y) for y in range(60, 500, 32)], (245, 205, 30))
    spray([(700, y) for y in range(0, 380, 32)], (240, 240, 238))
    for x, y, t, c in ((240, 96, 'E', (245, 110, 20)), (620, 300, 'W', (40, 130, 245)), (196, 400, 'GAS', (245, 205, 30)), (820, 140, '4-6', (245, 110, 20)), (716, 330, 'CUT', (240, 240, 238)), (430, 180, 'OK', (60, 200, 90))):
        d.text((x, y), t, font=font(46), fill=(*c, 235))
    for x, y, c in ((180, 150, (245, 205, 30)), (700, 330, (40, 130, 245)), (480, 262, (245, 110, 20))):
        d.ellipse((x - 34, y - 34, x + 34, y + 34), outline=(*c, 235), width=8); d.line((x - 24, y - 24, x + 24, y + 24), fill=(*c, 235), width=7); d.line((x - 24, y + 24, x + 24, y - 24), fill=(*c, 235), width=7)
    # wear: everything goes where the tires go
    a = np.asarray(pic).astype('f4')
    n = noise(512, 1024, [(30, 1), (8, .7), (3, .5)], 9)
    a[..., 3] *= .35 + .65 * np.clip(n * 1.5 - .2, 0, 1)
    a[..., 3] *= np.minimum(1, np.minimum(np.arange(1024), 1023 - np.arange(1024)) / 70)[None, :] * np.minimum(1, np.minimum(np.arange(512), 511 - np.arange(512)) / 46)[:, None]
    pic = Image.fromarray(np.clip(a, 0, 255).astype('u1'), 'RGBA')
    c = np.ones((256, 256, 3), 'f4') * np.array((.13, .13, .14))
    c *= (.7 + .55 * noise(256, 256, [(36, 1), (8, .6)], 4))[..., None]
    cov = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); e = ImageDraw.Draw(cov)
    e.ellipse((4, 4, 252, 252), outline=(92, 96, 100), width=9)
    for r in (104, 82, 58): e.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=(76, 80, 84), width=5)
    for i in range(28):
        a2 = i * 3.14159 / 14; e.line((128 + 58 * np.cos(a2), 128 + 58 * np.sin(a2), 128 + 104 * np.cos(a2), 128 + 104 * np.sin(a2)), fill=(88, 92, 96), width=6)
    e.text((92, 74), 'SEWER', font=font(30), fill=(150, 155, 160)); e.text((104, 168), '1927', font=font(30), fill=(150, 155, 160))
    e.rectangle((118, 116, 138, 132), fill=(8, 8, 9))
    return {'decal_road_marks': pic, 'flat_manhole_cover': cov}

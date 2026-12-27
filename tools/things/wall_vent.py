# A wall vent with years of dust hanging off its louvres. Something behind it breathes.
FLOOR = False
def build(m):
    # frame proud of the tile, dark duct behind, louvres angled down the way they were stamped
    for x0, x1, h0, h1 in ((-.62, .62, 2.36, 2.42), (-.62, .62, 1.72, 1.78), (-.62, -.56, 1.78, 2.36), (.56, .62, 1.78, 2.36)): m.box(x0, x1, -.075, 0, h0, h1, 'steel', scale=.4)
    m.front(-.045, -.56, .56, 1.78, 2.36, 'flat_wall_vent', (.5, 0, 1, 1), -1)
    for i in range(11):
        h = 1.80 + i * .052
        slab(m, V3((-.56, -.075, h)), (1.12, 0, 0), (0, .055, .038), (0, -.006, .004), 'steel_wall_vent', r=(0, i / 11, .5, (i + 1) / 11), faces={'f': (0, i / 11, .5, (i + 1) / 11)})
    for x in (-.28, 0, .28): m.box(x - .012, x + .012, -.085, -.055, 1.78, 2.36, 'steel_wall_vent', r=(0, 0, .1, 1))
    for x in (-.58, -.20, .20, .58):
        for h in (1.76, 2.38): tube(m, (x, -.07, h), 'd', .009, -.008, 'brushed', 8, cap=('brushed', (0, 0, 1, 1)))
    # dust has been falling out of it onto the tile below for years
    m.front(-.008, -.58, .58, 1.18, 1.72, 'decal_wall_vent', (0, 0, 1, 1), -1)
def paint():
    rng = np.random.default_rng(71)
    a = np.full((512, 512, 3), .58, 'f4'); a[..., 2] *= 1.03
    a *= (.66 + .34 * noise(512, 512, [(40, 1), (9, .6)], 7))[..., None]
    pic = Image.fromarray((a * 255).astype('u1')); q = ImageDraw.Draw(pic)
    q.rectangle((256, 0, 512, 512), fill=(26, 27, 30))
    for i in range(70): x = 256 + rng.random() * 256; q.line((x, 0, x + rng.normal(0, 8), 512), fill=(38, 40, 44), width=4)
    for i in range(500):       # felt on every leading edge
        x, y = rng.random() * 256, rng.random() * 512; s = rng.random() * 16 + 3
        q.ellipse((x, y, x + s, y + s * .35), fill=(86, 82, 74) if rng.random() < .7 else (60, 58, 54))
    d = np.zeros((256, 256, 4), 'f4'); d[..., :3] = (.30, .28, .24)
    y, x = np.mgrid[:256, :256]
    d[..., 3] = np.clip((1 - y / 256) ** 1.5 * .62 * (.5 + .5 * noise(256, 256, [(34, 1), (8, .6)], 11)) * np.clip(1.6 - abs(x - 128) / 110, 0, 1), 0, .66)
    return {'steel_wall_vent': np.asarray(pic, 'f4') / 255, 'flat_wall_vent': np.asarray(pic, 'f4') / 255, 'decal_wall_vent': d}

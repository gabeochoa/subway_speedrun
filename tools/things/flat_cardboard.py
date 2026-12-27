# Flattened boxes tied in bundles against the wall, waiting for whoever takes them.
def build(m):
    rng = np.random.default_rng(61)
    # bundles leaning at their own angles, string round them, print showing on the outside sheet
    for k, (x, lean, w, h, n) in enumerate(((-.72, .16, .78, 1.02, 9), (-.02, .11, .86, 1.12, 12), (.68, .20, .72, .94, 7))):
        for i in range(n):
            d = -.10 - i * .012; off = rng.uniform(-.018, .018); hh = h + rng.uniform(-.05, .03)
            slab(m, V3((x - w/2 + off, d - lean, .01)), (w, 0, rng.uniform(-.015, .015)), (0, lean, hh), (0, .009, 0),
                 'flat_flat_cardboard', r=(k * .25, 0, k * .25 + .25, 1) if i == n - 1 else (.75, 0, 1, 1),
                 faces={'f': (k * .25, 0, k * .25 + .25, 1) if i == n - 1 else (.75, 0, 1, 1)})
        for a in (-w * .30, w * .30):
            rod(m, (x + a, -.24 - lean, .02), (x + a, -.24, h + .01), .004, 'flat_flat_cardboard', 4, rr=(.75, .8, .8, 1))
            rod(m, (x + a, -.24, h + .01), (x + a, -.06, h + .02), .004, 'flat_flat_cardboard', 4, rr=(.75, .8, .8, 1))
    # one box that was not flattened, and packing tape and a cutter on top
    m.box(1.02, 1.52, -.42, -.04, 0, .42, 'flat_flat_cardboard', r=(0, 0, .25, 1))
    slab(m, V3((1.02, -.42, .42)), (.50, 0, 0), (0, -.16, .10), (0, 0, .008), 'flat_flat_cardboard', r=(.75, 0, 1, 1))
    slab(m, V3((1.02, -.04, .42)), (.50, 0, 0), (0, .12, .16), (0, 0, .008), 'flat_flat_cardboard', r=(.75, 0, 1, 1))
    tube(m, (1.18, -.22, .44), 'x', .055, .05, 'cream', 14)
    # scraps and a strap on the floor
    for i in range(5):
        yaw = rng.random() * 3; slab(m, V3((rng.uniform(-.8, 1.2), -.62 + rng.random() * .2, .008)), (.22 * math.cos(yaw), .22 * math.sin(yaw), 0), (0, 0, .008), (-.16 * math.sin(yaw), .16 * math.cos(yaw), 0), 'flat_flat_cardboard', r=(.75, 0, 1, 1))
def paint():
    rng = np.random.default_rng(67); pic = Image.new('RGB', (512, 512), (182, 150, 110)); q = ImageDraw.Draw(pic)
    for i in range(900): x, y = rng.random() * 512, rng.random() * 512; q.line((x, y, x + rng.normal(0, 36), y + rng.normal(0, 4)), fill=(164, 132, 94) if rng.random() < .6 else (202, 172, 132), width=2)
    prints = [('SPRING WATER', '24 x 500 mL', (30, 90, 160)), ('CANDY', 'KEEP DRY', (170, 44, 36)), ('PAPER CUPS', '1000 COUNT', (60, 60, 66))]
    for i, (a, b, c) in enumerate(prints):
        x = i * 128; q.rectangle((x + 12, 70, x + 116, 190), outline=c, width=4)
        q.text((x + 64, 88), a.split()[0], font=font(24), fill=c, anchor='ma')
        if len(a.split()) > 1: q.text((x + 64, 118), a.split()[1], font=font(24), fill=c, anchor='ma')
        q.text((x + 64, 156), b, font=font(15), fill=c, anchor='ma')
        for k in range(18): q.rectangle((x + 24 + k * 4, 380, x + 26 + k * 4, 430), fill=(50, 48, 46))
        q.line((x, 256, x + 128, 256), fill=(140, 112, 78), width=5)       # the crease
        q.rectangle((x, 470, x + 128, 512), fill=(138, 116, 88))             # damp at the bottom
    a = np.asarray(pic, 'f4') / 255; a *= (.86 + .14 * noise(512, 512, [(80, 1), (12, .4)], 29))[..., None]
    return {'flat_flat_cardboard': a}

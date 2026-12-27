# The pay phone is long gone. Its steel shell stayed, with the clean rectangle where it used to be.
FLOOR = False
def build(m):
    m.box(-.34, .34, -.025, 0, .92, 2.02, 'brushed', scale=.6)
    m.front(-.029, -.33, .33, .94, 2.00, 'steel_pay_phone_shell', (0, 0, .5, 1), -1)
    # the phone's mounting plate, still bolted up, and the cable somebody cut
    m.box(-.11, .11, -.045, -.028, 1.22, 1.66, 'steel', scale=.25)
    for x in (-.085, .085):
        for h in (1.27, 1.61): tube(m, (x, -.045, h), 'd', .010, -.010, 'car_dark', 8, cap=('car_dark', (0, 0, 1, 1)))
    pts = [(.05, -.05, 1.24), (.09, -.09, 1.13), (.07, -.13, 1.04), (.12, -.15, .99)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .006, 'prop_rubber', 6)
    # side shields, cut away at the bottom, with rubber on the edge people walked into
    shape = [(0, 2.02), (-.34, 2.02), (-.36, 1.72), (-.30, 1.18), (-.16, 1.02), (0, 1.02)]
    for s in (-1, 1):
        for off, face in ((0, s), (-s * .014, -s)):
            pts = [(s * .34 + off, d, h) for d, h in shape]
            uv = [(.5 + (-d) / .36 * .5, 1 - (h - .92) / 1.2) for d, h in shape]
            for i in range(1, len(pts) - 1):
                t, u = [pts[j] for j in (0, i, i + 1)], [uv[j] for j in (0, i, i + 1)]
                m.poly(t if face > 0 else t[::-1], 'steel_pay_phone_shell', u if face > 0 else u[::-1])
        pts = [(s * .34, d, h) for d, h in shape[1:5]]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .009, 'prop_rubber', 6)
    m.box(-.36, .36, -.36, 0, 2.00, 2.05, 'brushed', scale=.5)          # hood
    slab(m, V3((-.36, -.38, 1.96)), (.72, 0, 0), (0, .04, .07), (0, -.012, 0), 'brushed', r=(0, 0, 1, 1))
    m.box(-.365, .365, -.30, -.02, 2.05, 2.24, 'car_dark', scale=.4)    # the sign, its lamp dead
    m.front(-.304, -.36, .36, 2.06, 2.23, 'flat_pay_phone_shell', (0, 0, 1, .5), -1)
    # shelf with a raised lip, a coffee ring, and the empty directory frame under it
    m.box(-.30, .30, -.30, -.02, 1.035, 1.065, 'brushed', scale=.4)
    m.top(1.068, -.30, .30, -.30, -.02, 'steel_pay_phone_shell', (.5, .75, 1, 1))
    m.box(-.30, .30, -.315, -.29, 1.065, 1.095, 'brushed', scale=.3)
    for s in (-1, 1): slab(m, V3((s * .26, -.03, .90)), (0, 0, .13), (0, -.22, .02), (s * .012, 0, 0), 'steel', r=(0, 0, .3, .3))
    rod(m, (.22, -.04, .98), (.22, -.04, .72), .008, 'steel', 6)        # conduit down and into the wall
    rod(m, (.22, -.04, .72), (.22, .0, .70), .008, 'steel', 6)
def paint():
    rng = np.random.default_rng(17); pic = Image.new('RGB', (512, 512), (154, 156, 158)); q = ImageDraw.Draw(pic)
    for i in range(900): x, y = rng.random() * 512, rng.random() * 512; q.line((x, y, x, y + rng.random() * 46 + 8), fill=(138, 140, 142) if rng.random() < .5 else (176, 178, 180), width=1)
    q.rectangle((70, 126, 186, 330), fill=(184, 186, 188), outline=(92, 94, 96), width=3)   # the clean patch
    for x, y in ((84, 140), (172, 140), (84, 316), (172, 316)): q.ellipse((x-5, y-5, x+5, y+5), fill=(52, 52, 54))
    for i in range(180): x, y = rng.random() * 512, rng.random() * 512; q.line((x, y, x + rng.normal(0, 30), y + rng.normal(0, 8)), fill=(104, 106, 108), width=1)
    # stickers, layered and picked at: a mover, a locksmith, half a show flyer, things with no words left
    stickers = [(18, 40, 74, 46, (238, 196, 44), 'MOVERS'), (176, 58, 66, 40, (236, 234, 228), 'LOCKS 24H'), (30, 352, 88, 62, (54, 96, 168), 'FRI NIGHT'),
                (188, 360, 58, 74, (226, 84, 60), ''), (150, 452, 80, 34, (240, 240, 236), 'CASH FOR'), (24, 466, 52, 30, (40, 160, 140), ''),
                (196, 170, 48, 66, (242, 238, 226), ''), (12, 210, 44, 30, (220, 60, 90), '')]
    for x, y, w, h, c, t in stickers:
        q.rectangle((x, y, x + w, y + h), fill=c); q.rectangle((x, y, x + w, y + h), outline=(90, 88, 82), width=2)
        if t: q.text((x + w/2, y + 5), t, font=font(15 if len(t) < 9 else 12), fill=(28, 28, 30) if c[0] > 150 else (240, 240, 238), anchor='ma')
        for k in range(3): q.rectangle((x + 7, y + h - 24 + k * 7, x + w - 10 - k * 6, y + h - 21 + k * 7), fill=(70, 70, 74))
        q.polygon([(x + w, y + h), (x + w - 18, y + h), (x + w, y + h - 14)], fill=(150, 152, 154))   # a corner picked off
    for i in range(26): x, y = 256 + rng.random() * 256, 384 + rng.random() * 128; q.ellipse((x, y, x + rng.random() * 34, y + rng.random() * 12 + 3), fill=(118, 106, 90))
    q.ellipse((330, 414, 392, 466), outline=(96, 70, 44), width=5); q.ellipse((338, 420, 386, 462), outline=(120, 92, 62), width=3)
    a = np.asarray(pic, 'f4') / 255; a *= (.84 + .16 * noise(512, 512, [(70, 1), (9, .5)], 9))[..., None]
    s = Image.new('RGB', (512, 256), (18, 34, 72)); q = ImageDraw.Draw(s)
    q.rectangle((0, 128, 256, 256), fill=(96, 98, 100)); q.rectangle((10, 138, 246, 246), fill=(66, 68, 70))
    for i in range(50): x, y = rng.random() * 256, 128 + rng.random() * 128; q.line((x, y, x + rng.normal(0, 20), y + rng.normal(0, 5)), fill=(52, 54, 56), width=2)
    q.rectangle((28, 156, 110, 196), fill=(232, 196, 52)); q.text((69, 166), 'KEYS', font=font(18), fill=(30, 30, 30), anchor='ma')
    q.text((256, 28), 'PHONE', font=font(74), fill=(226, 232, 240), anchor='ma')
    b = np.asarray(s, 'f4') / 255; b[:128] *= (.62 + .3 * noise(128, 512, [(60, 1), (8, .5)], 4))[..., None]   # faded, unlit
    return {'steel_pay_phone_shell': a, 'flat_pay_phone_shell': b}

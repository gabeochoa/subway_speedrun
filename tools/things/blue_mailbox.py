# A blue collection box, the kind with legs, carrying a few years of stickers and scratches. No agency logo, just the hours.
def build(m):
    F = 'flat_blue_mailbox'
    m.top(.010, -.55, .55, -.45, .45, 'decal_mail_shade', (0, 0, 1, 1))
    for s in (-1, 1):
        for t in (-1, 1): rod(m, (s * .24, t * .18, .48), (s * .28, t * .22, 0), .026, 'dark', 8)
        m.box(s * .28 - .05, s * .28 + .05, -.28, .28, 0, .03, 'dark', scale=.2)
    m.box(-.32, .32, -.28, .28, .42, 1.12, F, faces={'d-': (0, .35, .5, 1), 'd+': (.5, .35, 1, 1), 'x+': (.5, 0, 1, .35), 'x-': (0, 0, .5, .35), 'h+': (0, 0, .2, .2)})
    # the rounded top
    secs = []
    for i in range(13):
        a = math.pi * i / 12; secs.append([(-.32, .28 * math.cos(a), 1.12 + .16 * math.sin(a)), (.32, .28 * math.cos(a), 1.12 + .16 * math.sin(a))])
    loft(m, secs, [(F, (0, .30, 1, .36), None)], [i / 12 for i in range(13)], closed=False, smooth=True)
    for s in (-1, 1):
        pts = [(s * .32, .28 * math.cos(math.pi * i / 12), 1.12 + .16 * math.sin(math.pi * i / 12)) for i in range(13)]
        for i in range(12):
            q = [(s * .32, 0, 1.12), pts[i], pts[i + 1]]
            m.poly(q if s > 0 else q[::-1], F, [(.25, .35), (.1, .3), (.4, .3)])
    m.box(-.24, .24, -.305, -.27, 1.02, 1.18, 'dark', scale=.2)   # the slot, pulled down a little
    m.box(-.22, .22, -.315, -.30, 1.05, 1.09, 'steel', scale=.2)
    tube(m, (0, -.30, .62), 'd', .035, -.03, 'steel', 10)

def paint():
    rng = np.random.default_rng(3)
    a = np.ones((512, 512, 3), 'f4') * np.array((.05, .16, .38))
    a *= (.72 + .48 * noise(512, 512, [(54, 1), (10, .6), (3, .4)], 4))[..., None]
    a[440:] *= np.linspace(1, .55, 72)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((26, 210, 230, 290), fill=(238, 236, 230)); d.text((52, 222), 'MAIL', font=font(52), fill=(16, 44, 110))
    d.rectangle((26, 296, 230, 402), fill=(232, 230, 224))
    for i, t in enumerate(['COLLECTION', 'MON-FRI  5 PM', 'SAT        1 PM', 'NO SUNDAY']): d.text((40, 306 + i * 25), t, font=font(19), fill=(30, 32, 38))
    d.rectangle((292, 220, 486, 300), fill=(238, 236, 230)); d.text((318, 232), 'MAIL', font=font(52), fill=(16, 44, 110))
    cols = [(240, 200, 60), (220, 80, 70), (240, 240, 240), (90, 180, 200), (200, 120, 200)]
    for i in range(26):   # stickers, half of them picked off
        x, y = rng.random() * 470, 180 + rng.random() * 300; w, h = 18 + rng.random() * 38, 12 + rng.random() * 24
        d.rectangle((x, y, x + w, y + h), fill=cols[i % 5] if i % 3 else (200, 198, 190))
        d.line((x + 4, y + h / 2, x + w - 4, y + h / 2), fill=(50, 50, 55), width=3)
    for i in range(90):
        x, y = rng.random() * 512, rng.random() * 512; d.line((x, y, x + (rng.random() - .5) * 70, y + (rng.random() - .5) * 20), fill=(150, 158, 165), width=2)
    for i in range(24):
        x, y = rng.random() * 512, 400 + rng.random() * 110; d.ellipse((x, y, x + 18, y + 8), fill=(90, 66, 50))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_blue_mailbox': pic, 'decal_mail_shade': sh}

# The green plywood round the building work, stencilled POST NO BILLS and posted with bills anyway.
def build(m):
    # one bay of hoarding: plywood sheets, posts, a viewing hole with mesh, and the permit box
    for i in range(3):
        x = -1.83 + i * 1.22
        m.box(x, x + 1.20, -.035, .035, 0, 2.44, 'flat_shed_plywood', faces={'d-': (i / 3, 0, i / 3 + .33, 1), 'd+': (0, .8, .33, 1), 'x+': (0, .8, .1, 1), 'x-': (0, .8, .1, 1), 'h+': (0, .8, .3, .9)})
    for x in (-1.88, -.64, .60, 1.84): m.box(x - .06, x + .06, -.09, .05, 0, 2.60, 'grass', scale=.4)
    m.box(-1.88, 1.88, -.08, .04, 2.44, 2.58, 'grass', scale=.5)
    m.box(.72, 1.12, -.07, -.03, 1.42, 1.78, 'dark', scale=.2)      # the hole to look through
    for i in range(7): rod(m, (.74 + i * .06, -.075, 1.44), (.74 + i * .06, -.075, 1.76), .005, 'steel', 5)
    m.box(-.45, .05, -.10, -.04, 1.25, 1.85, 'flat_shed_permit', faces={'d-': (0, 0, 1, 1), 'x+': (0, .85, .2, 1), 'x-': (0, .85, .2, 1), 'h+': (0, .85, .2, 1)})
    m.box(-1.9, 1.9, -.12, -.02, 0, .14, 'dark', scale=.4)
    return []

def paint():
    rng = np.random.default_rng(12)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.10, .28, .20))
    a *= (.74 + .46 * noise(512, 1024, [(60, 1), (10, .6), (3, .4)], 5))[..., None]
    a[430:] *= np.linspace(1, .55, 82)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in range(0, 1024, 42): d.line((x, 0, x + (rng.random() - .5) * 10, 512), fill=(22, 66, 50), width=3)
    for i in range(3):
        x = i * 341
        d.rectangle((x + 6, 6, x + 336, 506), outline=(16, 52, 40), width=7)
        d.text((x + 44, 70), 'POST', font=font(74), fill=(232, 236, 228))
        d.text((x + 44, 156), 'NO', font=font(74), fill=(232, 236, 228))
        d.text((x + 44, 242), 'BILLS', font=font(74), fill=(232, 236, 228))
    # and the bills
    cols = [(240, 238, 232), (250, 214, 90), (240, 170, 190), (170, 215, 240), (250, 240, 220)]
    words = ['LOST CAT', 'PIANO\nLESSONS', 'ROOMMATE\nWANTED', 'DOG\nWALKING', 'YARD SALE', 'MATH\nTUTOR', 'MOVERS\nCHEAP']
    for i in range(14):
        x, y = rng.random() * 930, 250 + rng.random() * 180; w, h = 62 + rng.random() * 40, 84 + rng.random() * 50
        d.rectangle((x, y, x + w, y + h), fill=cols[i % 5])
        for j, line in enumerate(words[i % len(words)].split('\n')): d.text((x + 7, y + 8 + j * 22), line, font=font(17), fill=(36, 38, 44))
        for k in range(6): d.line((x + 6 + k * (w - 12) / 6, y + h - 24, x + 6 + k * (w - 12) / 6, y + h - 2), fill=(120, 122, 126), width=2)
    for i in range(70):
        x, y = rng.random() * 1024, rng.random() * 512; d.ellipse((x, y, x + 18, y + 6), fill=(70, 84, 76))
    p = Image.new('RGB', (256, 256), (240, 240, 238)); e = ImageDraw.Draw(p)
    e.rectangle((0, 0, 256, 54), fill=(30, 70, 140)); e.text((34, 10), 'PERMIT', font=font(38), fill=(248, 248, 246))
    for y in range(76, 230, 18): e.line((20, y, 236, y), fill=(140, 144, 150), width=4)
    e.text((20, 228), 'KEEP OUT', font=font(24), fill=(190, 40, 34))
    return {'flat_shed_plywood': pic, 'flat_shed_permit': p}

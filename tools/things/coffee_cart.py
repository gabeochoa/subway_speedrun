# A coffee cart in polished steel: donuts behind glass, urns, cups, and a hand-lettered sign.
def build(m):
    F = 'flat_coffee_cart'; G = 'glow_coffee_cart'
    m.top(.012, -1.25, 1.25, -.7, .75, 'decal_coffee_shade', (0, 0, 1, 1))
    m.box(-.8, .8, -.32, .36, .24, .42, 'dark', scale=.4)
    for s in (-1, 1):
        tube(m, (1.0 if s > 0 else -1.09, .14, .30), 'x', .30, .09, 'prop_rubber', 20); tube(m, (1.09 if s > 0 else -1.12, .14, .30), 'x', .15, .03, 'steel', 16)
        rod(m, (s * .82, -.34, .48), (s * .88, -.40, 0), .024, 'steel', 7); m.box(s * .88 - .08, s * .88 + .08, -.48, -.32, 0, .03, 'dark', scale=.2)
    m.box(-1.0, 1.0, -.48, .48, .40, 1.02, F, faces={'d-': (0, .5, 1, 1), 'd+': (0, 0, .5, .5), 'x+': (.5, 0, 1, .5), 'x-': (.5, 0, 1, .5), 'h+': (0, 0, .2, .2)})
    m.box(-1.04, 1.04, -.52, .52, 1.02, 1.08, 'brushed', scale=.7)
    # slanted glass case on the front half, donuts inside it
    m.front(-.02, -.92, .18, 1.08, 1.52, G, (0, 0, .68, .55), -1)
    m.poly([(-.95, -.46, 1.10), (.21, -.46, 1.10), (.21, -.02, 1.54), (-.95, -.02, 1.54)], G, [(0, .55), (.68, .55), (.68, 0), (0, 0)])   # the case, lit from inside
    for s, x in ((-1, -.95), (1, .21)): m.poly([(x, -.46, 1.08), (x, -.02, 1.54), (x, -.02, 1.08)] if s < 0 else [(x, -.46, 1.08), (x, -.02, 1.08), (x, -.02, 1.54)], 'steel', [(0, 0), (1, 0), (0, 1)])
    rod(m, (-.95, -.02, 1.54), (.21, -.02, 1.54), .018, 'steel', 7); rod(m, (-.95, -.46, 1.08), (.21, -.46, 1.08), .018, 'steel', 7)
    # two urns with taps, a third smaller one, kettles
    for x, r, h in ((.48, .15, .52), (.82, .15, .52), (.65, .10, .34)):
        d = .22 if h > .4 else -.22
        tube(m, (x, d, 1.08), 'h', r, h, 'brushed', 18); tube(m, (x, d, 1.08 + h), 'h', r * .82, .05, 'steel', 18, r2=r * .55); ball(m, (x, d, 1.16 + h), (.035, .035, .03), 'dark', (0, 0, 1, 1), 8, 6)
        tube(m, (x, d - r, 1.24), 'd', .018, -.09, 'steel', 8); m.box(x - .012, x + .012, d - r - .10, d - r - .07, 1.24, 1.34, 'red_steel', scale=.2)
        tube(m, (x - r * .7, d - r * .7, 1.18), 'h', .012, h * .7, 'booth_glass', 6)
    for i, x in enumerate((-.80, -.66, -.52)):   # stacks of cups, upside down
        for j in range(5): tube(m, (x, .30, 1.08 + j * .045), 'h', .045 - j * .001, .07, F, 12, rr=(0, .44, .12, .5), r2=.033)
    for i in range(6): m.box(.30 + (i % 3) * .07, .36 + (i % 3) * .07, -.42 + (i // 3) * .09, -.36 + (i // 3) * .09, 1.08, 1.20, G, faces={'d-': (.7, 0, .8, .2), 'h+': (.7, 0, .75, .1), 'x+': (.7, 0, .8, .2), 'x-': (.7, 0, .8, .2), 'd+': (.7, 0, .8, .2)})
    # canopy on four poles: blue and white, with a sign hung off the front
    for x in (-1.02, 1.02):
        for d in (-.46, .46): tube(m, (x, d, 1.05), 'h', .018, 1.28, 'steel', 8)
    slab(m, (-1.14, -.62, 2.30), (2.28, 0, 0), (0, 1.24, .16), (0, 0, .025), 'soft_coffee_canopy', (0, 0, 1, 1))
    m.box(-1.14, 1.14, -.64, -.60, 2.08, 2.31, 'soft_coffee_canopy', faces={'d-': (0, .8, 1, 1), 'h+': (0, .8, .1, .9), 'd+': (0, .8, 1, 1)})
    m.box(-.72, .72, -.56, -.52, 1.86, 2.08, G, faces={'d-': (0, .55, 1, .72), 'd+': (0, .7, .1, .72), 'h+': (0, .7, .1, .72), 'x+': (0, .7, .1, .72), 'x-': (0, .7, .1, .72)})
    for s in (-1, 1): rod(m, (s * .6, -.54, 2.08), (s * .6, -.60, 2.28), .006, 'dark', 5)
    for i in range(9): ball(m, (-.96 + i * .24, -.50, 2.24), (.024, .024, .03), G, (.92, 0, 1, .1), 8, 6)   # bulbs
    m.box(1.10, 1.42, -.30, .02, 0, .30, 'navy', scale=.3)   # milk crate
    for i in range(4): tube(m, (1.17 + (i % 2) * .16, -.22 + (i // 2) * .16, .30), 'h', .05, .16, 'cream', 10, r2=.035)
    tube(m, (-1.24, .30, .02), 'h', .14, .44, 'cream', 14); ball(m, (-1.24, .30, .46), (.14, .14, .08), 'cream', (0, 0, 1, 1), 14, 7)

def paint():
    rng = np.random.default_rng(6)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.72, .74, .76))
    a *= (.80 + .26 * noise(512, 1024, [(80, 1), (8, .5), (3, .35)], 2))[..., None]
    a[430:] *= np.linspace(1, .6, 82)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 512):
        d.rectangle((x + 20, 20, x + 492, 236), outline=(100, 104, 108), width=3)
        for i in range(8): d.line((x + 60, 55 + i * 9, x + 220, 55 + i * 9), fill=(80, 84, 88), width=4)
        d.rectangle((x + 290, 45, x + 460, 220), outline=(100, 104, 108), width=3); d.ellipse((x + 450, 120, x + 472, 142), fill=(70, 73, 76))
    d.rectangle((0, 225, 123, 256), fill=(245, 242, 235)); d.rectangle((0, 238, 123, 246), fill=(35, 80, 160))   # the cup
    d.rectangle((0, 256, 1024, 300), fill=(24, 62, 130)); d.text((300, 264), 'COFFEE   TEA   DONUTS', font=font(30), fill=(245, 243, 238))
    for x in (30, 360, 690):
        d.rectangle((x, 320, x + 300, 490), outline=(95, 99, 103), width=3); d.rectangle((x + 130, 335, x + 170, 347), fill=(70, 73, 76))
    d.rectangle((760, 330, 990, 470), fill=(240, 237, 228))
    for i, t in enumerate(['SMALL 1.50', 'LARGE 2.00', 'DONUT 1.25', 'BAGEL 2.50', 'TEA 1.50']): d.text((778, 342 + i * 26), t, font=font(20), fill=(30, 32, 40))
    g = Image.new('RGB', (1024, 512), (60, 48, 38)); e = ImageDraw.Draw(g)
    for y in range(282): e.line((0, 0 + y, 700, y), fill=(int(190 - y * .3), int(165 - y * .28), int(135 - y * .22)))
    cols = [(150, 95, 55), (210, 150, 95), (70, 45, 35), (230, 200, 210), (190, 120, 70), (240, 225, 200)]
    for row in range(3):
        y = 38 + row * 84; e.rectangle((10, y + 62, 690, y + 72), fill=(120, 115, 108))
        for i in range(9):
            x = 28 + i * 74
            for k in range(3):
                cx, cy = x + 30, y + 48 - k * 13; c = cols[(i + row) % 6]
                e.ellipse((cx - 31, cy - 13, cx + 31, cy + 13), fill=c); e.ellipse((cx - 9, cy - 4, cx + 9, cy + 4), fill=(70, 55, 42))
    e.rectangle((716, 0, 820, 110), fill=(200, 70, 50)); e.rectangle((942, 0, 1024, 52), fill=(255, 222, 158))
    e.rectangle((0, 282, 1024, 369), fill=(245, 242, 235)); e.rectangle((0, 282, 1024, 300), fill=(24, 62, 130)); e.rectangle((0, 351, 1024, 369), fill=(24, 62, 130))
    e.text((300, 306), 'FRESH COFFEE', font=font(40), fill=(24, 62, 130))
    u = np.zeros((512, 512, 3), 'f4')
    for i in range(12): u[:, i * 43:(i + 1) * 43] = (.10, .26, .55) if i % 2 == 0 else (.88, .87, .82)
    u *= (.74 + .32 * noise(512, 512, [(50, 1), (9, .5)], 3))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.6, 0, 1) * .55
    return {'flat_coffee_cart': pic, 'glow_coffee_cart': g, 'soft_coffee_canopy': u, 'decal_coffee_shade': sh}

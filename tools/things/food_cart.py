# A rice cart on the sidewalk: stainless box, striped umbrella, a lit serving window and a menu of photographs nobody quite believes.
def build(m):
    F = 'flat_food_cart'; G = 'glow_food_cart'
    m.top(.012, -1.45, 1.45, -.75, .85, 'decal_cart_shade', (0, 0, 1, 1))
    m.box(-.9, .9, -.35, .4, .26, .44, 'dark', scale=.4)
    for s in (-1, 1):   # wheels and legs
        tube(m, (1.12 if s > 0 else -1.21, .18, .34), 'x', .34, .09, 'prop_rubber', 20); tube(m, (1.21 if s > 0 else -1.24, .18, .34), 'x', .17, .03, 'steel', 16)
        rod(m, (s * .92, -.38, .52), (s * .98, -.44, 0), .025, 'steel', 7); m.box(s * .98 - .09, s * .98 + .09, -.52, -.36, 0, .03, 'dark', scale=.2)
    rod(m, (0, .5, .42), (0, 1.15, .30), .028, 'steel', 7); rod(m, (-.25, 1.15, .30), (.25, 1.15, .30), .022, 'steel', 7)
    m.box(-1.12, 1.12, -.52, .52, .42, 1.10, F, faces={'d-': (0, .52, 1, 1), 'd+': (0, 0, .5, .52), 'x+': (.5, 0, 1, .52), 'x-': (.5, 0, 1, .52), 'h+': (0, 0, .2, .2)})
    m.box(-1.16, 1.16, -.56, .56, 1.10, 1.16, 'brushed', scale=.7)
    for i, x in enumerate((-.78, -.28, .22)):   # steam trays
        m.box(x - .21, x + .21, -.48, -.08, 1.16, 1.20, 'steel', scale=.3); m.top(1.205, x - .18, x + .18, -.45, -.11, G, (i / 3, .78, (i + 1) / 3, 1))
    for i, x in enumerate((.58, .70, .82)): tube(m, (x, -.34, 1.16), 'h', .035, .17, G, 10, rr=(i * .12, .62, i * .12 + .1, .78)); tube(m, (x, -.34, 1.33), 'h', .012, .06, 'cream', 8, r2=.004)
    for i in range(8): tube(m, (.55 + (i % 4) * .085, -.12 + (i // 4) * .09, 1.16), 'h', .033, .115, G, 10, rr=((i % 3) * .12, .62, (i % 3) * .12 + .1, .78))
    for i in range(6): m.box(-1.06, -.88, .02, .20, 1.16 + i * .022, 1.185 + i * .022, 'cream', scale=.2)
    for s in (-1, 1):
        m.box(s * 1.10 - .035, s * 1.10 + .035, -.06, .02, 1.16, 2.10, 'steel', scale=.3); m.box(s * 1.10 - .035, s * 1.10 + .035, .44, .52, 1.16, 2.10, 'steel', scale=.3)
        m.side(s * 1.09, -.04, .46, 1.16, 2.10, 'booth_glass', (0, 0, 1, 1), s)
    m.box(-.035, .035, -.06, .02, 1.16, 2.10, 'steel', scale=.3)
    m.front(.48, -1.08, 1.08, 1.16, 2.10, G, (0, 0, 1, .52), -1)
    m.box(-1.14, 1.14, -.08, .54, 2.10, 2.16, 'brushed', scale=.6)
    m.box(-1.02, 1.02, -.10, -.02, 2.16, 2.42, G, faces={'d-': (0, .52, 1, .62), 'h+': (0, .6, .1, .62), 'x+': (0, .6, .1, .62), 'x-': (0, .6, .1, .62), 'd+': (0, .6, .1, .62)})
    for i in range(11): ball(m, (-1.0 + i * .2, -.12, 2.06), (.026, .026, .032), G, (.9, .62, 1, .7), 8, 6)
    tube(m, (1.38, .28, .02), 'h', .16, .48, 'cream', 14); ball(m, (1.38, .28, .50), (.16, .16, .09), 'cream', (0, 0, 1, 1), 14, 7); tube(m, (1.38, .28, .57), 'h', .035, .09, 'steel', 8)
    rod(m, (1.38, .28, .62), (1.12, .35, .75), .014, 'prop_rubber', 6)
    m.box(-1.48, -1.16, -.35, -.03, 0, .32, 'navy', scale=.3); m.box(-1.45, -1.19, -.32, -.06, .32, .36, 'dark', scale=.2)
    tube(m, (0, .18, 1.0), 'h', .028, 2.05, 'steel', 10)   # the umbrella
    n = 16; rim = []
    for i in range(n):
        a = i * math.pi * 2 / n; r = 1.72 if i % 2 == 0 else 1.62; rim.append((r * math.cos(a), .18 + r * math.sin(a), 2.62 + (0 if i % 2 == 0 else .07)))
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]
        m.poly([(0, .18, 3.12), a, b], 'soft_food_umbrella', [(.5, 0), (i / n, 1), ((i + 1) / n, 1)])
        m.poly([(0, .18, 3.10), b, a], 'soft_food_umbrella', [(.5, 0), ((i + 1) / n, 1), (i / n, 1)])
        m.poly([a, (a[0], a[1], a[2] - .17), (b[0], b[1], b[2] - .17), b], 'soft_food_umbrella', [(i / n, .78), (i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, .78)])
        if i % 2 == 0: rod(m, (0, .18, 2.78), a, .009, 'dark', 5)
    ball(m, (0, .18, 3.14), (.045, .045, .07), 'steel', (0, 0, 1, 1), 8, 6)

def _food(d, x, y, w, h, kind, rng):
    d.rectangle((x, y, x + w, y + h), fill=(28, 26, 28)); cx, cy = x + w / 2, y + h / 2
    d.ellipse((cx - w * .42, cy - h * .36, cx + w * .42, cy + h * .40), fill=(232, 230, 224)); d.ellipse((cx - w * .36, cy - h * .30, cx + w * .36, cy + h * .34), fill=(214, 178, 102))
    cols = [(150, 88, 42), (196, 120, 52), (90, 120, 52), (190, 52, 38), (240, 225, 200), (120, 66, 34)]
    for i in range(90):
        a = rng.random() * 6.28; r = rng.random() ** .6; px = cx + np.cos(a) * r * w * .33; py = cy + np.sin(a) * r * h * .28; s = 3 + rng.random() * 7
        d.ellipse((px - s, py - s * .6, px + s, py + s * .6), fill=cols[(i + kind) % len(cols)])
    for i in range(7): d.line((cx - w * .3 + i * w * .1, cy - h * .25, cx - w * .2 + i * w * .09, cy + h * .28), fill=(245, 240, 228), width=3)

def paint():
    rng = np.random.default_rng(4)
    pic = Image.new('RGB', (1024, 512), (168, 172, 176))
    a = np.asarray(pic).astype('f4') / 255; a *= (.78 + .3 * noise(512, 1024, [(70, 1), (9, .5), (3, .3)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 512):   # back and sides
        d.rectangle((x + 18, 18, x + 494, 250), outline=(90, 94, 98), width=3)
        for i in range(9): d.line((x + 60, 60 + i * 9, x + 230, 60 + i * 9), fill=(70, 74, 78), width=4)
        d.rectangle((x + 300, 45, x + 460, 225), outline=(95, 99, 103), width=3); d.rectangle((x + 315, 120, x + 345, 132), fill=(60, 63, 66))
        d.rectangle((x + 55, 180, x + 150, 225), fill=(226, 224, 214)); d.text((x + 66, 188), 'A', font=font(34), fill=(30, 90, 160))
    d.rectangle((0, 266, 1024, 512), fill=(38, 42, 52))   # the menu
    for i, n in enumerate(['CHICKEN OVER RICE', 'LAMB OVER RICE', 'FALAFEL', 'GYRO', 'MIXED PLATTER']):
        x = 14 + i * 202; _food(d, x, 282, 188, 132, i, rng)
        d.rectangle((x, 414, x + 188, 478), fill=(240, 236, 226)); d.text((x + 8, 420), n, font=font(16), fill=(25, 25, 28)); d.text((x + 8, 446), '$%d.00' % (9 + i % 3), font=font(24), fill=(178, 32, 28))
        d.rectangle((x + 70, 274, x + 118, 290), fill=(210, 200, 170))
    d.rectangle((0, 486, 1024, 512), fill=(52, 50, 48))
    g = Image.new('RGB', (1024, 512), (40, 30, 24)); e = ImageDraw.Draw(g)
    for y in range(266): e.line((0, y, 1024, y), fill=(int(130 - y * .25), int(90 - y * .16), int(52 - y * .08)))
    for row, y in enumerate((55, 125)):
        e.rectangle((20, y + 42, 1004, y + 50), fill=(70, 66, 62))
        for i in range(26):
            x = 35 + i * 38; c = [(190, 60, 40), (230, 180, 70), (80, 140, 80), (220, 220, 210), (60, 90, 170)][(i + row * 2) % 5]
            e.rectangle((x, y + 8, x + 24, y + 42), fill=c); e.rectangle((x + 7, y, x + 17, y + 9), fill=(200, 200, 195))
    e.rectangle((60, 205, 430, 262), fill=(52, 50, 48))
    for i in range(12): e.ellipse((80 + i * 28, 200 + (i % 3) * 8, 110 + i * 28, 228 + (i % 3) * 8), fill=(170, 105, 55))
    e.rectangle((560, 190, 990, 262), fill=(215, 210, 200)); e.text((580, 200), 'WHITE SAUCE?  HOT SAUCE?', font=font(27), fill=(30, 30, 34)); e.text((580, 234), 'SODA   WATER   TEA', font=font(23), fill=(150, 40, 35))
    e.rectangle((0, 266, 1024, 318), fill=(178, 32, 28))
    for i in range(24): e.ellipse((12 + i * 43, 270, 26 + i * 43, 284), fill=(255, 214, 120)); e.ellipse((12 + i * 43, 300, 26 + i * 43, 314), fill=(255, 214, 120))
    e.text((260, 278), 'HOT RICE  -  FALAFEL  -  GYRO', font=font(32), fill=(255, 238, 190))
    for i, c in enumerate([(200, 50, 40), (240, 235, 220), (60, 150, 80), (240, 180, 50)]): e.rectangle((i * 123, 318, i * 123 + 102, 400), fill=c)
    e.rectangle((920, 318, 1024, 360), fill=(255, 220, 150))
    for i in range(3): _food(e, i * 342, 400, 340, 112, i + 2, rng)
    u = np.zeros((512, 512, 3), 'f4')
    for i in range(16): u[:, i * 32:(i + 1) * 32] = (.92, .68, .10) if i % 2 == 0 else (.10, .28, .58)
    u *= (.72 + .34 * noise(512, 512, [(60, 1), (10, .5)], 9))[..., None]; u[400:] *= .82
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.6, 0, 1) * .55
    return {'flat_food_cart': pic, 'glow_food_cart': g, 'soft_food_umbrella': u, 'decal_cart_shade': sh}

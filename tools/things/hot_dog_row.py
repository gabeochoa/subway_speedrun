# Three hot dog carts in a row, umbrellas up, pretzels in the glass and steam going up into the light.
def _cart(m, x, kind):
    F = 'flat_hotdog_carts'; G = 'glow_hotdog_carts'
    for s in (-1, 1):
        tube(m, (x + (1.02 if s > 0 else -1.11), .16, .32), 'x', .32, .09, 'prop_rubber', 18)
        rod(m, (x + s * .88, -.36, .5), (x + s * .94, -.42, 0), .024, 'steel', 7)
    m.box(x - 1.05, x + 1.05, -.50, .50, .40, 1.10, F, faces={'d-': (kind / 3, .45, kind / 3 + .33, 1), 'd+': (0, 0, .33, .45), 'x+': (.33, 0, .66, .45), 'x-': (.33, 0, .66, .45), 'h+': (0, 0, .2, .2)})
    m.box(x - 1.09, x + 1.09, -.54, .54, 1.10, 1.16, 'brushed', scale=.7)
    # the glass box of pretzels and knishes, the steam trays, the bottles
    m.front(-.02, x - 1.0, x - .15, 1.16, 1.78, G, (0, 0, .5, .72), -1)
    slab(m, (x - 1.02, -.46, 1.16), (.90, 0, 0), (0, .44, .62), (0, .012, -.012), G, (0, 0, .5, .72), skip='lrtu')
    for i in range(3):
        cx = x + .08 + i * .34
        m.box(cx - .14, cx + .14, -.46, -.06, 1.16, 1.22, 'steel', scale=.3)
        disc(m, (cx, -.26, 1.24), .13, 'steel', (0, 0, 1, 1), 16) if i != 1 else m.top(1.225, cx - .12, cx + .12, -.44, -.08, G, (.6, .72, .8, 1))
        if i != 1: ball(m, (cx, -.26, 1.28), (.035, .035, .03), 'dark', (0, 0, 1, 1), 8, 6)
    for i in range(7): tube(m, (x + .18 + i * .13, .34, 1.16), 'h', .038, .20, G, 10, rr=(.5 + i * .06, .72, .56 + i * .06, 1))
    for i in range(10): tube(m, (x - .95 + i * .09, .36, 1.16), 'h', .033, .12, G, 9, rr=(.5 + (i % 4) * .1, .72, .6 + (i % 4) * .1, 1))
    m.box(x - 1.0, x + 1.0, .42, .52, 1.16, 2.05, G, faces={'d-': (0, 0, .5, .72), 'h+': (0, .7, .2, .8)})
    m.box(x - .95, x + .95, -.08, 0, 2.02, 2.34, G, faces={'d-': (kind / 3, .82, kind / 3 + .33, 1), 'h+': (0, .82, .2, .9), 'd+': (0, .82, .2, .9)})
    for i in range(10): ball(m, (x - .9 + i * .2, -.12, 1.98), (.028, .028, .034), G, (.92, .72, 1, .85), 8, 6)
    tube(m, (x + 1.30, .28, .02), 'h', .15, .46, 'cream', 14); ball(m, (x + 1.30, .28, .48), (.15, .15, .09), 'cream', (0, 0, 1, 1), 12, 7)
    # the umbrella, striped, with a valance
    tube(m, (x, .16, 1.0), 'h', .028, 2.1, 'steel', 10)
    n = 16; rim = []
    for i in range(n):
        a = i * math.pi * 2 / n; r = 1.78 if i % 2 == 0 else 1.68; rim.append((x + r * math.cos(a), .16 + r * math.sin(a), 2.72 + (0 if i % 2 == 0 else .07)))
    for i in range(n):
        a, b = rim[i], rim[(i + 1) % n]
        m.poly([(x, .16, 3.24), a, b], 'soft_hotdog_umbrellas', [(.5, kind / 3), (i / n, kind / 3 + .33), ((i + 1) / n, kind / 3 + .33)])
        m.poly([(x, .16, 3.22), b, a], 'soft_hotdog_umbrellas', [(.5, kind / 3), ((i + 1) / n, kind / 3 + .33), (i / n, kind / 3 + .33)])
        m.poly([a, (a[0], a[1], a[2] - .18), (b[0], b[1], b[2] - .18), b], 'soft_hotdog_umbrellas', [(i / n, kind / 3 + .25), (i / n, kind / 3 + .33), ((i + 1) / n, kind / 3 + .33), ((i + 1) / n, kind / 3 + .25)])
        if i % 2 == 0: rod(m, (x, .16, 2.88), a, .009, 'dark', 5)

def build(m):
    m.top(.010, -4.6, 4.6, -1.2, 1.2, 'decal_hotdog_shade', (0, 0, 1, 1))
    _cart(m, -3.1, 0); _cart(m, 0, 1); _cart(m, 3.1, 2)
    m.box(4.55, 4.95, -.4, 0, 0, .82, 'dark', scale=.4)   # the trash can that goes with them

def paint():
    rng = np.random.default_rng(9)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.70, .72, .74)); a *= (.80 + .32 * noise(512, 1024, [(60, 1), (9, .5)], 4))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for i, (name, c) in enumerate([('HOT DOGS', (210, 30, 40)), ('PRETZELS', (30, 80, 180)), ('KNISHES', (20, 140, 110))]):
        x = i * 341; d.rectangle((x, 230, x + 341, 512), fill=c)
        d.text((x + 24, 258), name, font=font(58), fill=(255, 250, 238))
        d.text((x + 24, 344), 'COLD DRINKS', font=font(36), fill=(255, 230, 180))
        for k in range(5):
            cx, cy = x + 60 + k * 58, 450
            d.ellipse((cx - 30, cy - 16, cx + 30, cy + 16), fill=(240, 205, 150)); d.line((cx - 26, cy, cx + 26, cy), fill=(170, 80, 50), width=10); d.line((cx - 22, cy - 3, cx + 22, cy - 3), fill=(250, 200, 50), width=4)
    g = Image.new('RGB', (1024, 512), (80, 62, 44)); e = ImageDraw.Draw(g)
    for y in range(369): e.line((0, y, 512, y), fill=(int(240 - y * .2), int(206 - y * .18), int(160 - y * .15)))
    for row in range(3):
        y = 46 + row * 108; e.rectangle((14, y + 78, 498, y + 90), fill=(110, 96, 80))
        for i in range(7):
            cx = 56 + i * 66
            e.ellipse((cx - 30, y, cx + 30, y + 78), outline=(176, 118, 66), width=15)   # pretzels
            e.line((cx - 24, y + 66, cx + 24, y + 18), fill=(176, 118, 66), width=12); e.line((cx + 24, y + 66, cx - 24, y + 18), fill=(176, 118, 66), width=12)
            for k in range(12):
                px = cx - 28 + rng.random() * 52; py = y + rng.random() * 66; e.ellipse((px, py, px + 5, py + 4), fill=(250, 248, 240))
    for i, c in enumerate([(220, 50, 40), (250, 200, 50), (60, 160, 80), (240, 240, 235), (50, 100, 200)]): e.rectangle((512 + i * 82, 369, 512 + i * 82 + 70, 512), fill=c)
    for i, t in enumerate(['HOT DOGS', 'PRETZELS', 'KNISHES']):
        x = i * 341; e.rectangle((x, 420, x + 341, 512), fill=[(210, 30, 40), (30, 80, 180), (20, 140, 110)][i])
        e.text((x + 36, 440), t, font=font(54), fill=(255, 250, 238))
    u = np.zeros((512, 512, 3), 'f4')
    cols = [((.85, .10, .16), (.95, .78, .12)), ((.10, .28, .70), (.95, .85, .20)), ((.06, .55, .46), (.95, .95, .92))]
    for k, (c1, c2) in enumerate(cols):
        for i in range(16): u[k * 170:(k + 1) * 170, i * 32:(i + 1) * 32] = c1 if i % 2 == 0 else c2
    u *= (.78 + .36 * noise(512, 512, [(50, 1), (9, .5)], 7))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_hotdog_carts': pic, 'glow_hotdog_carts': g, 'soft_hotdog_umbrellas': u, 'decal_hotdog_shade': sh}

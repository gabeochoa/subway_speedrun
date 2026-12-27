# A city bus, twelve metres of it: lit windows with people sitting in them, a route box, and doors that stay shut because this is not its stop.
def build(m):
    F = 'flat_city_bus'; G = 'glow_city_bus'
    # it runs along d with the front toward -d
    m.box(-1.28, 1.28, -6.0, 6.0, .28, .72, 'dark', scale=.6)          # the skirt and the shadow under it
    m.top(.012, -1.42, 1.42, -6.2, 6.2, 'decal_bus_shade', (0, 0, 1, 1))
    m.box(-1.28, 1.28, -6.0, 6.0, .66, 1.28, F, faces={'x+': (0, .56, 1, 1), 'x-': (0, .56, 1, 1), 'd-': (0, 0, .22, .30), 'd+': (.22, 0, .44, .30)})
    m.box(-1.29, 1.29, -6.0, 6.0, 1.28, 2.42, G, faces={'x+': (0, 0, 1, .62), 'x-': (0, 0, 1, .62), 'd-': (0, .62, .24, 1), 'd+': (.24, .62, .48, 1)})
    m.box(-1.24, 1.24, -5.96, 5.96, 2.42, 2.92, F, faces={'x+': (.5, .05, 1, .20), 'x-': (.5, .05, 1, .20), 'd-': (0, .30, .22, .58), 'd+': (.22, .30, .44, .58), 'h+': (.5, 0, 1, .3)})
    m.box(-.85, .85, -2.6, 2.8, 2.92, 3.10, 'cream', scale=.6)          # the air conditioning pod
    for d in (-2.2, -.6, 1.0, 2.4): m.box(-.7, .7, d, d + .5, 3.10, 3.13, 'dark', scale=.3)
    for s in (-1, 1):
        rod(m, (s * 1.28, -5.95, 2.30), (s * 1.52, -6.25, 2.42), .018, 'dark', 7)   # mirrors
        m.box(s * 1.52 - .035, s * 1.52 + .035, -6.30, -6.20, 2.08, 2.46, 'dark', scale=.2)
    for s in (-1, 1):
        for d in (-4.05, 3.55):  # wheel wells with lips; the wheels themselves turn
            ring_ = [(s * 1.295, d + .62 * math.cos(a), .52 + .62 * math.sin(a)) for a in [i * math.pi / 14 for i in range(29)]]
            m.capped(ring_, 'dark', (0, 0, 1, 1), up=s > 0)
            pts = [(s * 1.31, d + .63 * math.cos(a), .52 + .63 * math.sin(a)) for a in [i * math.pi / 14 for i in range(15)]]
            for a, b in zip(pts, pts[1:]): rod(m, a, b, .022, 'dark', 6)
        m.box(s * 1.30 - .012, s * 1.30 + .012, -5.95, 5.95, .62, .70, 'dark', scale=.3)   # rub rail
        for k in range(10): m.box(s * 1.30 - .014, s * 1.30 + .014, -5.4 + k * 1.18, -5.32 + k * 1.18, 1.26, 2.44, 'dark', scale=.2)
        for d in (-5.7, -2.0, 1.2, 4.8): m.box(s * 1.295 - .008, s * 1.295 + .008, d, d + .025, .34, 1.26, 'dark', scale=.2)
    for d0 in (-5.55, .55):  # the two doors, on the curb side, glass with a centre post and a step
        m.box(-1.315, -1.285, d0, d0 + 1.18, .30, 2.38, 'dark', scale=.3)
        for k in range(2):
            m.box(-1.33, -1.31, d0 + .06 + k * .58, d0 + .54 + k * .58, .82, 2.30, G, faces={'x-': (.02, .05, .10, .58)})
            m.box(-1.33, -1.31, d0 + .06 + k * .58, d0 + .54 + k * .58, .36, .76, 'cream', scale=.4)
        m.box(-1.34, -1.30, d0 + .57, d0 + .62, .30, 2.38, 'steel', scale=.2)
        m.box(-1.38, -1.24, d0 + .04, d0 + 1.14, .16, .30, 'dark', scale=.3)
    for s in (-1, 1):  # wipers, parked at the bottom of the screen
        rod(m, (s * .18, -6.06, 1.34), (s * .78, -6.06, 1.48), .014, 'dark', 6)
    for k in range(5):  # the bike rack, empty and folded up
        rod(m, (-.75 + k * .375, -6.22, .45), (-.75 + k * .375, -6.22, 1.05), .020, 'steel', 7)
    for h in (.45, .75, 1.05): rod(m, (-.78, -6.22, h), (.78, -6.22, h), .020, 'steel', 7)
    m.front(-6.13, -.18, .18, .72, .90, 'cream', (0, 0, 1, 1), -1)
    tube(m, (-.85, 6.10, .24), 'd', .055, .16, 'steel', 10)
    for x in (-.92, .92):
        ball(m, (x, -6.04, .92), (.17, .05, .11), G, (.86, .62, 1, .8), 12, 8)
        m.box(x - .16, x + .16, 5.98, 6.06, .95, 1.35, G, faces={'d+': (.72, .62, .86, .85), 'h+': (.72, .62, .86, .7)})
    m.box(-1.28, 1.28, -6.10, -6.0, .34, .66, 'dark', scale=.4); m.box(-1.28, 1.28, 6.0, 6.08, .34, .66, 'dark', scale=.4)
    m.box(-.78, .78, -6.05, -6.0, 2.50, 2.86, G, faces={'d-': (.48, .62, .86, .82), 'h+': (.48, .62, .6, .7)})   # the route box

def paint():
    rng = np.random.default_rng(11)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.82, .84, .85))
    a *= (.80 + .30 * noise(512, 1024, [(60, 1), (10, .5), (3, .4)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    # the stripe along the side, wheel arches, grime, an ad nobody will read
    d.rectangle((0, 296, 1024, 356), fill=(18, 62, 130)); d.rectangle((0, 356, 1024, 372), fill=(240, 190, 60))
    d.rectangle((0, 400, 1024, 420), fill=(90, 92, 94))
    for x in (158, 816): d.ellipse((x - 50, 372, x + 50, 512), fill=(26, 27, 29))
    d.rectangle((340, 300, 700, 412), fill=(240, 238, 232))
    d.rectangle((340, 300, 700, 340), fill=(200, 90, 40)); d.text((380, 352), 'WARM SOCKS', font=font(40), fill=(40, 42, 48)); d.text((380, 392), 'FOR COLD PLATFORMS', font=font(19), fill=(110, 112, 118))
    d.text((60, 436), '5417', font=font(34), fill=(40, 44, 52))
    for x in range(0, 1024, 86): d.line((x, 420, x, 512), fill=(150, 152, 155), width=3)
    for i in range(700):
        x, y = rng.random() * 1024, 380 + rng.random() * 132; d.ellipse((x, y, x + 9, y + 4), fill=(92, 90, 86))
    d.rectangle((0, 0, 225, 300), fill=(215, 218, 220)); d.rectangle((225, 0, 450, 300), fill=(205, 208, 210))
    d.rectangle((18, 170, 208, 235), fill=(40, 44, 48)); d.rectangle((60, 240, 165, 275), fill=(240, 240, 238)); d.text((76, 248), '5417', font=font(26), fill=(30, 34, 42))
    g = Image.new('RGB', (1024, 512), (36, 38, 42)); e = ImageDraw.Draw(g)
    # windows: warm inside, seats, and people sitting in about half of them
    for i in range(9):
        x = 18 + i * 112
        e.rectangle((x, 28, x + 94, 300), fill=(92, 86, 78))
        for y in range(28, 300, 6): e.line((x, y, x + 94, y), fill=(int(104 - (y - 28) * .12), int(96 - (y - 28) * .11), int(84 - (y - 28) * .09)), width=6)
        e.rectangle((x, 28, x + 94, 60), fill=(250, 240, 214))         # the light strip
        for k, dx in enumerate((8, 50)):
            e.rectangle((x + dx, 224, x + dx + 38, 300), fill=(38, 52, 82))   # seats
            if (i * 2 + k) % 5 in (0, 1, 3):
                c = [(38, 36, 40), (62, 40, 40), (36, 48, 46), (76, 64, 52), (42, 42, 62)][(i + k) % 5]
                cx = x + dx + 19
                e.polygon([(cx - 20, 300), (cx - 16, 182), (cx + 16, 182), (cx + 20, 300)], fill=c)
                e.ellipse((cx - 11, 138, cx + 11, 178), fill=[(150, 112, 92), (104, 76, 62), (178, 142, 116), (84, 64, 56)][(i + k) % 4])
                e.pieslice((cx - 12, 132, cx + 12, 172), 180, 360, fill=(34, 30, 30))   # hair or a hat, faces stay blurred
                e.rectangle((x + dx, 252, x + dx + 38, 300), fill=(38, 52, 82))
                if (i + k) % 2: e.rectangle((cx + 6, 214, cx + 17, 238), fill=(200, 222, 235))   # a phone
        e.rectangle((x + 44, 28, x + 50, 300), fill=(40, 42, 46))
        e.rectangle((x, 150, x + 94, 158), fill=(120, 118, 112))
    for i in range(9):
        x = 18 + i * 112; e.polygon([(x+72,28),(x+88,28),(x+62,300),(x+50,300)], fill=(130,142,152)); e.rectangle((x,28,x+94,44), fill=(240,232,208))
    e.rectangle((0, 0, 1024, 24), fill=(36, 38, 42)); e.rectangle((0, 300, 1024, 318), fill=(36, 38, 42))
    # front and back glass, the route box, lights
    e.rectangle((0, 318, 246, 512), fill=(226, 202, 164)); e.rectangle((112, 318, 132, 512), fill=(36, 38, 42))
    e.ellipse((36, 400, 96, 470), outline=(40, 42, 46), width=7)      # the wheel
    e.ellipse((150, 380, 186, 420), fill=(74, 60, 54)); e.polygon([(140, 512), (148, 430), (192, 430), (200, 512)], fill=(44, 62, 96))
    e.rectangle((246, 318, 492, 512), fill=(60, 58, 60)); e.rectangle((300, 340, 440, 430), fill=(200, 178, 140))
    e.rectangle((492, 318, 880, 420), fill=(16, 14, 12))
    for i, ch in enumerate('M14A  CROSSTOWN'):
        if ch != ' ': e.text((516 + i * 24, 348), ch, font=font(34), fill=(255, 170, 40))
    e.rectangle((736, 318, 880, 436), fill=(190, 30, 26)); e.rectangle((880, 318, 1024, 410), fill=(255, 240, 200))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .6
    return {'flat_city_bus': pic, 'glow_city_bus': g.filter(ImageFilter.GaussianBlur(2.2)), 'decal_bus_shade': sh}

def hear():
    r = np.random.default_rng(21); n = 48000 * 9; t = np.arange(n) / 48000
    def shaped(x, lo, hi):
        f = np.fft.rfftfreq(len(x), 1 / 48000); spec = np.fft.rfft(x)
        gain = np.clip(f / lo, 0, 1) * np.clip(1 - (f - hi) / hi, 0, 1)
        y = np.fft.irfft(spec * gain, len(x)); return y / np.abs(y).max()
    env = np.exp(-((t - 4.5) / 2.2) ** 2)
    out = (shaped(r.normal(0, 1, n), 35, 260) * .9 + shaped(r.normal(0, 1, n), 400, 2600) * .28) * env
    out += np.sin(2 * np.pi * (58 - 10 * np.clip((t - 4.5) / 2, -1, 1)) * t) * env * .22    # the diesel
    out += np.sin(2 * np.pi * 116 * t) * env * .07
    k = int(48000 * 5.6); out[k:k + 9000] += shaped(r.normal(0, 1, 9000), 1500, 7000) * np.exp(-np.arange(9000) / 2600) * .5   # the air brakes
    return {'city_bus.wav': out * .9}

def wheel(m):
    tube(m, (-.14, 0, 0), 'x', .51, .28, 'prop_rubber', 30)
    for s in (-1, 1):
        ring_ = [(s * .145, .50 * math.cos(a), .50 * math.sin(a)) for a in [i * math.pi / 15 for i in range(31)]]
        m.capped(ring_, 'prop_rubber', (0, 0, 1, 1), up=s > 0)
        tube(m, (s * .07, 0, 0), 'x', .285, s * .045, 'steel', 26)
        tube(m, (s * .10, 0, 0), 'x', .13, s * .06, 'dark', 18)
        for k in range(10):
            a = k * math.pi / 5
            tube(m, (s * .145, .19 * math.cos(a), .19 * math.sin(a)), 'x', .035, s * .03, 'dark', 8)
            tube(m, (s * .155, .085 * math.cos(a + .3), .085 * math.sin(a + .3)), 'x', .020, s * .025, 'steel', 6)
    return []
PIECES = {'bus_wheel': wheel}

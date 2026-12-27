# A doorman canopy over a building entrance: canvas on brass, the address on it, lanterns and a carpet.
def build(m):
    F = 'flat_doorman_canvas'; G = 'glow_doorman'
    # the entrance behind it: stone surround, brass doors, somebody's desk inside
    m.box(-1.85, 1.85, .30, .62, 0, 3.55, 'flat_doorman_stone', faces={'d-': (0, 0, 1, .72), 'x+': (0, .72, .4, 1), 'x-': (0, .72, .4, 1), 'h+': (0, .72, .4, .9)})
    m.front(.28, -1.15, 1.15, 0, 3.0, G, (0, 0, .78, 1), -1)
    for x in (-1.15, 0, 1.15): m.box(x - .045, x + .045, .20, .32, 0, 3.0, 'shiny_doorman_brass', scale=.3)
    m.box(-1.15, 1.15, .20, .32, 2.92, 3.04, 'shiny_doorman_brass', scale=.3)
    for s in (-1, 1): rod(m, (s * .16, .16, .85), (s * .16, .16, 1.45), .022, 'shiny_doorman_brass', 9)
    # the canopy
    for s in (-1, 1):
        tube(m, (s * 1.55, -3.05, 0), 'h', .038, 2.72, 'shiny_doorman_brass', 12)
        ball(m, (s * 1.55, -3.05, 2.80), (.07, .07, .07), 'shiny_doorman_brass', (0, 0, 1, 1), 12, 9)
        tube(m, (s * 1.55, -3.05, 0), 'h', .15, .07, 'shiny_doorman_brass', 14, r2=.10)
        rod(m, (s * 1.55, -3.05, 2.66), (s * 1.55, .30, 3.28), .022, 'shiny_doorman_brass', 8)
    secs = []
    for i in range(13):
        a = math.pi * i / 12
        secs.append([(math.cos(a) * 1.62, -3.12, 2.68 + math.sin(a) * .78), (math.cos(a) * 1.62, .34, 2.98 + math.sin(a) * .78)])
    loft(m, secs, [(F, (0, 0, 1, .7), None)], [i / 12 for i in range(13)], closed=False, smooth=True)
    for i in range(13):   # the scalloped edge, with the address band over it
        a = math.pi * i / 12; x, h = math.cos(a) * 1.62, 2.68 + math.sin(a) * .78
        if i < 12:
            b = math.pi * (i + 1) / 12
            m.poly([(x, -3.14, h), (math.cos(b) * 1.62, -3.14, 2.68 + math.sin(b) * .78), (math.cos(b) * 1.62, -3.14, 2.34 + math.sin(b) * .78), (x, -3.14, h - .34)], F,
                   [(i / 12, .7), ((i + 1) / 12, .7), ((i + 1) / 12, 1), (i / 12, 1)])
    for s in (-1, 1):   # lanterns
        rod(m, (s * 1.95, .28, 3.05), (s * 1.95, -.22, 3.05), .018, 'dark', 7)
        m.box(s * 1.95 - .15, s * 1.95 + .15, -.37, -.07, 2.52, 3.02, G, faces={'d-': (.78, 0, 1, .6), 'x+': (.78, 0, 1, .6), 'x-': (.78, 0, 1, .6), 'h+': (.78, 0, 1, .2)})
        tube(m, (s * 1.95, -.22, 3.02), 'h', .20, .14, 'dark', 4, r2=.04)
    m.box(-1.05, 1.05, -3.35, .30, .005, .035, 'soft_doorman_carpet', faces={'h+': (0, 0, 1, 1), 'd-': (0, .9, 1, 1)})
    for s in (-1, 1):
        m.box(s * 2.15 - .34, s * 2.15 + .34, -3.25, -2.60, 0, .58, 'flat_doorman_stone', faces={'d-': (0, .4, .5, 1), 'h+': (0, 0, .5, .4), 'x+': (0, .4, .5, 1), 'x-': (0, .4, .5, 1)})
        for k in range(4): ball(m, (s * 2.15, -2.92, .78 + k * .22), (.34 - k * .06, .30 - k * .05, .22), 'soft_doorman_fir', (0, 0, 1, 1), 14, 9, wobble=.30, seed=k * 9 + (0 if s < 0 else 60), flat=.4)

def paint():
    rng = np.random.default_rng(5)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.10, .24, .20))
    a *= (.76 + .40 * noise(512, 1024, [(56, 1), (10, .5)], 4))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in range(0, 1024, 86): d.line((x, 0, x, 358), fill=(18, 46, 40), width=5)
    d.rectangle((0, 358, 1024, 512), fill=(16, 44, 38))
    d.line((0, 368, 1024, 368), fill=(210, 178, 110), width=6); d.line((0, 492, 1024, 492), fill=(210, 178, 110), width=6)
    d.text((392, 392), '200', font=font(84), fill=(246, 236, 210))
    g = Image.new('RGB', (512, 512), (90, 70, 50)); e = ImageDraw.Draw(g)
    for y in range(512): e.line((0, y, 400, y), fill=(int(238 - y * .14), int(204 - y * .15), int(158 - y * .14)))
    e.rectangle((40, 300, 360, 512), fill=(96, 74, 58))          # the desk
    e.rectangle((60, 330, 340, 380), fill=(140, 112, 82))
    e.ellipse((176, 210, 224, 266), fill=(80, 64, 58)); e.polygon([(150, 320), (168, 262), (232, 262), (250, 320)], fill=(40, 46, 66))   # the doorman, sitting
    e.rectangle((286, 270, 340, 300), fill=(240, 240, 236))
    for x in (70, 330): e.ellipse((x - 34, 54, x + 34, 122), fill=(255, 240, 200))
    e.rectangle((400, 0, 512, 308), fill=(255, 226, 170))
    s = np.ones((256, 512, 3), 'f4') * np.array((.62, .60, .57)); s *= (.78 + .36 * noise(256, 512, [(44, 1), (10, .6)], 6))[..., None]
    sp = Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')); sd = ImageDraw.Draw(sp)
    for x in range(0, 512, 128): sd.line((x, 0, x, 256), fill=(96, 94, 90), width=6)
    f = np.zeros((256, 256, 3), 'f4'); f[:] = (.035, .10, .055); fp = Image.fromarray((f * 255).astype('u1')); fd = ImageDraw.Draw(fp)
    for i in range(2600):
        x, y = rng.random() * 256, rng.random() * 256; t = rng.random()
        fd.line((x, y, x + (rng.random() - .5) * 13, y + 7), fill=(int(18 + t * 40), int(58 + t * 78), int(34 + t * 42)), width=2)
    c = np.ones((128, 128, 3), 'f4') * np.array((.42, .08, .12)); c *= (.72 + .46 * noise(128, 128, [(26, 1), (7, .6)], 2))[..., None]
    return {'flat_doorman_canvas': pic, 'glow_doorman': g, 'flat_doorman_stone': sp, 'soft_doorman_fir': fp, 'soft_doorman_carpet': c,
            'shiny_doorman_brass': np.ones((128, 128, 3), 'f4') * np.array((.72, .58, .30))}

# Outdoor cafe tables in December: heat lamps doing their best, chairs nobody is sitting in, planters for a fence.
def _chair(m, x, d, turn):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, h: (x + a * c - b * s, d + a * s + b * c, h)
    for a in (-.20, .20):
        for b in (-.20, .20): rod(m, at(a, b, 0), at(a * .92, b * .92, .46), .014, 'dark', 7)
    slab(m, at(-.23, -.23, .46), (.46 * c, .46 * s, 0), (0, 0, .035), (-.46 * s, .46 * c, 0), 'flat_cafe_wicker', (0, 0, 1, 1))
    for a in (-.21, .21): rod(m, at(a, .22, .46), at(a, .27, .92), .014, 'dark', 7)
    slab(m, at(-.23, .25, .66), (.46 * c, .46 * s, 0), (0, .04 * c, .28), (-.03 * s, .03 * c, 0), 'flat_cafe_wicker', (0, 0, 1, 1))

def build(m):
    m.top(.010, -2.6, 2.6, -1.3, 1.3, 'decal_cafe_shade', (0, 0, 1, 1))
    for i, x in enumerate((-1.7, 0, 1.7)):
        tube(m, (x, 0, 0), 'h', .30, .035, 'dark', 18); tube(m, (x, 0, .03), 'h', .035, .70, 'dark', 10)
        tube(m, (x, 0, .73), 'h', .46, .035, 'flat_cafe_marble', 24)
        tube(m, (x + .12, -.08, .765), 'h', .045, .07, 'cream', 12, r2=.055)      # a cup left behind
        disc(m, (x + .12, -.08, .77), .085, 'cream', (0, 0, 1, 1), 14)
        m.box(x - .24, x - .06, .10, .24, .765, .79, 'flat_cafe_menu', faces={'h+': (0, 0, 1, 1)})
        tube(m, (x - .05, -.22, .765), 'h', .035, .12, 'glow_cafe_lamps', 10)     # the candle
        _chair(m, x - .75, .15, 1.35 + i * .3); _chair(m, x + .78, -.12, -1.75 - i * .2)
        if i != 1: _chair(m, x + .1, .82, 3.0)
    for x in (-.85, .85):   # heat lamps: a tank, a pole, a hat, and the glow under it
        tube(m, (x, .55, 0), 'h', .24, .72, 'flat_cafe_wicker', 16, rr=(.6, 0, 1, .5))
        tube(m, (x, .55, .72), 'h', .028, 1.35, 'steel', 10)
        tube(m, (x, .55, 1.98), 'h', .13, .18, 'dark', 14)
        disc(m, (x, .55, 2.02), .125, 'glow_cafe_lamps', (0, 0, 1, 1), 14, up=False)
        tube(m, (x, .55, 2.14), 'h', .46, .16, 'steel', 20, r2=.07)
    for x in (-2.45, 2.45):   # planters for a fence, evergreen in them
        m.box(x - .22, x + .22, -1.05, 1.05, 0, .52, 'flat_cafe_wicker', faces={'d-': (.6, 0, 1, .5), 'x+': (.6, 0, 1, .5), 'x-': (.6, 0, 1, .5), 'h+': (.6, .4, 1, .5)})
        for i in range(7):
            d = -.9 + i * .3
            for k in range(3): ball(m, (x + (k - 1) * .07, d, .68 + k * .16), (.19 - k * .045, .17 - k * .04, .16), 'soft_cafe_fir', (0, 0, 1, 1), 12, 7, wobble=.28, seed=i * 9 + k + (0 if x < 0 else 80), flat=.4)
    # an umbrella, shut for the winter
    tube(m, (0, .95, 0), 'h', .30, .05, 'dark', 14); tube(m, (0, .95, 0), 'h', .026, 2.6, 'wood', 10)
    tube(m, (0, .95, 1.15), 'h', .16, 1.35, 'soft_cafe_canvas', 14, r2=.035)
    ball(m, (0, .95, 2.58), (.04, .04, .07), 'wood', (0, 0, 1, 1), 8, 6)

def paint():
    rng = np.random.default_rng(3)
    w = Image.new('RGB', (512, 256), (58, 52, 48)); d = ImageDraw.Draw(w)
    for y in range(0, 256, 14):
        for x in range(0, 512, 14): d.rectangle((x, y, x + 12, y + 12), fill=(150, 128, 96) if (x // 14 + y // 14) % 2 else (112, 94, 70))
    d.rectangle((308, 0, 512, 128), fill=(46, 48, 52))
    a = np.ones((256, 256, 3), 'f4') * .90
    n = noise(256, 256, [(60, 1), (14, .6)], 5); a *= (.86 + .2 * n)[..., None]
    mar = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); e = ImageDraw.Draw(mar)
    for i in range(16):
        x, y = rng.random() * 256, rng.random() * 256
        e.line([(x + k * 18, y + 22 * np.sin(k + i)) for k in range(8)], fill=(150, 152, 160), width=2)
    e.ellipse((30, 170, 96, 236), outline=(170, 150, 130), width=4)   # a ring somebody left
    menu = Image.new('RGB', (128, 128), (246, 244, 238)); mm = ImageDraw.Draw(menu)
    mm.text((18, 10), 'CAFE', font=font(28), fill=(60, 44, 34))
    for y in range(52, 120, 12): mm.line((16, y, 112, y), fill=(130, 132, 136), width=3)
    g = np.ones((128, 128, 3), 'f4') * np.array((1.0, .62, .28))
    f = np.zeros((256, 256, 3), 'f4'); f[:] = (.04, .11, .06); fp = Image.fromarray((f * 255).astype('u1')); fd = ImageDraw.Draw(fp)
    for i in range(2400):
        x, y = rng.random() * 256, rng.random() * 256; t = rng.random()
        fd.line((x, y, x + (rng.random() - .5) * 12, y + 6), fill=(int(20 + t * 36), int(62 + t * 70), int(36 + t * 38)), width=2)
    cv = np.ones((128, 128, 3), 'f4') * np.array((.16, .28, .24)); cv *= (.74 + .42 * noise(128, 128, [(30, 1), (7, .6)], 2))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_cafe_wicker': w, 'flat_cafe_marble': mar, 'flat_cafe_menu': menu, 'glow_cafe_lamps': g, 'soft_cafe_fir': fp, 'soft_cafe_canvas': cv, 'decal_cafe_shade': sh}

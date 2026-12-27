# A big drum fan by the wall with its orange cable taped down, because the hall gets hot.
def build(m):
    c = (0, 0, .52); R = .46
    # drum shell, rolled edges, cage both sides, blades and motor
    tube(m, (0, -.16, .52), 'd', R, .32, 'flat_drum_fan', 28, rr=(0, 0, .5, 1))
    for d in (-.16, .16):
        for i in range(28):
            a, b = i / 28 * 6.283, (i+1) / 28 * 6.283
            rod(m, (math.cos(a)*R, d, .52 + math.sin(a)*R), (math.cos(b)*R, d, .52 + math.sin(b)*R), .012, 'flat_drum_fan', 6, rr=(0,0,.5,1))
        for r in (.38, .29, .20, .11):
            for i in range(24):
                a, b = i / 24 * 6.283, (i+1) / 24 * 6.283
                rod(m, (math.cos(a)*r, d * 1.06, .52 + math.sin(a)*r), (math.cos(b)*r, d * 1.06, .52 + math.sin(b)*r), .0035, 'steel', 4)
        for i in range(16):
            a = i / 16 * 6.283; rod(m, (math.cos(a)*.06, d * 1.06, .52 + math.sin(a)*.06), (math.cos(a)*.45, d, .52 + math.sin(a)*.45), .0035, 'steel', 4)
    for i in range(3):
        a = i * 2.09 + .5; u = np.array((math.cos(a), 0, math.sin(a))); v = np.array((-math.sin(a), 0, math.cos(a)))
        P = np.array(c) + u * .09 - v * .10 + np.array((0, .05, 0)); W = v * .24 + np.array((0, -.10, 0))
        pts = [tuple(P), tuple(P + u * .33), tuple(P + u * .33 + W * 1.1), tuple(P + W)]
        m.poly(pts, 'flat_drum_fan', corners_uv((.5, 0, 1, .5))); m.poly(pts[::-1], 'flat_drum_fan', corners_uv((.5, 0, 1, .5)))
    tube(m, (0, -.05, .52), 'd', .10, .20, 'car_dark', 16)
    disc(m, (0, -.175, .52), .075, 'flat_drum_fan', (.5, .5, .75, 1), 16)
    # cradle, wheels, handle, switch box
    for s in (-1, 1):
        rod(m, (s * .48, 0, .52), (s * .48, -.24, .06), .016, 'flat_drum_fan', 8, rr=(0,0,.5,1))
        rod(m, (s * .48, 0, .52), (s * .48, .26, .06), .016, 'flat_drum_fan', 8, rr=(0,0,.5,1))
        tube(m, (s * .48, -.24, .065), 'x', .065, s * .04, 'prop_rubber', 14)
        m.box(s * .48 - .05, s * .48 + .05, .20, .32, 0, .04, 'prop_rubber', scale=.12)
        tube(m, (s * .47, 0, .52), 'x', .035, s * .05, 'car_dark', 10)
    rod(m, (-.30, .10, .98), (.30, .10, .98), .013, 'steel', 8)
    m.box(.30, .46, .08, .20, .72, .88, 'car_dark', scale=.15)
    tube(m, (.38, .075, .80), 'd', .026, -.02, 'flat_drum_fan', 10, rr=(.75,.5,1,1), cap=('flat_drum_fan', (.75,.5,1,1)))
    # orange cable to the wall, taped down where feet go
    pts = [(.38, .14, .74), (.52, .28, .30), (.46, .38, .025), (.10, .52, .018), (-.30, .48, .018), (-.58, .60, .10), (-.62, .66, .38)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .011, 'flat_drum_fan', 7, rr=(.5, .5, .62, 1))
    for x, d, yaw in ((.28, .47, .2), (-.08, .50, -.1), (-.42, .53, .4)):
        slab(m, V3((x - .035, d - .11, .026)), (.07, 0, 0), (0, 0, .006), (0, .22, 0), 'car_dark', r=(0, 0, .4, .4))
    m.box(-.70, -.56, .62, .70, .32, .48, 'steel', scale=.15)
def paint():
    rng = np.random.default_rng(131); pic = Image.new('RGB', (512, 256), (54, 62, 70)); q = ImageDraw.Draw(pic)
    for i in range(320): x, y = rng.random() * 256, rng.random() * 256; q.line((x, y, x + rng.normal(0, 22), y + rng.normal(0, 10)), fill=(40, 46, 54) if rng.random() < .6 else (86, 94, 102), width=3)
    q.rectangle((30, 92, 150, 150), fill=(226, 228, 230)); q.text((90, 104), 'AIR', font=font(38), fill=(40, 48, 58), anchor='ma')
    q.rectangle((256, 0, 512, 128), fill=(70, 78, 86)); q.rectangle((256, 128, 384, 256), fill=(232, 110, 26))
    q.rectangle((384, 128, 512, 256), fill=(34, 38, 44)); q.ellipse((410, 150, 486, 226), fill=(240, 190, 40))
    a = np.asarray(pic, 'f4') / 255; a *= (.86 + .14 * noise(256, 512, [(70, 1), (10, .5)], 59))[..., None]
    return {'flat_drum_fan': a}
def hear():
    t = np.arange(48000 * 4) / 48000; r = np.random.default_rng(61)
    x = r.normal(0, 1, len(t)); x = np.convolve(x, np.ones(90) / 90, 'same') * 5.2       # low air
    y = np.convolve(r.normal(0, 1, len(t)), np.ones(7) / 7, 'same') * .55
    hum = np.sin(2 * np.pi * 120 * t) * .10 + np.sin(2 * np.pi * 59 * t) * .07
    chop = 1 + .16 * np.sin(2 * np.pi * 23.5 * t)
    out = (x + y) * chop + hum
    n = 4800; out[:n] = out[:n] * np.linspace(0, 1, n) + out[-n:] * np.linspace(1, 0, n)
    return {'drum_fan.ogg': np.dstack([out, np.roll(out, 733)])[0] * .24}

# Big caged platform fans. The cage stands still in one piece, and the blades are
# built again at every step of a turn so the game can spin them without a hinge.
FLOOR = False
C, R = 2.92, .44
def t(p):  # tilted down along the platform
    x, d, h = p; a = .32; return (x, d * math.cos(a) - (h - C) * math.sin(a), C + d * math.sin(a) + (h - C) * math.cos(a))
def build(m):
    def ring(r, d, w, n=24):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            rod(m, t((r * math.cos(a), d, C + r * math.sin(a))), t((r * math.cos(b), d, C + r * math.sin(b))), w, 'steel', 5)
    for d in (-.09, .09):
        ring(R, d, .012, 40); ring(R * .58, d * 1.05, .004, 32)
        for i in range(30):
            a = 2 * math.pi * i / 30
            rod(m, t((R * math.cos(a), d, C + R * math.sin(a))), t((.07 * math.cos(a), d * 1.10, C + .07 * math.sin(a))), .0045, 'steel', 4)
    for i in range(8):
        a = 2 * math.pi * i / 8 + .2
        rod(m, t((R * math.cos(a), -.09, C + R * math.sin(a))), t((R * math.cos(a), .09, C + R * math.sin(a))), .009, 'steel', 5)
    rod(m, t((0, -.16, C)), t((0, .20, C)), .10, 'iron', 12)
    rod(m, t((0, .16, C + .06)), (0, .28, 3.46), .022, 'steel', 8)  # one pole to the ceiling
    m.box(-.07, .07, .21, .35, 3.42, 3.48, 'steel', scale=.3)
    rod(m, t((.08, .14, C)), (.10, .34, 3.46), .008, 'car_dark', 6)
def blades(step):
    def make(m):
        base = 2 * math.pi * step / 16
        for i in range(3):
            a = base + 2 * math.pi * i / 3; u = np.array((math.cos(a), 0, math.sin(a))); v = np.array((-math.sin(a), 0, math.cos(a)))
            # a broad blade with a real pitch to it, wider and more swept at the tip
            secs = []
            for r, wide, sweep, pitch in ((.09, .075, 0, .055), (.20, .115, .025, .075), (.32, .125, .065, .062), (.372, .085, .105, .045)):
                c = np.array((0, 0, C)) + u * r + v * sweep
                secs.append([tuple(c - v * wide + np.array((0, pitch, 0))), tuple(c + v * wide - np.array((0, pitch, 0)))])
            for p, q in zip(secs, secs[1:]):
                pts = [t(p[0]), t(p[1]), t(q[1]), t(q[0])]
                m.poly(pts, 'steel', [(0, 0), (.4, 0), (.4, .3), (0, .3)]); m.poly(pts[::-1], 'iron', [(0, 0), (.4, 0), (.4, .3), (0, .3)])
        rod(m, t((0, -.10, C)), t((0, -.02, C)), .085, 'iron', 12)
    return make
PIECES = {f'fan_blades_{i}': blades(i) for i in range(16)}
def hear():
    n = 48000 * 2; t = np.arange(n) / 48000; r = np.random.default_rng(12)
    x = r.normal(0, 1, n)
    # pinkish air, with the ends joined, a motor hum and the blades going past
    f = np.fft.rfftfreq(n, 1 / 48000); spec = np.fft.rfft(x) / (1 + (f / 260) ** 1.4); spec[f < 35] = 0
    air = np.fft.irfft(spec, n); air /= np.abs(air).max()
    beat = 1 + .22 * np.sin(2 * np.pi * 13.5 * t) + .08 * np.sin(2 * np.pi * 27 * t + 1)
    y = air * beat * .62 + np.sin(2 * np.pi * 120 * t) * .07 + np.sin(2 * np.pi * 240 * t + .5) * .025 + np.sin(2 * np.pi * 54 * t) * .05
    return {'turning_fans.ogg': np.column_stack((y, np.roll(y, 1200))) * .55}

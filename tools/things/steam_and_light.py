# An orange and white steam stack over a manhole in the road, with traffic cones round it.
def _cone(m, x, d, turn):
    import math as ma
    c, s = ma.cos(turn), ma.sin(turn)
    def at(a, b, h): return (x + a * c - b * s, d + a * s + b * c, h)
    slab(m, at(-.19, -.19, 0), (0.38*c, 0.38*s, 0), (0, 0, .025), (-.38*s, .38*c, 0), 'flat_ts_steam_cone', (0, .82, 1, 1))
    tube(m, (x, d, .02), 'h', .155, .68, 'flat_ts_steam_cone', 16, rr=(0, 0, 1, .82), r2=.035)
    tube(m, (x, d, .66), 'h', .045, .07, 'flat_ts_steam_cone', 12, rr=(0, 0, 1, .2), r2=.038)
def build(m):
    disc(m, (0, 0, .012), .50, 'dark', (0, 0, 1, 1), 24)
    tube(m, (0, 0, 0), 'h', .43, .10, 'iron', 24)
    tube(m, (0, 0, .07), 'h', .36, .16, 'flat_steam_and_light', 24, rr=(0, .88, 1, 1))
    tube(m, (0, 0, .20), 'h', .315, 3.05, 'flat_steam_and_light', 24, rr=(0, 0, 1, .90), r2=.205)
    tube(m, (0, 0, 3.24), 'h', .225, .07, 'iron', 24)
    disc(m, (0, 0, 3.30), .19, 'car_dark', (0, 0, 1, 1), 24)
    for a in range(8):  # bolts round the flange
        t = a * math.pi / 4; tube(m, (.39*math.cos(t), .39*math.sin(t), .09), 'h', .022, .05, 'steel', 6)
    tube(m, (.30, 0, .55), 'x', .055, .20, 'iron', 10)   # a stub pipe low down, capped
    tube(m, (.48, 0, .55), 'x', .075, .035, 'steel', 10)
    for x, d, t in ((1.15, .55, .3), (-1.2, .7, 1.2), (.9, -1.05, -.4), (-.95, -1.1, .8), (0.15, 1.35, .1)):
        _cone(m, x, d, t)
def paint():
    h, w = 512, 512; a = np.zeros((h, w, 3), 'f4')
    orange = np.array((.82, .36, .10)); white = np.array((.82, .80, .74))
    for y in range(h):
        band = int(y / (h * .90) * 6.2) if y < h * .90 else 1
        a[y, :] = orange if band % 2 == 0 else white
    n = noise(h, w, [(90, 1), (18, .55), (5, .3)], 7)
    a *= (.68 + .38 * n)[..., None]
    streak = noise(h, w, [(4, 1)], 11); streak = np.repeat(streak[:1], h, 0) if False else np.tile(noise(8, w, [(6, 1)], 11)[:1], (h, 1))
    a *= (0.82 + .18 * streak)[..., None]
    a[:26] *= .45; a[int(h*.86):] *= np.linspace(1, .45, h-int(h*.86))[:, None, None]  # soot at the top, road grime at the foot
    pic = Image.fromarray((np.clip(a,0,1)*255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (60, 316):
        for i, ch in enumerate('STEAM'): d.text((x, 150 + i*34), ch, font=font(30), fill=(35, 32, 30))
    d.rectangle((0, 452, 512, 470), fill=(45,42,40))
    c = np.zeros((256, 256, 3), 'f4'); c[:] = (.85, .34, .09)
    c[80:132] = (.86, .85, .80); c[210:] = (.55, .22, .07)
    c *= (.62 + .42 * noise(256,256,[(40,1),(7,.5)],3))[...,None]
    return {'flat_steam_and_light': pic, 'flat_ts_steam_cone': c}
def hear():
    r = np.random.default_rng(8); n = 48000*6; x = r.normal(0, 1, n)
    # shaped hiss: mostly high, with a low rush under it and slow surges, looped by crossfading the tail
    f = np.fft.rfftfreq(n, 1/48000); spec = np.fft.rfft(x)
    gain = np.where(f < 120, .12, np.where(f < 700, .45, np.where(f < 6000, 1.0, .45)))
    x = np.fft.irfft(spec*gain, n); x /= np.abs(x).max()
    t = np.arange(n)/48000; x *= .78 + .22*np.sin(2*np.pi*t/6*3 + 1.3*np.sin(2*np.pi*t/6))
    k = 12000; x[:k] = x[:k]*np.linspace(0,1,k) + x[-k:]*np.linspace(1,0,k); x = x[:-k]
    return {'steam_and_light.ogg': x*.55}

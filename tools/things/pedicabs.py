# Bicycle cabs waiting at the corner, colored lights all over them and music coming out of a speaker.
def _cab(m, x, d, turn, kind):
    c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, h: (x + a * c - b * s, d + a * s + b * c, h)
    for a, b, r in ((0, -1.05, .34), (-.62, .62, .30), (.62, .62, .30)):
        pts = [at(a, b + r * math.cos(i * math.pi / 8), r + r * math.sin(i * math.pi / 8)) for i in range(17)]
        for p, q in zip(pts, pts[1:]): rod(m, p, q, .026, 'prop_rubber', 6)
        for i in range(8):
            t = i * math.pi / 4; rod(m, at(a, b, r), at(a, b + (r - .03) * math.cos(t), r + (r - .03) * math.sin(t)), .005, 'steel', 4)
    rod(m, at(0, -1.05, .34), at(0, -.55, .95), .028, 'dark', 8)
    rod(m, at(0, -.55, .95), at(0, -.10, .42), .032, 'dark', 8)
    rod(m, at(0, -.10, .42), at(0, .55, .48), .030, 'dark', 8)
    rod(m, at(-.30, -.50, 1.12), at(.30, -.50, 1.12), .016, 'dark', 7)
    ball(m, at(0, -.18, 1.02), (.12, .15, .05), 'prop_rubber', (0, 0, 1, 1), 12, 7, flat=.4)
    # the bench, its back, and the folding hood up
    slab(m, at(-.68, .28, .72), (1.36 * c, 1.36 * s, 0), (0, 0, .14), (-.62 * s, .62 * c, 0), 'soft_pedicab_seats', (kind / 3, 0, kind / 3 + .33, 1))
    slab(m, at(-.68, .88, .80), (1.36 * c, 1.36 * s, 0), (0, 0, .72), (-.14 * s, .14 * c, 0), 'soft_pedicab_seats', (kind / 3, 0, kind / 3 + .33, 1))
    for a in (-.68, .68): slab(m, at(a, .24, .80), (0, 0, 0), (0, 0, .34), (-.78 * s, .78 * c, 0), 'soft_pedicab_seats', (kind / 3, 0, kind / 3 + .33, 1)) if False else rod(m, at(a, .24, 1.10), at(a, .96, 1.10), .022, 'dark', 7)
    secs = []
    for i in range(9):
        t = i / 8; b = 1.02 - t * .95; h = 1.48 + math.sin(t * math.pi * .82) * .38
        secs.append([at(-.74, b, h - .28), at(-.45, b, h), at(0, b, h + .08), at(.45, b, h), at(.74, b, h - .28)])
    loft(m, secs, [('soft_pedicab_hoods', (kind / 3, k / 4, kind / 3 + .33, (k + 1) / 4), None) for k in range(4)], [i / 8 for i in range(9)], closed=False, smooth=True)
    # lights: a ring round the hood, strings down the sides, and the speaker
    for i in range(22):
        t = i / 21; b = .07; a = -.74 + t * 1.48; h = 1.78 + math.sin(t * math.pi) * .20
        ball(m, at(a, b, h), (.035, .035, .035), 'glow_pedicab_lights', ((i + kind) % 4 / 4, 0, (i + kind) % 4 / 4 + .25, 1), 8, 6)
    for s2 in (-1, 1):
        for i in range(10): ball(m, at(s2 * .76, .05 + i * .10, 1.62 - i * .07), (.030, .030, .030), 'glow_pedicab_lights', ((i + kind + 1) % 4 / 4, 0, (i + kind + 1) % 4 / 4 + .25, 1), 8, 6)
    slab(m, at(-.72, .95, .12), (1.44 * c, 1.44 * s, 0), (0, 0, .55), (-.10 * s, .10 * c, 0), 'flat_pedicab_signs', (kind / 3, 0, kind / 3 + .33, 1))
    slab(m, at(-.20, -1.28, .55), (.40 * c, .40 * s, 0), (0, 0, .34), (-.12 * s, .12 * c, 0), 'dark', (0, 0, 1, 1))

def build(m):
    m.top(.010, -4.4, 4.4, -1.8, 1.8, 'decal_pedicab_shade', (0, 0, 1, 1))
    _cab(m, -3.0, 0, .12, 0); _cab(m, -.2, .25, -.06, 1); _cab(m, 2.7, 0, .20, 2)

def paint():
    s = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((.62, .08, .16), (.08, .22, .55), (.10, .45, .36))): s[:, i * 170:(i + 1) * 170] = c
    s *= (.76 + .40 * noise(128, 512, [(26, 1), (8, .6)], 4))[..., None]
    h = np.zeros((256, 512, 3), 'f4')
    for i, c in enumerate(((.14, .14, .18), (.55, .10, .20), (.10, .30, .34))): h[:, i * 170:(i + 1) * 170] = c
    h *= (.74 + .44 * noise(256, 512, [(34, 1), (9, .6)], 6))[..., None]
    g = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((1, .25, .55), (.3, .8, 1), (.4, 1, .55), (1, .82, .3))): g[:, i * 128:(i + 1) * 128] = c
    pic = Image.new('RGB', (1024, 256), (20, 20, 30)); d = ImageDraw.Draw(pic)
    for i, t in enumerate(['CITY TOURS', 'RIDE ME', 'BEST PRICE']):
        x = i * 341; d.rectangle((x, 0, x + 341, 256), fill=[(200, 30, 90), (30, 90, 200), (20, 170, 150)][i])
        d.text((x + 24, 54), t, font=font(52), fill=(255, 250, 240)); d.text((x + 24, 152), 'PER MINUTE', font=font(34), fill=(255, 230, 170))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'soft_pedicab_seats': s, 'soft_pedicab_hoods': h, 'glow_pedicab_lights': g, 'flat_pedicab_signs': pic, 'decal_pedicab_shade': sh}

def hear():
    # too loud music out of a small speaker: a bass line, a cheap synth, and no tune anybody owns
    n = 48000 * 8; t = np.arange(n) / 48000; out = np.zeros(n)
    beat = 128 / 60
    for i in range(int(8 * beat)):
        k = int(i / beat * 48000); m = 9000; tt = np.arange(m) / 48000
        out[k:k + m] += np.sin(2 * np.pi * (58 - 26 * tt * 4) * tt) * np.exp(-tt * 16) * .85
        if i % 2: out[k:k + 5000] += np.random.default_rng(i).normal(0, 1, 5000) * np.exp(-np.arange(5000) / 1100) * .22
    notes = [0, 3, 7, 10, 7, 3, 12, 10, 0, 3, 7, 15, 12, 10, 7, 3]
    for i, q in enumerate(notes * 2):
        k = int(i / beat / 2 * 48000); m = int(48000 / beat / 2); tt = np.arange(m) / 48000
        f = 220 * 2 ** (q / 12)
        out[k:k + m] += (np.sign(np.sin(2 * np.pi * f * tt)) * .16 + np.sin(2 * np.pi * f / 2 * tt) * .30) * np.exp(-tt * 3)
    fr = np.fft.rfftfreq(n, 1 / 48000); spec = np.fft.rfft(out) * np.clip(1 - (fr - 5200) / 5200, 0, 1) * np.clip(fr / 70, 0, 1)
    out = np.fft.irfft(spec, n)
    return {'pedicab_music.ogg': out / np.abs(out).max() * .8}

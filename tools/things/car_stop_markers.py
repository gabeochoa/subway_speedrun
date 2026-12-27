# Yellow plates on a post beside the track, where the front of a train belongs.
def marker(word):
    def build(m):
        tube(m, (0, .06, -1.15), 'h', .032, 3.05, 'iron', 10)
        m.box(-.16, .16, -.08, .20, -1.15, -1.06, 'iron', scale=.4)
        for x in (-.10, .10): tube(m, (x, .06, -1.06), 'h', .018, .05, 'steel', 8)
        m.box(-.27, .27, -.018, .018, 1.54, 1.98, 'car_dark', scale=.4)
        m.front(-.022, -.25, .25, 1.56, 1.96, f'flat_marker_{word}', (0, 0, 1, 1), -1)
        for h in (1.66, 1.86):
            m.box(-.05, .05, .012, .075, h - .025, h + .025, 'iron', scale=.25)
            for x in (-.17, .17): tube(m, (x, -.026, h), 'd', .010, -.008, 'steel', 8)
    return build
build = marker('8')
PIECES = {'marker_10': marker('10'), 'marker_s': marker('s')}
def paint():
    out = {}
    for word, words in (('8', '8'), ('10', '10'), ('s', 'S')):
        h, w = 128, 128; a = np.tile(np.array((.82, .62, .06), 'f4'), (h, w, 1))
        a *= (.72 + .28 * noise(h, w, [(44, 1), (8, .5), (3, .25)], len(word) + 3))[..., None]
        a[-18:] *= np.linspace(1, .5, 18)[:, None, None]
        pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
        d.rectangle((3, 3, w - 4, h - 4), outline=(25, 22, 16), width=5)
        f = font(82 if len(words) == 1 else 68); box = d.textbbox((0, 0), words, font=f)
        d.text(((w - box[2] - box[0]) / 2, (h - box[3] - box[1]) / 2 - 2), words, font=f, fill=(22, 20, 16))
        r = np.random.default_rng(len(word) * 9)
        for i in range(90):
            x, y, s = r.integers(0, w), r.integers(0, h), r.integers(1, 4)
            d.ellipse((x, y, x + s * 2, y + s), fill=(74, 62, 34))
        out[f'flat_marker_{word}'] = pic
    return out

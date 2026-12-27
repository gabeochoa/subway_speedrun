# Where people finish a cigarette before the stairs. Ends ground flat, a few still
# round, ash worked into the concrete and one whole one nobody lit.
def scatter(ends):
    def build(m):
        for cx, cy, ang, whole in ends:
            u = np.array((np.cos(ang), np.sin(ang), 0.)); v = np.array((-np.sin(ang), np.cos(ang), 0.))
            ln = .085 if whole else .032
            # a flattened tube: filter at one end, burnt paper at the other
            secs = []
            for s, wide, tall in ((0, .004, .003), (.45, .0045, .004), (1, .004, .0035)):
                c = np.array((cx, cy, 0.)) + u * (s - .5) * ln
                secs.append([tuple(c + v * (wide * np.cos(t)) + (0, 0, max(.0015, tall * (1 + np.sin(t)) / 2 + .001)))
                             for t in np.linspace(0, 6.28, 9)[:-1]])
            S = [[secs[i][j] for i in range(3)] for j in range(8)] + [[secs[i][0] for i in range(3)]]
            loft(m, S, [('flat_cigarette_ends', (0, k / 2, .5, (k + 1) / 2), None) for k in range(2)],
                 [j / 8 for j in range(9)], closed=False)
        m.top(.004, -.55, .55, -.55, .55, 'decal_cigarette_ends', (0, 0, 1, 1))
        return []
    return build
PIECES = {
 'cigarette_ends_a': scatter([(0, 0, .4, 0), (.12, .09, 2.0, 0), (-.10, .14, 1.1, 0), (.20, -.08, -.7, 0),
                              (-.18, -.06, 2.8, 0), (.06, .22, .9, 0), (-.04, -.20, 1.9, 1)]),
 'cigarette_ends_b': scatter([(.04, .02, 1.6, 0), (-.14, .10, .2, 0), (.18, .16, 2.5, 0), (-.08, -.14, -.4, 0)]),
}

def paint():
    img = Image.new('RGB', (256, 128), (238, 234, 224)); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 58, 128), fill=(196, 140, 82))          # the filter
    d.rectangle((58, 0, 64, 128), fill=(150, 110, 70))
    d.rectangle((104, 0, 128, 128), fill=(52, 46, 40))         # and where it burnt to
    d.rectangle((128, 0, 256, 128), fill=(120, 116, 108))
    S = 256; r = np.random.default_rng(8)
    ash = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(ash)
    for _ in range(900):
        px = S / 2 + float(r.normal(0, 52)); py = S / 2 + float(r.normal(0, 48))
        q = float(r.uniform(.6, 2.6)); tone = int(r.uniform(120, 215))
        d.ellipse((px - q, py - q * .7, px + q, py + q * .7), fill=(tone, tone - 4, tone - 10, int(r.uniform(70, 210))))
    for _ in range(14):                                          # scorch marks
        px = S / 2 + float(r.normal(0, 46)); py = S / 2 + float(r.normal(0, 42)); q = float(r.uniform(4, 11))
        d.ellipse((px - q, py - q * .6, px + q, py + q * .6), fill=(48, 44, 40, 90))
    return {'flat_cigarette_ends': img, 'decal_cigarette_ends': ash.filter(ImageFilter.GaussianBlur(.7))}

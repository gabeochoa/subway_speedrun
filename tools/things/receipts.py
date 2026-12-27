# Receipts the machines gave people who did not want them, and a cup somebody flattened
# on the way past. The paper curls, because it never lies flat for long.
def sheet(m, cx, cy, ang, ln, curl):
    u = np.array((np.cos(ang), np.sin(ang), 0.)); v = np.array((-np.sin(ang), np.cos(ang), 0.))
    n = 6
    for k in range(n):
        s, e = k / n, (k + 1) / n
        hs = .004 + curl * np.sin(s * 2.6) ** 2 + curl * 2.2 * max(0, s - .78) ** 2 * 4
        he = .004 + curl * np.sin(e * 2.6) ** 2 + curl * 2.2 * max(0, e - .78) ** 2 * 4
        c = np.array((cx, cy, 0.)) + u * (s - .5) * ln
        P = [c - v * .040 + (0, 0, hs), c + u * ln / n - v * .040 + (0, 0, he),
             c + u * ln / n + v * .040 + (0, 0, he + .003), c + v * .040 + (0, 0, hs + .003)]
        m.poly(P, 'flat_receipts', [(s * .5, 1), (e * .5, 1), (e * .5, 0), (s * .5, 0)])
def cup(m, cx, cy, ang):
    u = np.array((np.cos(ang), np.sin(ang), 0.)); v = np.array((-np.sin(ang), np.cos(ang), 0.))
    # crushed out of round: wide and flat in the middle, the rim still stiff at one end
    secs = []
    for s, wide, tall in ((0, .030, .010), (.25, .052, .016), (.55, .058, .013), (.82, .050, .024), (1, .047, .038)):
        c = np.array((cx, cy, 0.)) + u * (s - .5) * .15
        secs.append([tuple(c + v * (wide * np.cos(t)) + (0, 0, max(.002, tall * (1 + np.sin(t)) / 2)))
                     for t in np.linspace(0, 6.28, 13)[:-1]])
    S = [[secs[i][j] for i in range(len(secs))] for j in range(12)] + [[secs[i][0] for i in range(len(secs))]]
    loft(m, S, [('flat_receipts', (.5, k / 4, 1, (k + 1) / 4), None) for k in range(4)],
         [j / 12 for j in range(13)], closed=False)
def scatter(papers, cups):
    def build(m):
        for p in papers: sheet(m, *p)
        for c in cups: cup(m, *c)
        return []
    return build
PIECES = {
 'receipts_a': scatter([(0, 0, .5, .22, .010), (.24, .16, 2.1, .17, .016), (-.20, .24, 1.2, .13, .007)], [(.34, -.16, .8)]),
 'receipts_b': scatter([(.06, -.04, 1.7, .19, .013), (-.26, .14, .1, .15, .008)], []),
 'receipts_c': scatter([(0, .10, -.4, .24, .018), (.28, -.12, 2.6, .12, .009), (-.30, -.18, .9, .18, .012)], [(-.08, .36, 2.3)]),
}

def paint():
    W, H = 512, 256; r = np.random.default_rng(6)
    img = Image.new('RGB', (W, H), (236, 234, 226)); d = ImageDraw.Draw(img)
    d.text((128, 26), 'RECEIPT', font=font(26), fill=(60, 60, 62), anchor='mm')
    d.line([(30, 52), (226, 52)], fill=(120, 120, 122), width=2)
    for k in range(11):
        y = 72 + k * 14
        d.line([(34, y), (34 + int(r.uniform(70, 140)), y)], fill=(105, 105, 108), width=4)
        if k % 3 == 0: d.text((222, y), f'{r.uniform(1, 40):.2f}', font=font(15, False), fill=(70, 70, 74), anchor='rm')
    d.line([(30, 232), (226, 232)], fill=(120, 120, 122), width=2)
    # the cup: a band, a sleeve color, and a lid ring printed where the rim is
    d.rectangle((256, 0, 512, H), fill=(238, 236, 230))
    d.rectangle((256, 78, 512, 150), fill=(146, 104, 66))
    d.rectangle((256, 92, 512, 100), fill=(122, 84, 50)); d.rectangle((256, 128, 512, 136), fill=(122, 84, 50))
    d.ellipse((356, 18, 414, 66), outline=(40, 90, 80), width=5)
    d.text((385, 42), 'C', font=font(32), fill=(40, 90, 80), anchor='mm')
    d.rectangle((256, 196, 512, 214), fill=(40, 90, 80))
    a = np.asarray(img).astype('f4') / 255
    n = noise(H, W, [(80, 1), (22, .7), (7, .5)], 7)
    a *= (.78 + .24 * n)[..., None]
    a *= (1 - .5 * np.clip(n * 2.1 - 1.5, 0, 1))[..., None]      # trodden
    return {'flat_receipts': a}

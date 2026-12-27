# The machinery covers set into the tile beside the plates that slide out
# to downtown trains where the platform curves away. Each cover is three
# perforated steel leaves in a dark frame, bolted down, bright where
# decades of shoes have polished the middle and black with gum at the edges.
FLOOR = False
def _cover(length):
    def build(m):
        w, l = .575, length / 2
        m.box(-w - .035, w + .035, -l - .035, l + .035, 0, .009, 'iron')          # the frame it sits in
        m.box(-w, w, -l, l, .004, .017, 'steel_gap_hatch', (0, 0, 1, 1))
        return []
    return build
PIECES = {'gap_hatch': _cover(3.35)}

def paint():
    W, H = 256, 512
    r = np.random.default_rng(41)
    n1 = noise(H, W, [(90, 1), (34, .7), (12, .5)], 7)
    n2 = noise(H, W, [(7, 1), (3, .8)], 8)
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    walk = np.exp(-((xx - W * .52) / (W * .30)) ** 2) * (.55 + .45 * n1)          # shoes polish the middle
    base = (.255 + .06 * n1 + .04 * n2 + .07 * walk)[..., None] * np.array((1.02, 1.0, .96))
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('u1')).convert('RGBA')
    d = ImageDraw.Draw(im, 'RGBA')
    # three leaves, their seams across the cover
    leaves = [(6, H // 3 - 3), (H // 3 + 3, 2 * H // 3 - 3), (2 * H // 3 + 3, H - 6)]
    for y0, y1 in leaves:
        d.rectangle((5, y0, W - 6, y1), outline=(38, 38, 37, 255), width=3)
        d.rectangle((9, y0 + 4, W - 10, y1 - 4), outline=(128, 126, 118, 150), width=1)
        for j, y in enumerate(range(y0 + 12, y1 - 6, 9)):                        # punched holes, staggered
            for x in range(14 + (j % 2) * 5, W - 10, 10):
                tone = int(r.uniform(-14, 18))
                d.ellipse((x - 2, y - 1, x + 2, y + 1), fill=(52 + tone // 3, 52, 50, 200))
                d.arc((x - 2, y - 1, x + 2, y + 1), 200, 340, fill=(150 + tone, 148 + tone, 140, 150), width=1)
        for x, y in ((18, y0 + 13), (W - 18, y0 + 13), (18, y1 - 13), (W - 18, y1 - 13), (18, (y0 + y1) // 2), (W - 18, (y0 + y1) // 2)):
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(52, 52, 50, 255), outline=(150, 148, 140, 220))
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(28, 28, 27, 255))
        x = W // 2 + int(r.uniform(-30, 30)); y = (y0 + y1) // 2                  # the lifting slot
        d.rounded_rectangle((x - 22, y - 5, x + 22, y + 5), 5, fill=(30, 30, 29, 255), outline=(150, 148, 140, 200))
    for _ in range(90):                                                           # gum and grit, thicker at edges
        x = float(r.choice([r.uniform(0, 38), r.uniform(W - 38, W), r.uniform(0, W)])); y = float(r.uniform(0, H)); s = float(r.uniform(1, 2.6))
        d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(22, 21, 20, int(r.uniform(70, 160))))
    for _ in range(14):                                                            # rust weeping from bolts and seams
        x = float(r.choice([18, W - 18, r.uniform(0, W)])); y = float(r.uniform(0, H)); s = float(r.uniform(4, 16))
        d.ellipse((x - s * .5, y - s, x + s * .5, y + s), fill=(96, 62, 38, int(r.uniform(14, 38))))
    return {'steel_gap_hatch': im.filter(ImageFilter.GaussianBlur(.4))}

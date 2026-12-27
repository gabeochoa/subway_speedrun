# The dark path millions of feet polish down the middle of a passage, pale
# tile left at the edges, with gum, scuffs and a patched square here and there.
FLOOR = False
def _strip(slope):
    def build(m):
        # length along d, front toward -d; a slope lifts the far end
        pts = [(-1.65, -4, .008 + slope * 4), (1.65, -4, .008 + slope * 4), (1.65, 4, .008 - slope * 4), (-1.65, 4, .008 - slope * 4)]
        m.poly(pts, 'decal_ts_worn', [(0, 1), (1, 1), (1, 0), (0, 0)])
        return []
    return build
PIECES = {'ts_worn_flat': _strip(0), 'ts_worn_ramp': _strip(.085)}

def paint():
    W, H = 256, 512; r = np.random.default_rng(31)
    n1 = noise(H, W, [(90, 1), (30, .7), (10, .5)], 4); n2 = noise(H, W, [(6, 1), (3, .8)], 5)
    yy, xx = np.mgrid[0:H, 0:W].astype('f4')
    middle = np.exp(-((xx - W / 2) / (W * .34)) ** 2)
    ends = np.clip(np.minimum(yy, H - yy) / 46, 0, 1)
    a = middle * ends * (.46 + .30 * n1)
    c = np.array((.075, .072, .070)) * (.7 + .7 * n2)[..., None] + np.array((.05, .045, .035)) * n1[..., None]
    im = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
    d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(700):   # gum, thickest where people walk
        x = float(r.normal(W / 2, W * .22)); y = float(r.uniform(0, H)); s = float(r.uniform(1.5, 5))
        if 0 <= x < W: d.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(16, 15, 14, int(r.uniform(90, 230))))
    for _ in range(55):    # pale scuffs and heel marks along the walk
        x = float(r.normal(W / 2, W * .26)); y = float(r.uniform(0, H)); ln = float(r.uniform(5, 16))
        d.line([(x, y), (x + float(r.uniform(-7, 7)), y + ln)], fill=(120, 116, 108, int(r.uniform(12, 34))), width=int(r.uniform(1, 4)))
    for x, y in ((58, 96), (150, 330)):   # a replaced square of another tile
        d.rectangle((x, y, x + 52, y + 52), fill=(80, 78, 74, 105), outline=(30, 29, 27, 190), width=3)
        d.line([(x + 26, y), (x + 26, y + 52)], fill=(40, 39, 37, 160), width=2)
    return {'decal_ts_worn': im}

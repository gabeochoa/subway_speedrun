# Bundles of flattened cardboard tied with string, out for the truck, one of them already coming apart.
def _bundle(m, x, d, w, deep, h, turn, seed):
    rng = np.random.default_rng(seed); c, s = math.cos(turn), math.sin(turn)
    def at(a, b, u): return (x + a * c - b * s, d + a * s + b * c, u)
    layers = int(h / .055)
    for i in range(layers):
        off = (rng.random() - .5) * .07; off2 = (rng.random() - .5) * .06; ww = w * (0.94 + rng.random() * .09); dd = deep * (0.94 + rng.random() * .09)
        slab(m, at(-ww / 2 + off, -dd / 2 + off2, i * .055), (ww * c, ww * s, 0), (0, 0, .05), (-dd * s, dd * c, 0), 'flat_cardboard',
             faces={'f': (i % 3 / 3, .72, i % 3 / 3 + .33, 1), 'b': (0, .72, .33, 1), 't': (i % 2 * .5, 0, i % 2 * .5 + .5, .72), 'l': (0, .72, .33, 1), 'r': (0, .72, .33, 1)})
    for a in (-w * .28, w * .28):   # string
        pts = [at(a, -deep / 2 - .015, .01), at(a, -deep / 2 - .015, h + .01), at(a, deep / 2 + .015, h + .01), at(a, deep / 2 + .015, .01)]
        for p, q in zip(pts, pts[1:]): rod(m, p, q, .008, 'cream', 6)
    pts = [at(-w / 2 - .015, 0, .01), at(-w / 2 - .015, 0, h + .012), at(w / 2 + .015, 0, h + .012), at(w / 2 + .015, 0, .01)]
    for p, q in zip(pts, pts[1:]): rod(m, p, q, .008, 'cream', 6)

def build(m):
    m.top(.010, -1.6, 1.6, -.8, .8, 'decal_card_shade', (0, 0, 1, 1))
    _bundle(m, -.85, 0, 1.05, .72, .52, .06, 3)
    _bundle(m, .25, .08, .92, .66, .40, -.10, 9)
    _bundle(m, -.55, .02, .80, .58, .30, .22, 15) if False else None
    _bundle(m, 1.05, -.05, .72, .55, .62, .30, 21)
    # one box that didn't get flattened, sitting on top and sagging
    slab(m, (-.52, -.28, .52), (.62, .06, 0), (0, 0, .34), (-.05, .46, 0), 'flat_cardboard', faces={'f': (0, 0, .5, .72), 't': (.5, 0, 1, .5), 'l': (0, .72, .33, 1), 'r': (0, 0, .5, .72), 'b': (0, 0, .5, .72)})
    slab(m, (.62, -.62, .015), (.74, .20, 0), (0, 0, .018), (-.14, .52, 0), 'flat_cardboard', faces={'t': (0, 0, .5, .72), 'f': (0, .8, .3, 1)})

def paint():
    rng = np.random.default_rng(7)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.63, .48, .32))
    a *= (.78 + .40 * noise(512, 1024, [(60, 1), (10, .6), (3, .4)], 5))[..., None]
    a[380:] *= np.linspace(1, .72, 132)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 512):
        d.line((x + 256, 0, x + 256, 370), fill=(120, 96, 68), width=6)
        d.rectangle((x + 232, 0, x + 282, 370), fill=(196, 178, 150))    # tape
        d.text((x + 52, 70), 'THIS SIDE UP', font=font(38), fill=(70, 58, 46))
        d.polygon([(x + 70, 190), (x + 92, 142), (x + 114, 190)], fill=(70, 58, 46)); d.polygon([(x + 130, 190), (x + 152, 142), (x + 174, 190)], fill=(70, 58, 46))
        d.text((x + 330, 250), '12 x 1L', font=font(40), fill=(70, 58, 46))
        d.rectangle((x + 350, 60, x + 480, 150), fill=(238, 236, 230))
        for i in range(22): d.line((x + 366 + i * 5, 76, x + 366 + i * 5, 126), fill=(30, 30, 32), width=2 if i % 3 else 4)
        d.text((x + 60, 300), 'FRAGILE', font=font(34), fill=(160, 50, 40))
    for y in range(376, 512, 9): d.line((0, y, 1024, y + (rng.random() - .5) * 6), fill=(104, 84, 60), width=3)   # the edges of the sheets
    for i in range(80):
        x, y = rng.random() * 1024, rng.random() * 512; d.ellipse((x, y, x + 30, y + 9), fill=(116, 94, 68))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_cardboard': pic, 'decal_card_shade': sh}

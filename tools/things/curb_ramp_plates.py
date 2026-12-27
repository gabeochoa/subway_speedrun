# The red bumpy plates at the curb ramps, with the ramp cut into the curb and the gutter running through it.
def build(m):
    # the ramp itself, sloping from the sidewalk down to the road, flared at the sides
    m.poly([(-1.05, -.05, 0), (1.05, -.05, 0), (.85, .75, .16), (-.85, .75, .16)], 'flat_curb_concrete', [(0, 0), (1, 0), (1, .5), (0, .5)])
    for s in (-1, 1):
        m.poly([(s * .85, .75, .16), (s * 1.55, .75, .16), (s * 1.55, -.05, .16), (s * 1.05, -.05, 0)] if s > 0 else [(s * 1.55, .75, .16), (s * .85, .75, .16), (s * 1.05, -.05, 0), (s * 1.55, -.05, .16)], 'flat_curb_concrete', [(0, 0), (.4, 0), (.4, .5), (0, .5)])
        m.box(s * 1.30 - .28, s * 1.30 + .28, -.10, -.02, 0, .16, 'flat_curb_concrete', faces={'d-': (0, .5, 1, 1), 'h+': (0, 0, 1, .3)})
    # the plate, following the slope, and the domes on it
    m.poly([(-.92, -.02, .176), (.92, -.02, .176), (.92, .68, .176), (-.92, .68, .176)], 'flat_curb_plate', [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(13):
        for j in range(6):
            x = -.72 + i * .12 + (j % 2) * .06; d = .05 + j * .11
            h = .176
            ball(m, (x, d, h + .006), (.021, .021, .012), 'flat_curb_plate', (.4, .4, .6, .6), 8, 5, flat=.3)
    m.top(.008, -1.5, 1.5, -.55, -.02, 'wet_curb_gutter', (0, 0, 1, 1))   # what collects in the gutter
    return []

def paint():
    a = np.ones((256, 256, 3), 'f4') * np.array((.62, .62, .60))
    a *= (.76 + .38 * noise(256, 256, [(40, 1), (9, .6), (3, .4)], 5))[..., None]
    c = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(c); rng = np.random.default_rng(2)
    for i in range(300):
        x, y = rng.random() * 256, rng.random() * 256; d.ellipse((x, y, x + 4, y + 3), fill=(90, 88, 84))
    d.line((0, 128, 256, 128), fill=(80, 78, 74), width=5)
    p = np.ones((256, 256, 3), 'f4') * np.array((.56, .14, .12))
    p *= (.68 + .52 * noise(256, 256, [(36, 1), (8, .6)], 7))[..., None]
    pic = Image.fromarray((np.clip(p, 0, 1) * 255).astype('u1')); e = ImageDraw.Draw(pic)
    for i in range(160):
        x, y = rng.random() * 256, rng.random() * 256; e.ellipse((x, y, x + 12, y + 5), fill=(70, 62, 58))
    wet = np.zeros((64, 256, 4), 'f4'); wet[..., :3] = .04
    wet[..., 3] = np.clip(noise(64, 256, [(30, 1), (8, .6)], 3) * 1.4 - .2, 0, 1) * .85
    return {'flat_curb_concrete': c, 'flat_curb_plate': pic, 'wet_curb_gutter': wet}

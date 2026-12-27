# A green bike lane along the curb, with white posts, one of them flattened the way they always are.
def build(m):
    m.top(.016, -11.0, 11.0, -.85, .85, 'decal_bike_lane', (0, 0, 1, 1))
    for i in range(9):
        x = -10 + i * 2.5
        if i == 5:   # the one a truck got
            rod(m, (x, .92, .04), (x + .72, 1.02, .07), .045, 'flat_bike_posts', 10)
            tube(m, (x, .92, 0), 'h', .11, .035, 'dark', 12)
            continue
        tube(m, (x, .92, 0), 'h', .11, .035, 'dark', 12)
        tube(m, (x, .92, .03), 'h', .048, .82, 'flat_bike_posts', 12, r2=.040)
    return []

def paint():
    pic = Image.new('RGBA', (1024, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(pic); rng = np.random.default_rng(5)
    d.rectangle((8, 6, 1016, 122), fill=(18, 96, 66, 235))
    d.rectangle((8, 2, 1016, 8), fill=(235, 235, 230, 235)); d.rectangle((8, 120, 1016, 126), fill=(235, 235, 230, 235))
    def bike(x):
        for cx in (x, x + 62): d.ellipse((cx - 22, 42, cx + 22, 86), outline=(245, 245, 242, 240), width=7)
        d.line((x, 64, x + 28, 38), fill=(245, 245, 242, 240), width=7); d.line((x + 28, 38, x + 62, 64), fill=(245, 245, 242, 240), width=7)
        d.line((x + 28, 38, x + 24, 66), fill=(245, 245, 242, 240), width=6); d.line((x + 14, 32, x + 36, 32), fill=(245, 245, 242, 240), width=7)
        d.polygon([(x + 96, 64), (x + 146, 40), (x + 146, 56), (x + 196, 56), (x + 196, 72), (x + 146, 72), (x + 146, 88)], fill=(245, 245, 242, 240))
    for x in (70, 430, 790): bike(x)
    a = np.asarray(pic).astype('f4')
    n = noise(128, 1024, [(36, 1), (9, .7), (3, .5)], 7)
    a[..., 3] *= .45 + .55 * np.clip(n * 1.6 - .25, 0, 1)     # paint does not last a winter
    a[..., :3] *= (.82 + .3 * n)[..., None]
    p = np.ones((128, 128, 3), 'f4') * .92; p[28:48] = (.9, .45, .1); p[78:92] = (.9, .45, .1)
    p *= (.74 + .4 * noise(128, 128, [(30, 1), (7, .6)], 3))[..., None]
    return {'decal_bike_lane': Image.fromarray(np.clip(a, 0, 255).astype('u1'), 'RGBA'), 'flat_bike_posts': p}

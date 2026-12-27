# Wreaths on the street lamps, the city's own, with berries and a bow that has seen weather.
def build(m):
    for i in range(30):
        a = i * math.pi * 2 / 30
        x, h = math.cos(a) * .52, 3.15 + math.sin(a) * .52
        ball(m, (x, (i % 3 - 1) * .055, h), (.15, .11, .15), 'soft_wreath_fir', (0, 0, 1, 1), 11, 8, wobble=.36, seed=i * 7 + 3)
        if i % 3 == 0:
            for k in range(4): ball(m, (x + (k % 2 - .5) * .09, -.12, h + (k // 2 - .5) * .09), (.030, .030, .030), 'shiny_wreath_berries', (0, 0, 1, 1), 9, 7, seed=i * 4 + k)
        if i % 2 == 0: ball(m, (x, -.13, h), (.024, .024, .030), 'glow_wreath_lights', (0, 0, 1, 1), 8, 6)
    # the bow, at the bottom
    for s in (-1, 1):
        slab(m, (0, -.14, 2.66), (s * .30, 0, .10), (0, 0, .16), (0, .03, 0), 'soft_wreath_bow', (0, 0, 1, 1))
        slab(m, (s * .04, -.14, 2.64), (s * .11, 0, -.05), (0, 0, -.34), (0, .025, 0), 'soft_wreath_bow', (0, 0, 1, 1))
    ball(m, (0, -.15, 2.72), (.07, .05, .07), 'soft_wreath_bow', (0, 0, 1, 1), 10, 8, wobble=.3, seed=5)
    rod(m, (0, .08, 3.70), (0, .20, 4.35), .012, 'dark', 6)   # the wire it hangs from
    return []
FLOOR = False

def paint():
    rng = np.random.default_rng(8)
    f = np.zeros((256, 256, 3), 'f4'); f[:] = (.035, .10, .055); fp = Image.fromarray((f * 255).astype('u1')); fd = ImageDraw.Draw(fp)
    for i in range(3000):
        x, y = rng.random() * 256, rng.random() * 256; t = rng.random()
        fd.line((x, y, x + (rng.random() - .5) * 13, y + 7), fill=(int(18 + t * 42), int(60 + t * 80), int(34 + t * 44)), width=2)
    b = np.ones((128, 128, 3), 'f4') * np.array((.62, .10, .14)); b *= (.76 + .4 * noise(128, 128, [(24, 1), (7, .6)], 3))[..., None]
    return {'soft_wreath_fir': fp, 'shiny_wreath_berries': np.ones((128, 128, 3), 'f4') * np.array((.75, .08, .10)), 'soft_wreath_bow': b, 'glow_wreath_lights': np.ones((128, 128, 3), 'f4') * np.array((1, .86, .58))}

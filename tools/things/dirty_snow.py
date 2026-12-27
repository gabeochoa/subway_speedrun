# What the plows left: grey heaps along the curb, cleaner on top, with a shovel-cut gap where people cross.
def build(m):
    # one long heap, about four metres, made of overlapping mounds so the ridge wanders
    rng = np.random.default_rng(12)
    secs = []; us = []
    for i in range(25):
        x = -2.2 + i * .183; taper = min(1, (2.2 - abs(x)) / .7 + .25)
        h = (.30 + .07 * math.sin(x * 2.1 + 1) + .04 * math.sin(x * 5.3)) * taper; c = .06 * math.sin(x * 1.7)
        secs.append([(x, c + d * (0.7 + .3 * taper), max(0.0, h * f)) for d, f in ((-.44, 0), (-.36, .34), (-.18, .78), (0, 1), (.16, .82), (.34, .40), (.44, 0))]); us.append(i / 4)
    loft(m, secs, [('soft_dirty_snow', (0, k / 6, 1, (k + 1) / 6), 1.4) for k in range(6)], us, closed=False, smooth=True)
    for i in range(14):   # chunks the shovel threw
        ball(m, (-2 + rng.random() * 4, -.38 - rng.random() * .25, .01), (.07 + rng.random() * .07, .06, .05 + rng.random() * .05), 'soft_dirty_snow', (0, 0, 1, 1), 8, 6, wobble=.3, seed=i + 90, flat=.6)
    # slush darkening the sidewalk in front of it
    m.top(.008, -2.2, 2.2, -.95, .1, 'wet_dirty_snow', (0, 0, 1, 1))

def cap(m):   # snow left on top of a railing or a post, a short clean ridge
    rng = np.random.default_rng(5); x = -.8
    while x < .8:
        ball(m, (x, 0, 0), (.20, .055, .045), 'soft_clean_snow', (0, 0, 1, 1), 10, 6, wobble=.2, seed=abs(int(x * 51)) + 500, flat=.4); x += .16
    return []
PIECES = {'dirty_snow_cap': cap}

def paint():
    a = np.ones((256, 256, 3), 'f4')
    n = noise(256, 256, [(46, 1), (11, .6), (4, .4)], 6)
    # the picture wraps the mound, so low in the picture is low on the heap: grey and gritty there, cleaner above
    t = np.linspace(1, 0, 256)[:, None]
    base = np.array((.95, .96, .98)) * t[..., None] + np.array((.42, .41, .39)) * (1 - t)[..., None]
    a = base * (.72 + .42 * n)[..., None]
    a += ((n > .82) * .10)[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(3)
    for i in range(900):
        x = rng.random() * 256; y = 90 + rng.random() ** .5 * 166
        d.ellipse((x, y, x + 2.5, y + 2), fill=[(60, 58, 55), (90, 82, 70), (40, 40, 42), (130, 120, 105)][i % 4])
    c = np.ones((128, 128, 3), 'f4') * .92; c *= (.88 + .16 * noise(128, 128, [(30, 1), (7, .5)], 2))[..., None]
    wet = np.zeros((128, 512, 4), 'f4')
    n2 = noise(128, 512, [(40, 1), (10, .6)], 7)
    wet[..., :3] = .05; wet[..., 3] = np.clip(n2 * 1.3 - .25, 0, 1) * np.linspace(.15, .8, 128)[:, None] * .8
    return {'soft_dirty_snow': pic, 'soft_clean_snow': c, 'wet_dirty_snow': wet}

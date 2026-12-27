# The heaps of black bags at the curb, waiting for the truck. Shiny, tied off, slumped into each other, with a clear one now and then.
def _sack(m, x, d, a, b, h, seed, lean=0., clear=False):
    n = 16; rng = np.random.default_rng(seed); ph = rng.random(3) * 6.28
    profile = [(0., .82), (.05, .99), (.22, 1.05), (.48, 1.0), (.70, .87), (.87, .63), (.96, .36), (1., .15)]
    secs = []
    for j in range(n + 1):
        t = 2 * math.pi * j / n; sec = []
        for f, rad in profile:
            w = 1 + .11 * math.sin(3 * t + ph[0] + 3 * f) + .07 * math.sin(7 * t - ph[1]) + .05 * math.sin(2 * t + 7 * f + ph[2])
            sec.append((x + math.cos(t) * a * rad * w + lean * f, d + math.sin(t) * b * rad * w, h * f))
        secs.append(sec)
    rr = (.5, 0, 1, 1) if clear else (0, 0, .5, 1)
    edges = [('shiny_curb_bags', (rr[0], rr[1] + (1 - profile[k + 1][0]) * (rr[3] - rr[1]), rr[2], rr[1] + (1 - profile[k][0]) * (rr[3] - rr[1])), None) for k in range(len(profile) - 1)]
    loft(m, secs, edges, [j / n for j in range(n + 1)], closed=False, smooth=True)
    disc(m, (x + lean, d, h * .995), a * .15, 'shiny_curb_bags', rr, 10)
    ball(m, (x + lean, d, h + .04), (.055, .042, .06), 'shiny_curb_bags', rr, 8, 5, wobble=.4, seed=seed + 1)

def build(m):
    m.top(.010, -1.5, 1.5, -.65, .65, 'decal_bag_shade', (0, 0, 1, 1))
    pile = [(-1.05, .05, .34, .27, .66, 3, .05, 0), (-.62, -.16, .37, .30, .74, 5, -.04, 0), (-.18, .14, .32, .26, .60, 7, .06, 1),
            (.24, -.12, .36, .29, .80, 9, -.05, 0), (.66, .12, .30, .25, .58, 11, .03, 0), (1.05, -.08, .33, .27, .68, 13, 0., 0),
            (-.40, .02, .28, .23, .50, 17, .10, 0), (.45, .05, .26, .21, .94, 19, -.08, 1)]
    for x, d, a, b, h, seed, lean, clear in pile: _sack(m, x, d, a, b, h, seed, lean, bool(clear))
    _sack(m, .78, -.28, .30, .24, .34, 23, .18)   # one that gave up and lies on its side of the heap
    m.box(-.05, .34, -.46, -.34, 0, .035, 'flat_bag_card', scale=.2)   # flattened cardboard underfoot

def small(m):
    m.top(.010, -.8, .8, -.55, .55, 'decal_bag_shade', (0, 0, 1, 1))
    for x, d, a, b, h, seed, lean, clear in ((-.35, 0, .34, .28, .70, 31, .04, 0), (.12, -.12, .32, .26, .62, 37, -.06, 0), (.48, .10, .27, .22, .52, 41, .02, 1)):
        _sack(m, x, d, a, b, h, seed, lean, bool(clear))
PIECES = {'trash_bags_small': small}

def paint():
    a = np.zeros((256, 512, 3), 'f4'); a[:, :256] = .045; a[:, 256:] = (.34, .36, .34)
    n = noise(256, 512, [(28, 1), (7, .8), (3, .5)], 8)
    a[:, :256] += (n[:, :256] ** 3 * .30)[..., None]          # the shine comes in patches, where the plastic stretched
    a[:, 256:] *= (.65 + .6 * n[:, 256:])[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(2)
    for i in range(70):   # cups and paper showing through the clear one
        x, y = 265 + rng.random() * 235, rng.random() * 240
        d.ellipse((x, y, x + 10 + rng.random() * 16, y + 7 + rng.random() * 10), fill=[(225, 220, 208), (170, 60, 45), (70, 100, 150), (200, 180, 150)][i % 4])
    for i in range(46):   # creases catching the light
        x, y = rng.random() * 250, rng.random() * 256; d.line((x, y, x + 18 - rng.random() * 36, y + 30 + rng.random() * 50), fill=(95, 100, 108), width=2)
    c = np.ones((128, 128, 3), 'f4') * np.array((.55, .42, .28)); c *= (.7 + .45 * noise(128, 128, [(30, 1), (6, .5)], 4))[..., None]
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .6
    return {'shiny_curb_bags': pic, 'flat_bag_card': c, 'decal_bag_shade': sh}

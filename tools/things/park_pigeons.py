# Pigeons working the park path, heads down over something somebody dropped, and two of them up on the railing.
def _pigeon(m, x, d, turn, seed, peck=0., lift=0.):
    rng = np.random.default_rng(seed); c, s = math.cos(turn), math.sin(turn)
    at = lambda a, b, h: (x + a * c - b * s, d + a * s + b * c, h + lift)
    kind = seed % 4
    rr = (kind / 4, 0, kind / 4 + .25, 1)
    # body, tipped forward, with the tail fanned out behind
    for i, (b, r, h) in enumerate(((-.02, .062, .16), (.06, .068, .17), (.14, .055, .15))):
        p = at(0, b, h - peck * .04); ball(m, p, (r, r * 1.25, r * .92), 'soft_pigeons', rr, 12, 8, wobble=.08, seed=seed + i)
    slab(m, at(-.045, .16, .15), (.09 * c, .09 * s, 0), (-.16 * s + .02 * c, .16 * c + .02 * s, .035), (0, 0, .012), 'soft_pigeons', rr, skip='lru')
    # neck and head, down if it's pecking
    head = at(0, -.13 - peck * .05, .26 - peck * .17)
    rod(m, at(0, -.05, .18), head, .032, 'soft_pigeons', 9, rr=(kind / 4 + .12, .6, kind / 4 + .25, 1), r2=.026)
    ball(m, head, (.036, .042, .036), 'soft_pigeons', rr, 11, 8, wobble=.06, seed=seed + 7)
    rod(m, head, at(0, -.20 - peck * .05, .24 - peck * .19), .008, 'dark', 6, r2=.002)
    for a in (-.028, .028): rod(m, at(a, .03, .10), at(a, .03, 0), .006, 'flat_park_pigeon_feet', 6)
    for a in (-.028, .028):
        for t in (-.5, 0, .5): rod(m, at(a, .03, .006), at(a + t * .035, -.015, .006), .004, 'flat_park_pigeon_feet', 5)

def build(m):
    rng = np.random.default_rng(15)
    # the flock, in a loose ring round the food
    for i in range(26):
        a = rng.random() * 6.28; r = .25 + rng.random() ** .7 * 1.55
        x, d = math.cos(a) * r * 1.35, math.sin(a) * r
        _pigeon(m, x, d, math.atan2(-x, -d) + math.pi + (rng.random() - .5) * 1.5, 30 + i * 7, peck=1.0 if i % 3 else .25)
    for i in range(7):   # the ones that gave up on it
        _pigeon(m, -2.4 + i * .8 + rng.random() * .4, 1.9 + rng.random() * .8, rng.random() * 6.28, 300 + i * 11)
    for i in range(46):  # what they're after
        a = rng.random() * 6.28; r = rng.random() ** .6 * .8
        ball(m, (math.cos(a) * r, math.sin(a) * r * .8, .012), (.028, .020, .012), 'cream', (0, 0, 1, 1), 7, 5, wobble=.5, seed=i + 500)
    m.box(.55, .85, .62, .86, .01, .045, 'cream', scale=.2)   # the bag it came in

def paint():
    a = np.zeros((256, 1024, 3), 'f4')
    cols = [(.52, .54, .60), (.34, .36, .42), (.78, .78, .80), (.46, .38, .34)]
    pic = None
    for i, c in enumerate(cols): a[:, i * 256:(i + 1) * 256] = c
    a *= (.78 + .38 * noise(256, 1024, [(30, 1), (8, .6)], 5))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(3)
    for i in range(4):
        x = i * 256
        d.rectangle((x + 30, 90, x + 226, 112), fill=(38, 40, 48)); d.rectangle((x + 30, 128, x + 226, 148), fill=(38, 40, 48))   # wing bars
        d.rectangle((x + 128, 154, x + 256, 256), fill=(36, 110, 96) if i != 3 else (90, 60, 110))   # the green neck
        for k in range(160):
            xx, yy = x + rng.random() * 256, rng.random() * 256; d.line((xx, yy, xx + 14, yy + 5), fill=(70, 74, 84), width=2)
    return {'soft_pigeons': pic, 'flat_park_pigeon_feet': np.ones((128, 128, 3), 'f4') * np.array((.72, .30, .26))}

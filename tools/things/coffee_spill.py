# Coffee somebody dropped and everybody else walked through. The pool dried with a dark
# rim where it stopped, droplets went further than you would think, and a few prints
# lead away getting weaker, because the first shoe through it took most of it with them.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.006, -1.0, 1.0, -1.0, 1.0, 'decal_coffee_spill', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'coffee_spill_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, cx, cy, rad, way):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:S, 0:S].astype('f4')
        wob = noise(S, S, [(70, 1), (24, .7), (9, .45)], seed)
        dist = np.hypot((xx / S - cx) * 1.15, yy / S - cy) / rad + .95 * (wob - .5)
        pool = np.clip((1 - dist) / .12, 0, 1)
        rim = np.exp(-((dist - .97) / .055) ** 2) * np.clip(wob * 1.8 - .25, 0, 1)
        tide = np.exp(-((dist - .68) / .04) ** 2) * .5
        n2 = noise(S, S, [(16, 1), (6, .7)], seed + 1)
        a = np.clip(pool * (.30 + .22 * n2) + rim * .55 + tide * .25, 0, .85)
        c = np.array((.23, .13, .07))[None, None] * (.85 + .3 * n2)[..., None]
        img = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
        d = ImageDraw.Draw(img)
        for _ in range(48):                       # droplets, thick near the pool
            ang = float(r.random() * 6.28); far = rad * float(r.uniform(1.0, 2.6)) ** 1.4
            px, py = (cx + np.cos(ang) * far) * S, (cy + np.sin(ang) * far) * S
            q = float(r.uniform(1, 4.5)) * (1.4 - far)
            if q > .6: d.ellipse((px - q, py - q * .8, px + q, py + q * .8), fill=(66, 38, 20, int(r.uniform(90, 200))))
        # prints leading away: a sole is a toe, a waist and a heel, with tread across it
        px, py = cx * S, cy * S
        for k in range(5):
            px += np.cos(way) * 34 + np.cos(way + 1.57) * (9 if k % 2 else -9)
            py += np.sin(way) * 34 + np.sin(way + 1.57) * (9 if k % 2 else -9)
            strength = int(190 * .60 ** k)
            sole = Image.new('RGBA', (30, 52), (0, 0, 0, 0)); sd = ImageDraw.Draw(sole)
            sd.ellipse((3, 1, 27, 34), fill=(70, 42, 22, strength))
            sd.ellipse((6, 38, 24, 51), fill=(70, 42, 22, strength))
            sd.rectangle((10, 28, 20, 42), fill=(70, 42, 22, strength // 2))
            arr = np.asarray(sole).astype('f4')
            for t in range(4, 50, 5): arr[t:t + 2, :, 3] *= .25
            sole = Image.fromarray(arr.astype('u1'))
            sole = sole.filter(ImageFilter.GaussianBlur(1.0))
            sole = sole.rotate(-np.degrees(way) - 90 + float(r.normal(0, 7)), expand=True, resample=Image.BICUBIC)
            img.paste(sole, (int(px - sole.width / 2), int(py - sole.height / 2)), sole)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, .36, .42, .19, .5), one(23, .62, .35, .14, 2.4), one(37, .42, .60, .22, -0.7), one(51, .55, .48, .12, 3.6)]
    return {'decal_coffee_spill': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

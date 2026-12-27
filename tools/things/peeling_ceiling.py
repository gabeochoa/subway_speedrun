# Paint coming off the ceilings in sheets. An older color shows where it has gone, the
# edge curls and holds a shadow, and cracks run out from each patch into paint that is
# only thinking about it.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(0, -1.0, 1.0, -.75, .75, 'decal_peeling_ceiling', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2), -1)
        return []
    return build
PIECES = {f'peeling_ceiling_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, patches):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        yy, xx = np.mgrid[0:S, 0:S].astype('f4')
        n1 = noise(S, S, [(60, 1), (20, .8), (8, .6)], seed)
        for cx, cy, rad, tone in patches:
            dist = np.hypot(xx / S - cx, (yy / S - cy) * 1.25) / rad + .85 * (n1 - .5)
            gone = np.clip((1 - dist) / .07, 0, 1) * .68
            n2 = noise(S, S, [(14, 1), (6, .8)], seed + 1)
            c = np.array(tone)[None, None] * (.78 + .30 * n2 + .12 * n1)[..., None]
            c *= (1 - .34 * np.exp(-((dist - .86) / .07) ** 2))[..., None]   # shadow under the curl
            p = Image.fromarray((np.clip(np.dstack([c, gone]), 0, 1) * 255).astype('u1'))
            img.paste(p, (0, 0), p)
            # the curled flap itself, pale where it catches the light from below
            flap = np.exp(-((dist - 1.05) / .055) ** 2) * np.clip(noise(S, S, [(46, 1)], seed + 2) * 2.0 - .55, 0, 1)
            c2 = np.array((.88, .85, .78))[None, None] * (.90 + .14 * n2)[..., None]
            p = Image.fromarray((np.clip(np.dstack([c2, flap]), 0, 1) * 255).astype('u1'))
            img.paste(p, (0, 0), p)
            d = ImageDraw.Draw(img)
            for _ in range(7):                       # cracks running out of it
                ang = float(r.random() * 6.28); px, py = cx * S + np.cos(ang) * rad * S * .8, cy * S + np.sin(ang) * rad * S * .65
                pts = []
                for k in range(12):
                    pts.append((px, py)); ang += float(r.normal(0, .35)); px += np.cos(ang) * 8; py += np.sin(ang) * 8
                d.line(pts, fill=(74, 68, 58, 76), width=1)
            for _ in range(10):                      # blisters round about
                ang = float(r.random() * 6.28); far = rad * float(r.uniform(1.05, 1.8))
                px, py = (cx + np.cos(ang) * far) * S, (cy + np.sin(ang) * far * .8) * S; q = float(r.uniform(3, 10))
                d.ellipse((px - q, py - q * .8, px + q, py + q * .8), fill=(150, 142, 126, 70))
                d.arc((px - q, py - q * .8, px + q, py + q * .8), 200, 40, fill=(92, 86, 74, 150), width=2)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, [(.42, .46, .19, (.64, .66, .60)), (.78, .72, .13, (.60, .57, .50))]),
         one(23, [(.55, .42, .15, (.70, .66, .58))]),
         one(37, [(.36, .58, .17, (.62, .64, .64)), (.74, .30, .16, (.63, .58, .48))]),
         one(51, [(.50, .50, .13, (.68, .65, .58))])]
    return {'decal_peeling_ceiling': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

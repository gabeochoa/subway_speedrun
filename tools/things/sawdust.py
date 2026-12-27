# Sawdust thrown over something nobody wants to discuss, swept into a rough pile with
# broom tracks through it and a few prints where people did not notice in time.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.008, -.75, .75, -.6, .6, 'decal_sawdust', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'sawdust_{c}': piece(i % 2, i // 2) for i, c in enumerate('ab')}

def paint():
    S = 256
    def one(seed):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:S, 0:S].astype('f4')
        n1 = noise(S, S, [(80, 1), (28, .7), (10, .5)], seed)
        grain = np.asarray(Image.fromarray(r.random((S, S)).astype('f4')).resize((S, S)))
        dist = np.hypot((xx / S - .46) * 1.2, yy / S - .5) / .36 + .55 * (n1 - .5)
        pile = np.clip((1 - dist) / .18, 0, 1)
        c = np.array((.74, .60, .38))[None, None] * (.72 + .38 * grain + .14 * n1)[..., None]
        c *= (1 - .30 * np.clip(grain * 2.6 - 1.9, 0, 1))[..., None]
        a = pile * (.75 + .25 * grain)
        img = Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype('u1'))
        d = ImageDraw.Draw(img)
        for k in range(16):                       # broom tracks, fanning from one side
            y = 40 + k * 12 + float(r.normal(0, 3))
            pts = [(20 + t * 190, y + 26 * np.sin(t * 2.2 + k * .3) * t) for t in np.linspace(0, 1, 18)]
            d.line(pts, fill=(150, 118, 72, 90), width=2)
        for _ in range(420):                      # grains shaken well outside the pile
            ang = float(r.random() * 6.28); far = float(r.uniform(.3, .62))
            px, py = (.46 + np.cos(ang) * far * .85) * S, (.5 + np.sin(ang) * far) * S
            d.line([(px, py), (px + float(r.normal(0, 3)), py + float(r.normal(0, 3)))],
                   fill=(188, 152, 96, int(r.uniform(120, 255))), width=1)
        for px, py, ang in ((86, 150, 18), (128, 118, -8), (172, 84, 24)):
            sole = Image.new('RGBA', (24, 48), (0, 0, 0, 0)); sd = ImageDraw.Draw(sole)
            sd.ellipse((2, 1, 22, 30), fill=(96, 76, 50, 150)); sd.ellipse((5, 34, 19, 47), fill=(96, 76, 50, 150))
            arr = np.asarray(sole).astype('f4')
            for t in range(4, 48, 5): arr[t:t + 2, :, 3] *= .35
            sole = Image.fromarray(arr.astype('u1')).filter(ImageFilter.GaussianBlur(1.0)).rotate(ang, expand=True)
            img.paste(sole, (px, py), sole)
        return np.asarray(img).astype('f4') / 255
    q = [one(11), one(29)]; blank = np.zeros_like(q[0])
    return {'decal_sawdust': np.vstack([np.hstack(q), np.hstack([blank, blank])])}

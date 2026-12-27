# The last time somebody painted the ceiling, the floor kept the evidence: drops in
# the ceiling's cream and the columns' green, a roller tray outline, and footprints
# through the worst of it.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.006, -.9, .9, -.9, .9, 'decal_paint_drops', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'paint_drops_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, tone, tray):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for _ in range(105):
            px = S / 2 + float(r.normal(0, 58)); py = S / 2 + float(r.normal(0, 55))
            q = float(r.uniform(.8, 3.2)) * (2.6 if r.random() < .07 else 1)
            al = int(r.uniform(150, 255))
            d.ellipse((px - q, py - q * .85, px + q, py + q * .85), fill=(*tone, al))
            if r.random() < .3:      # a drop that splashed
                for _ in range(6):
                    ang = float(r.random() * 6.28); far = q * float(r.uniform(1.6, 3.4))
                    d.ellipse((px + np.cos(ang) * far - 1, py + np.sin(ang) * far - 1, px + np.cos(ang) * far + 1.4, py + np.sin(ang) * far + 1.4), fill=(*tone, al))
        if tray:
            x0, y0 = 58, 150
            d.rectangle((x0, y0, x0 + 92, y0 + 66), outline=(*tone, 190), width=4)
            d.rectangle((x0 + 6, y0 + 6, x0 + 86, y0 + 24), fill=(*tone, 70))
        for px, py, ang in ((110, 170, 20), (150, 130, 4), (190, 96, 28)):
            sole = Image.new('RGBA', (22, 46), (0, 0, 0, 0)); sd = ImageDraw.Draw(sole)
            sd.ellipse((2, 1, 20, 29), fill=(*tone, 130)); sd.ellipse((5, 33, 17, 45), fill=(*tone, 130))
            arr = np.asarray(sole).astype('f4')
            for t in range(4, 46, 5): arr[t:t + 2, :, 3] *= .3
            sole = Image.fromarray(arr.astype('u1')).rotate(ang, expand=True)
            img.paste(sole, (px, py), sole)
        a = np.asarray(img).astype('f4')
        n = noise(S, S, [(30, 1), (9, .7)], seed + 1)
        a[..., 3] *= np.clip(n * 1.7 - .15, .25, 1)      # shoes have taken some of it away
        return a / 255
    q = [one(11, (224, 218, 198), 1), one(23, (36, 84, 62), 0), one(37, (224, 218, 198), 0), one(51, (36, 60, 92), 1)]
    return {'decal_paint_drops': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

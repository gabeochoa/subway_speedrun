# Salt walked in off the sidewalk. A pale crust where people come in, strong at the
# stairs and giving out a few metres inside, with the slush prints worn into it.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.005, -1.2, 1.2, -1.7, 1.7, 'decal_salt_stains', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'salt_stains_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    W, H = 256, 256
    def one(seed, much):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:H, 0:W].astype('f4')
        v = yy / H                                     # 0 at the stairs, 1 well inside
        n1 = noise(H, W, [(90, 1), (34, .8), (12, .6)], seed)
        n2 = noise(H, W, [(10, 1), (5, .8)], seed + 1)
        lanes = np.exp(-((xx / W - .34) / .17) ** 2) + .85 * np.exp(-((xx / W - .68) / .15) ** 2)
        body = np.clip((1 - v) ** 1.5 * lanes * (.45 + .75 * n1) - .10, 0, 1)
        crust = np.clip(body * 1.3 - .25, 0, 1) * np.clip(n2 * 1.8 - .3, 0, 1)
        img = np.zeros((H, W, 4), 'f4')
        img[..., :3] = np.array((.86, .85, .80)) * (.86 + .18 * n2)[..., None]
        img[..., 3] = np.clip((body * .34 + crust * .58) * much, 0, .9)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
        for lane in (.34, .68):                        # prints, weaker as they go in
            for k in range(7):
                px = lane * W + (10 if k % 2 else -10) + float(r.normal(0, 6)); py = 16 + k * 34
                strength = int(150 * (1 - k / 8))
                sole = Image.new('RGBA', (22, 44), (0, 0, 0, 0)); sd = ImageDraw.Draw(sole)
                sd.ellipse((2, 1, 20, 28), fill=(238, 236, 228, strength)); sd.ellipse((5, 32, 17, 43), fill=(238, 236, 228, strength))
                arr = np.asarray(sole).astype('f4')
                for t in range(4, 44, 5): arr[t:t + 2, :, 3] *= .3
                sole = Image.fromarray(arr.astype('u1')).filter(ImageFilter.GaussianBlur(1.1))
                sole = sole.rotate(float(r.normal(0, 8)), expand=True, resample=Image.BICUBIC)
                im.paste(sole, (int(px - sole.width / 2), int(py)), sole)
        return np.asarray(im).astype('f4') / 255
    q = [one(11, 1.1), one(23, .85), one(37, 1.25), one(51, .7)]
    return {'decal_salt_stains': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

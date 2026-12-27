# Leaves that blew down the street stairs and settled where the wind gives up. Brown,
# curled, trodden flat in the middle of each pile and looser at the edges.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.008, -.65, .65, -.5, .5, 'decal_dry_leaves', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'dry_leaves_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    W, H = 256, 256
    def leaf(r, tone):
        w, h = int(r.uniform(22, 40)), int(r.uniform(34, 58))
        img = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        # a plane-tree leaf, roughly: lobes off a middle rib
        pts = []
        for t in np.linspace(-1, 1, 23):
            spread = (1 - abs(t) ** 1.6) * (0.72 + .38 * np.cos(t * 7.5) ** 2)
            pts.append((w + spread * w * .92, h + t * h * .96))
        for t in np.linspace(1, -1, 23):
            spread = (1 - abs(t) ** 1.6) * (0.72 + .38 * np.cos(t * 7.5 + .6) ** 2)
            pts.append((w - spread * w * .92, h + t * h * .96))
        d.polygon(pts, fill=(*tone, 255))
        rib = tuple(int(v * .62) for v in tone)
        d.line([(w, 4), (w, h * 2 - 4)], fill=(*rib, 255), width=3)
        for t in np.linspace(-.8, .8, 7):
            for s in (-1, 1): d.line([(w, h + t * h), (w + s * w * .72 * (1 - abs(t)), h + t * h - h * .18)], fill=(*rib, 200), width=2)
        a = np.asarray(img).astype('f4')
        n = noise(h * 2, w * 2, [(22, 1), (8, .7)], int(r.integers(1, 999)))
        a[..., :3] *= (.72 + .42 * n)[..., None]
        # curled: one side catches the light, the other doesn't
        a[..., :3] *= np.linspace(.72, 1.12, w * 2)[None, :, None] if r.random() < .5 else np.linspace(1.12, .72, w * 2)[None, :, None]
        return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
    def one(seed, n):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        tones = [(122, 82, 38), (146, 102, 48), (96, 68, 36), (158, 116, 58), (84, 72, 42), (132, 74, 34)]
        for k in range(n):
            # a pile, not a scatter: most of them land near the middle
            px = W / 2 + float(r.normal(0, W * .20)); py = H / 2 + float(r.normal(0, H * .17))
            lf = leaf(r, tones[int(r.integers(0, len(tones)))])
            if k < n * .45:      # the bottom layer is trodden and dark
                a = np.asarray(lf).astype('f4'); a[..., :3] *= .62; lf = Image.fromarray(a.astype('u1'))
            lf = lf.rotate(float(r.random() * 360), expand=True, resample=Image.BICUBIC)
            shadow = Image.new('RGBA', lf.size, (0, 0, 0, 0))
            shadow.paste((30, 26, 20, 120), (0, 0), lf.split()[3])
            img.paste(shadow, (int(px - lf.width / 2 + 3), int(py - lf.height / 2 + 4)), shadow)
            img.paste(lf, (int(px - lf.width / 2), int(py - lf.height / 2)), lf)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, 46), one(23, 30), one(37, 58), one(51, 22)]
    return {'decal_dry_leaves': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

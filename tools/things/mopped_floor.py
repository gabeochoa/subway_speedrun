# Half the corridor has just been mopped. The sign was already built; this is the wet half.
FLOOR = False
def build(m):
    m.top(.035, -1.35, 1.35, -.78, .78, 'decal_mopped_floor', (0, 0, 1, 1)); return []
def paint():
    rng = np.random.default_rng(12); W, H = 512, 256
    y, x = np.mgrid[:H, :W]
    edge = noise(H, W, [(70, 1), (18, .5)], 6) - .5
    inside = np.clip((np.minimum(np.minimum(x / 34, (W - x) / 34), np.minimum(y / 26, (H - y) / 26)) + edge * 1.4), 0, 1)
    a = inside * (.74 + .14 * noise(H, W, [(50, 1), (9, .6)], 3))
    pic = Image.fromarray(np.dstack([np.full((H, W), 22), np.full((H, W), 24), np.full((H, W), 26), np.clip(a, 0, 1) * 255]).astype('u1'), 'RGBA')
    q = ImageDraw.Draw(pic)
    # a plain wet sheen reads better than drawn arcs at a glancing angle
    for i in range(60):            # drips thrown past the edge, and suds that have not settled
        cx, cy = rng.random() * W, rng.random() * H; s = rng.random() * 4 + 1
        q.ellipse((cx, cy, cx + s * 2.4, cy + s), fill=(18, 20, 24, 80) if rng.random() < .75 else (150, 155, 158, 40))
    for i in range(7):              # somebody walked through it anyway
        cx, cy, s = 60 + i * 66, 150 + (i % 2) * 44 + rng.normal(0, 6), 1 if i % 2 else -1
        q.ellipse((cx, cy, cx + 30, cy + 12), fill=(10, 11, 13, 88)); q.ellipse((cx - 8, cy, cx + 2, cy + 10), fill=(10, 11, 13, 76))
    blur = pic.filter(ImageFilter.GaussianBlur(2.6))
    return {'decal_mopped_floor': blur}

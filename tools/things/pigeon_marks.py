# Under where the pigeons sit. White and gray, thickest in a line under the railing,
# and old enough in places to have gone to crust.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.006, -1.1, 1.1, -.45, .45, 'decal_pigeon_marks', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'pigeon_marks_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    W, H = 256, 256
    def one(seed, n):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for _ in range(n):
            # a line down the middle, because the railing is a line
            px = float(r.uniform(8, W - 8)); py = H / 2 + float(r.normal(0, 26))
            q = float(r.uniform(1.5, 6.5)) * (1 if r.random() < .8 else 1.9)
            old = r.random() < .45
            tone = (142, 140, 132) if old else (188, 186, 178)
            for k in range(int(r.uniform(3, 9))):
                ox, oy = float(r.normal(0, q * .7)), float(r.normal(0, q * .45)); s = q * float(r.uniform(.35, .8))
                d.ellipse((px + ox - s, py + oy - s * .75, px + ox + s, py + oy + s * .75),
                          fill=(*tone, int(r.uniform(100, 210))))
            if r.random() < .6:      # the dark middle every dropping has
                d.ellipse((px - q * .32, py - q * .24, px + q * .32, py + q * .24), fill=(74, 78, 66, 220))
        for _ in range(7):           # feathers
            px, py = float(r.uniform(20, W - 20)), H / 2 + float(r.normal(0, 44)); ang = float(r.random() * 6.28)
            u = (np.cos(ang), np.sin(ang)); v = (-np.sin(ang), np.cos(ang)); ln = float(r.uniform(18, 34))
            pts = [(px + u[0] * t * ln + v[0] * np.sin(t * 3.14) * 5, py + u[1] * t * ln + v[1] * np.sin(t * 3.14) * 5) for t in np.linspace(0, 1, 9)]
            pts += [(px + u[0] * t * ln - v[0] * np.sin(t * 3.14) * 5, py + u[1] * t * ln - v[1] * np.sin(t * 3.14) * 5) for t in np.linspace(1, 0, 9)]
            d.polygon(pts, fill=(150, 152, 158, 235))
            d.line([(px, py), (px + u[0] * ln, py + u[1] * ln)], fill=(100, 102, 108, 255), width=1)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, 130), one(23, 80), one(37, 165), one(51, 60)]
    return {'decal_pigeon_marks': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

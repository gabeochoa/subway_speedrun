# The round stickers from 2020, worn nearly off. Six years of shoes have taken the
# middle out of most of them, so what is left is a teal ring, a ghost of the words,
# and adhesive that still holds the dirt.
FLOOR = False
def piece(i, j):
    def build(m):
        m.top(.005, -.19, .19, -.19, .19, 'decal_floor_stickers', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'floor_stickers_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, worn):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        d.ellipse((10, 10, S - 10, S - 10), fill=(18, 108, 112, 255))
        d.ellipse((24, 24, S - 24, S - 24), outline=(235, 240, 238, 255), width=6)
        d.text((S / 2, S / 2 - 30), 'PLEASE', font=font(30), fill=(235, 240, 238, 255), anchor='mm')
        d.text((S / 2, S / 2 + 8), 'STAND', font=font(44), fill=(235, 240, 238, 255), anchor='mm')
        d.text((S / 2, S / 2 + 50), 'HERE', font=font(44), fill=(235, 240, 238, 255), anchor='mm')
        a = np.asarray(img).astype('f4') / 255
        yy, xx = np.mgrid[0:S, 0:S].astype('f4')
        dist = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
        n1 = noise(S, S, [(80, 1), (28, .8), (10, .6)], seed)
        n2 = noise(S, S, [(9, 1), (4, .8)], seed + 1)
        # shoes wear the middle first, then work in from whichever side people come
        side = np.clip((xx / S - .3) * 1.2, 0, 1) if seed % 2 else np.clip((.7 - yy / S) * 1.2, 0, 1)
        keep = np.clip((n1 * 1.25 + dist * .55 - worn - .28 * side) / .30, 0, 1)
        keep *= np.clip(n2 * 2.2 - .35, 0, 1)
        glue = np.clip((1.0 - dist) / .06, 0, 1) * (1 - keep) * .38     # adhesive stays dark
        out = np.zeros_like(a)
        out[..., :3] = np.array((.16, .15, .13))
        out[..., 3] = glue * (dist < 1.02)
        k = (keep * a[..., 3])[..., None]
        out[..., :3] = out[..., :3] * (1 - k) + a[..., :3] * (.72 + .28 * n2)[..., None] * k
        out[..., 3] = np.maximum(out[..., 3], keep * a[..., 3] * .92)
        # a lifted, torn edge on two of them
        img = Image.fromarray((np.clip(out, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(img)
        if seed % 3 == 2:
            d.polygon([(214, 226), (238, 210), (230, 238)], fill=(196, 192, 178, 220))
            d.line([(214, 226), (238, 210)], fill=(90, 86, 78, 255), width=2)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, .52), one(23, .72), one(38, .38), one(51, .86)]
    return {'decal_floor_stickers': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

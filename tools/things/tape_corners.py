# Notices come down and their tape doesn't. Yellowed corners, a pale ghost where the
# paper kept the dirt off, and now and then a torn scrap still stuck to one corner.
FLOOR = False
def piece(i, j):
    def build(m):
        m.front(-.004, -.26, .26, 1.28, 1.96, 'decal_tape_corners', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'tape_corners_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    W, H = 256, 256
    def one(seed, w, h, scrap):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        x0, y0 = (W - w) / 2 + float(r.normal(0, 6)), (H - h) / 2 + float(r.normal(0, 6))
        ghost = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(ghost)
        g.rectangle((x0, y0, x0 + w, y0 + h), fill=(232, 226, 208, 105))
        g.rectangle((x0, y0, x0 + w, y0 + h), outline=(105, 96, 80, 150), width=3)
        ghost = ghost.filter(ImageFilter.GaussianBlur(1.6)); img.paste(ghost, (0, 0), ghost)
        corners = [(x0, y0, -38), (x0 + w, y0, 38), (x0, y0 + h, 38), (x0 + w, y0 + h, -38)]
        for cx, cy, ang in corners:
            if r.random() < .18: continue                       # one usually came off clean
            ln, wid = int(r.uniform(34, 58)), int(r.uniform(13, 19))
            tape = Image.new('RGBA', (ln, wid), (0, 0, 0, 0)); t = ImageDraw.Draw(tape)
            n = noise(wid, ln, [(18, 1), (7, .7)], seed + int(cx) % 97)
            base = np.zeros((wid, ln, 4), 'f4')
            base[..., :3] = np.array((.78, .66, .42)) * (.88 + .2 * n)[..., None]
            base[..., 3] = .85 + .15 * n
            base[:, :2, 3] *= .5; base[:, -3:, 3] *= .35        # torn ends
            tape = Image.fromarray((np.clip(base, 0, 1) * 255).astype('u1'))
            t = ImageDraw.Draw(tape)
            for _ in range(7):                                   # wrinkles and trapped dirt
                px = float(r.uniform(0, ln)); t.line([(px, 0), (px + float(r.normal(0, 4)), wid)], fill=(120, 102, 70, 90), width=1)
            t.rectangle((0, 0, ln - 1, wid - 1), outline=(110, 94, 64, 110), width=1)
            tape = tape.rotate(ang + float(r.normal(0, 9)), expand=True, resample=Image.BICUBIC)
            img.paste(tape, (int(cx - tape.width / 2), int(cy - tape.height / 2)), tape)
        if scrap:
            cx, cy = corners[scrap - 1][:2]; d = ImageDraw.Draw(img)
            pts = [(cx + float(r.normal(0, 3)), cy), (cx + 34, cy + 4), (cx + 26, cy + 18), (cx + 30, cy + 30),
                   (cx + 10, cy + 24), (cx + 4, cy + 34), (cx - 2, cy + 14)]
            d.polygon([(x + 2, y + 3) for x, y in pts], fill=(60, 56, 50, 110))   # it lifts off the tile
            d.polygon(pts, fill=(232, 228, 216, 255))
            d.line([(cx + 4, cy + 10), (cx + 24, cy + 12)], fill=(150, 148, 142, 200), width=2)
            d.line([(cx + 4, cy + 17), (cx + 18, cy + 19)], fill=(170, 168, 162, 200), width=2)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, 150, 196, 1), one(23, 132, 172, 0), one(37, 176, 128, 4), one(51, 118, 154, 0)]
    return {'decal_tape_corners': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

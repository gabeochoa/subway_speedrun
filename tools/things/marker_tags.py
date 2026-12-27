# Marker tags somebody tried to clean off the tile. The solvent took the glaze clean
# and left the ink in the grout, so what survives is a ghost, a few hard strokes, and
# the pale rectangle where the rag went. The letters are nobody's.
FLOOR = False
LO, HI = .85, 1.85
def piece(i, j):
    def build(m):
        m.front(-.004, -.55, .55, LO, HI, 'decal_marker_tags', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'marker_tags_{c}': piece(i % 2, i // 2) for i, c in enumerate('abcd')}

def paint():
    S = 256
    def one(seed, word, ink, cleaned):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        # the rag's pale rectangle
        rect = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(rect)
        d.rectangle((26, 74, S - 22, 186), fill=(240, 236, 224, int(95 * cleaned)))
        rect = rect.filter(ImageFilter.GaussianBlur(7)); img.paste(rect, (0, 0), rect)
        # letters drawn as strokes, leaning, with a drips and an underline flourish
        tag = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(tag)
        x = 38.
        for ch in word:
            w = float(r.uniform(30, 44)); top = float(r.uniform(88, 104)); bot = top + float(r.uniform(52, 70))
            def stroke(pts, width=7):
                d.line(pts, fill=(*ink, 255), width=width, joint='curve')
            lean = 10
            if ch in 'AEFHKMN': stroke([(x, bot), (x + lean, top)])
            if ch in 'AHKMN': stroke([(x + w, bot), (x + w - 4, top + 6)])
            if ch in 'AEFH': stroke([(x + 2, (top + bot) / 2), (x + w - 2, (top + bot) / 2 - 5)])
            if ch in 'EF': stroke([(x + lean, top), (x + w, top - 3)])
            if ch == 'E': stroke([(x, bot), (x + w, bot - 4)])
            if ch == 'M': stroke([(x + lean, top), (x + w / 2, (top + bot) / 2), (x + w - 4, top + 6)])
            if ch == 'N': stroke([(x + lean, top), (x + w, bot)])
            if ch == 'K': stroke([(x + w, top), (x + 6, (top + bot) / 2), (x + w, bot)])
            if ch in 'OSCZ':
                d.arc((x, top, x + w, bot), 300 if ch == 'C' else 0, 240 if ch == 'C' else 360, fill=(*ink, 255), width=7)
            if ch == 'S': d.arc((x, top + 22, x + w, bot + 8), 250, 120, fill=(*ink, 255), width=7)
            if ch == 'R':
                stroke([(x, bot), (x + lean, top)]); d.arc((x + 4, top, x + w, (top + bot) / 2 + 8), 270, 110, fill=(*ink, 255), width=7)
                stroke([(x + w * .45, (top + bot) / 2), (x + w + 4, bot)])
            if ch == 'V': stroke([(x, top), (x + w / 2, bot), (x + w, top - 4)])
            if ch == 'T': stroke([(x, top), (x + w, top - 5)]); stroke([(x + w / 2 + 6, top), (x + w / 2, bot)])
            if ch == 'L': stroke([(x + lean, top), (x, bot), (x + w, bot - 3)])
            if r.random() < .6:      # a drip running out of a stroke
                px = x + float(r.uniform(0, w)); ln = float(r.uniform(10, 34))
                d.line([(px, bot - 8), (px, bot - 8 + ln)], fill=(*ink, 220), width=3)
            x += w + float(r.uniform(2, 10))
        d.line([(34, 196), (S - 46, 184), (S - 30, 168)], fill=(*ink, 255), width=5)
        a = np.asarray(tag).astype('f4')
        n1 = noise(S, S, [(70, 1), (24, .8), (9, .6)], seed + 1)
        # cleaning takes most of it, unevenly: a ghost everywhere, hard ink in patches
        keep = np.clip(1 - cleaned + (n1 - .5) * 1.5, .10, 1)
        a[..., 3] *= keep
        ghost = Image.fromarray(np.clip(a, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(2.4))
        g = np.asarray(ghost).astype('f4'); g[..., 3] *= .42
        img.paste(Image.fromarray(g.astype('u1')), (0, 0), Image.fromarray(g.astype('u1')))
        tag = Image.fromarray(np.clip(a, 0, 255).astype('u1')); img.paste(tag, (0, 0), tag)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, 'VESK', (30, 30, 36), .72), one(23, 'MORF', (168, 172, 180), .55),
         one(37, 'TANE', (34, 44, 96), .85), one(51, 'KREL', (30, 30, 36), .42)]
    return {'decal_marker_tags': np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])}

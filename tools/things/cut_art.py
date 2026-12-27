# Dark painted panels in cream riveted frames, in the girder band above the
# fence that looks down on the 4 5 6. The scenes are made up: the park after
# dark, rooftops, an arch, trains under a bridge. From the walkway they read
# the way the real ones do, mostly darkness with a lit window here and there.
FLOOR = False
def _panel(i):
    def build(m):
        # back at d 0, front toward -d; the frame stands a little proud
        m.box(-1.28, 1.28, -.055, 0, 0, .66, 'cream')
        m.front(-.058, -1.24, 1.24, .025, .635, 'flat_cut_art', (0, i / 4, 1, (i + 1) / 4))
        return []
    return build
PIECES = {f'cut_art_{c}': _panel(i) for i, c in enumerate('abcd')}

def paint():
    W, H = 512, 128
    def scene(kind, seed):
        r = np.random.default_rng(seed)
        n1 = noise(H, W, [(70, 1), (26, .7), (9, .5)], seed)
        sky = np.linspace(0, 1, H, dtype='f4')[:, None]
        base = (np.array((.16, .17, .17)) * (1 - sky[..., None]) + np.array((.24, .19, .14)) * sky[..., None]) * (.75 + .5 * n1)[..., None]
        im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('u1')).convert('RGBA')
        d = ImageDraw.Draw(im, 'RGBA')
        def windows(x0, x1, y0, y1, n, warm=(232, 190, 120)):
            for _ in range(max(1,n//3)):
                x = float(r.uniform(x0, x1)); y = float(r.uniform(y0, y1)); w = float(r.uniform(2, 5)); h = w * float(r.uniform(1.2, 2))
                d.rectangle((x, y, x + w, y + h), fill=(*warm, int(r.uniform(60, 150))))
        def skyline(base_y, lo, hi, tone, win):
            x = -10
            while x < W:
                w = float(r.uniform(26, 74)); h = float(r.uniform(lo, hi))
                d.rectangle((x, base_y - h, x + w, base_y), fill=(*tone, 235))
                if r.random() < .5: d.rectangle((x + w * .35, base_y - h - 7, x + w * .6, base_y - h), fill=(*tone, 235))
                windows(x + 4, x + w - 6, base_y - h + 6, base_y - 6, win)
                x += w + float(r.uniform(1, 9))
        def trees(y, n):
            for _ in range(n):
                x = float(r.uniform(0, W)); h = float(r.uniform(22, 46))
                d.line((x, y, x + float(r.uniform(-4, 4)), y - h), fill=(16, 18, 14, 255), width=3)
                for _ in range(26):
                    a = float(r.uniform(0, 6.28)); rad = float(r.uniform(0, 17)); cx = x + np.cos(a) * rad * 1.5; cy = y - h + np.sin(a) * rad * .62; s = float(r.uniform(4, 11))
                    c = r.choice([(24, 40, 26), (34, 54, 32), (18, 30, 24), (52, 62, 34)])
                    d.ellipse((cx - s, cy - s * .7, cx + s, cy + s * .7), fill=(*c, int(r.uniform(120, 235))))
        if kind == 0:      # the park at dusk, an arch in the middle
            skyline(84, 34, 70, (22, 24, 36), 7); trees(104, 13)
            d.rectangle((196, 38, 316, 104), fill=(88, 80, 66, 255))
            d.rectangle((196, 38, 316, 48), fill=(112, 102, 84, 255))
            d.pieslice((224, 52, 288, 116), 180, 360, fill=(12, 13, 18, 255)); d.rectangle((224, 84, 288, 104), fill=(12, 13, 18, 255))
            for x in (206, 296): d.rectangle((x, 52, x + 8, 104), fill=(70, 63, 52, 255))
            windows(0, W, 20, 70, 24)
        elif kind == 1:    # rooftops and water towers
            skyline(76, 42, 74, (18, 20, 32), 9); skyline(112, 26, 58, (30, 26, 24), 12)
            for x, y in ((92, 58), (330, 48), (438, 66)):
                d.rectangle((x, y, x + 30, y + 24), fill=(54, 42, 32, 255)); d.polygon([(x - 3, y), (x + 15, y - 13), (x + 33, y)], fill=(38, 30, 26, 255))
                for k in (2, 26): d.line((x + k, y + 24, x + k - 4, y + 46), fill=(24, 20, 18, 255), width=2)
        elif kind == 2:    # a train crossing under a bridge
            skyline(70, 30, 62, (20, 24, 34), 6)
            d.rectangle((0, 62, W, 72), fill=(36, 38, 40, 255))
            for x in range(8, W, 42): d.line((x, 72, x + 22, 40), fill=(36, 38, 40, 255), width=5); d.line((x + 22, 72, x, 40), fill=(30, 32, 34, 255), width=4)
            d.rectangle((0, 36, W, 42), fill=(40, 42, 44, 255))
            for i in range(4):
                x = 38 + i * 118; d.rounded_rectangle((x, 78, x + 110, 108), 5, fill=(96, 99, 102, 255))
                d.rectangle((x, 78, x + 110, 84), fill=(60, 62, 66, 255))
                for k in range(6): d.rectangle((x + 9 + k * 17, 88, x + 20 + k * 17, 99), fill=(226, 205, 150, 235))
            trees(122, 5)
        else:              # street lamps through bare trees
            skyline(88, 38, 76, (24, 22, 30), 10); trees(112, 9)
            for x in (60, 178, 300, 430):
                d.line((x, 116, x, 58), fill=(14, 14, 15, 255), width=3)
                for rad, a in ((13, 26), (8, 44), (4, 110)): d.ellipse((x - rad, 54 - rad, x + rad, 54 + rad), fill=(240, 205, 140, a))
                d.ellipse((x - 3, 51, x + 3, 57), fill=(238, 214, 170, 255))
            d.rectangle((0, 108, W, H), fill=(26, 24, 22, 160))
        for _ in range(420):   # broken color, the way mosaic and enamel catch light
            x = float(r.uniform(0, W)); y = float(r.uniform(0, H)); w = float(r.uniform(4, 15)); h = float(r.uniform(2, 6))
            c = r.choice([(38, 66, 66), (30, 52, 58), (74, 62, 42), (24, 34, 44), (56, 48, 58), (20, 42, 36)])
            d.rectangle((x, y, x + w, y + h), fill=(*c, int(r.uniform(28, 92))))
        # decades in a subway: grime, a drip or two, paint gone dull
        g = np.asarray(im).astype('f4'); g[..., :3] *= (.82 + .28 * n1)[..., None]
        im = Image.fromarray(np.clip(g, 0, 255).astype('u1')); d = ImageDraw.Draw(im, 'RGBA')
        for _ in range(7):
            x = float(r.uniform(0, W)); y = float(r.uniform(0, 30)); ln = float(r.uniform(24, 90))
            d.line((x, y, x + float(r.uniform(-3, 3)), y + ln), fill=(20, 18, 15, int(r.uniform(50, 130))), width=int(r.uniform(2, 6)))
        # the cream riveted frame it lives in
        frame = Image.new('RGBA', (W, H), (0, 0, 0, 0)); f = ImageDraw.Draw(frame)
        f.rectangle((0, 0, W, H), outline=(196, 188, 168, 255), width=13)
        f.rectangle((13, 13, W - 14, H - 14), outline=(72, 68, 60, 255), width=3)
        f.rectangle((0, 0, W, 4), fill=(160, 152, 134, 255)); f.rectangle((0, H - 5, W, H), fill=(214, 206, 186, 255))
        for x in list(range(10, W, 24)):
            for y in (7, H - 7):
                f.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(150, 142, 126, 255), outline=(90, 85, 74, 255))
                f.ellipse((x - 1, y - 2, x + 1, y), fill=(228, 220, 200, 255))
        for y in range(16, H - 8, 22):
            for x in (7, W - 7): f.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(150, 142, 126, 255), outline=(90, 85, 74, 255))
        for _ in range(120):   # scuffs and rust on the paint
            x = float(r.uniform(0, W)); y = float(r.choice([r.uniform(0, 14), r.uniform(H - 14, H), r.uniform(0, H)])); s = float(r.uniform(1, 5))
            f.ellipse((x - s, y - s * .6, x + s, y + s * .6), fill=(96, 74, 54, int(r.uniform(40, 140))))
        im.paste(frame, (0, 0), frame)
        return im.convert('RGB')
    out = Image.new('RGB', (W, H * 4))
    for i in range(4): out.paste(scene(i, 90 + i * 17), (0, i * H))
    return {'flat_cut_art': out}

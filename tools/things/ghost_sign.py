# Where an old enamel sign used to be. The tile behind it stayed clean for forty years,
# so the station still says it, faintly, with a rusty hole at each screw.
FLOOR = False
def piece(i, j):
    def build(m):
        m.front(-.004, -.75, .75, 1.42, 2.02, 'decal_ghost_sign_tile', (i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))
        return []
    return build
PIECES = {f'ghost_sign_{c}': piece(i % 2, i // 2) for i, c in enumerate('ab')}

def paint():
    W, H = 256, 256
    def one(seed, words, w, h):
        r = np.random.default_rng(seed)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        x0, y0 = (W - w) / 2, (H - h) / 2
        # dirt that gathered round the plate, then the clean tile it protected
        halo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(halo)
        d.rectangle((x0 - 4, y0 - 4, x0 + w + 4, y0 + h + 4), outline=(92, 84, 70, 150), width=9)
        halo = halo.filter(ImageFilter.GaussianBlur(6)); img.paste(halo, (0, 0), halo)
        clean = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(clean)
        d.rectangle((x0, y0, x0 + w, y0 + h), fill=(238, 232, 216, 170))
        clean = clean.filter(ImageFilter.GaussianBlur(1.2)); img.paste(clean, (0, 0), clean)
        d = ImageDraw.Draw(img)
        d.rectangle((x0, y0, x0 + w, y0 + h), outline=(96, 87, 72, 190), width=3)
        # the letters, as nothing more than a difference in the dirt
        text = Image.new('RGBA', (W, H), (0, 0, 0, 0)); t = ImageDraw.Draw(text)
        t.text((W / 2, H / 2), words, font=font(h * .46), fill=(86, 78, 64, 185), anchor='mm')
        text = text.filter(ImageFilter.GaussianBlur(1.4)); img.paste(text, (0, 0), text)
        d = ImageDraw.Draw(img)
        for cx, cy in ((x0 + 10, y0 + 10), (x0 + w - 10, y0 + 10), (x0 + 10, y0 + h - 10),
                       (x0 + w - 10, y0 + h - 10), (W / 2, y0 + 10), (W / 2, y0 + h - 10)):
            d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=(70, 46, 30, 230))
            d.ellipse((cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4), fill=(26, 22, 19, 255))
            if r.random() < .7:      # a short rust weep out of the hole
                ln = float(r.uniform(10, 42))
                for k in range(int(ln)):
                    al = int(120 * (1 - k / ln))
                    d.line([(cx - 1.6, cy + k), (cx + 1.6, cy + k)], fill=(128, 76, 42, al), width=1)
        return np.asarray(img).astype('f4') / 255
    q = [one(11, '14 STREET', 218, 74), one(23, 'UNION SQ', 196, 68)]
    blank = np.zeros_like(q[0])
    return {'decal_ghost_sign_tile': np.vstack([np.hstack(q), np.hstack([blank, blank])])}

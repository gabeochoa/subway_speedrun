# Life-size mosaic people walking the long passage toward Port Authority.
# Our own commuters, in broken color with grout between the pieces, the way
# the real passage carries a crowd on its tile walls.
FLOOR = False
def _person(i):
    def build(m):
        m.front(-.018, -.52, .52, .04, 1.92, 'decal_ts_people', (i / 4, 0, (i + 1) / 4, 1))
        return []
    return build
PIECES = {f'ts_person_{c}': _person(i) for i, c in enumerate('abcd')}

def paint():
    W, H = 256, 512
    def figure(coat, pants, skin, hair, accent, pose, seed):
        r = np.random.default_rng(seed)
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im, 'RGBA')
        cx = 128; lean = pose * 10
        # legs first, mid-stride, then shoes
        hip = (cx + lean * .3, 278)
        knees = [(cx - 52 - pose * 8, 356), (cx + 38 + pose * 14, 342)]
        feet = [(cx - 82, 486), (cx + 74, 470 if pose > 0 else 488)]
        for k, f, tone in zip(knees, feet, (pants, tuple(int(c * .78) for c in pants))):
            d.line([hip, k, f], fill=(*tone, 255), width=30, joint='curve')
            d.ellipse((f[0] - 8, f[1] - 8, f[0] + 30, f[1] + 8), fill=(34, 30, 28, 255))
        # coat: shoulders, waist, a skirt of cloth swinging behind
        sh = (cx + lean, 112)
        d.polygon([(sh[0] - 48, 118), (sh[0] + 46, 112), (cx + 40, 238), (cx + 58 - pose * 18, 322),
                   (cx - 8, 306), (cx - 62 - pose * 10, 330), (cx - 42, 232)], fill=(*coat, 255))
        d.polygon([(sh[0] - 48, 118), (sh[0] + 4, 108), (cx + 2, 306), (cx - 62 - pose * 10, 330), (cx - 42, 232)],
                  fill=(*tuple(int(c * .72) for c in coat), 255))
        for k in range(7):   # folds
            x = cx - 42 + k * 14 + float(r.uniform(-4, 4))
            d.line([(x + lean * .6, 150), (x, 300)], fill=(0, 0, 0, 46), width=4)
        d.polygon([(sh[0] - 18, 110), (sh[0] + 20, 108), (sh[0] + 4, 168)], fill=(*accent, 255))   # scarf or shirt
        # arms swinging opposite ways, one carrying a bag
        for s, tone in ((-1, tuple(int(c * .7) for c in coat)), (1, coat)):
            shoulder = (sh[0] + s * 42, 124); elbow = (sh[0] + s * 66, 202 + s * pose * 12)
            hand = (sh[0] + s * (58 - pose * s * 26), 272 - s * pose * 20)
            d.line([shoulder, elbow, hand], fill=(*tone, 255), width=24, joint='curve')
            d.ellipse((hand[0] - 10, hand[1] - 8, hand[0] + 10, hand[1] + 12), fill=(*skin, 255))
            if s > 0:
                d.line([hand, (hand[0] + 6, hand[1] + 34)], fill=(40, 34, 30, 255), width=5)
                d.rounded_rectangle((hand[0] - 30, hand[1] + 32, hand[0] + 42, hand[1] + 104), 8, fill=(*accent, 255))
                d.rectangle((hand[0] - 30, hand[1] + 58, hand[0] + 42, hand[1] + 68), fill=(0, 0, 0, 70))
        # head in profile-ish three quarter, hair or a hat
        hx, hy = sh[0] + lean * .5, 72
        d.ellipse((hx - 26, hy - 38, hx + 26, hy + 38), fill=(*skin, 255))
        d.pieslice((hx - 30, hy - 46, hx + 30, hy + 22), 170, 390, fill=(*hair, 255))
        if seed % 2:
            d.ellipse((hx - 44, hy - 34, hx + 48, hy - 18), fill=(*hair, 255))
            d.rounded_rectangle((hx - 28, hy - 68, hx + 30, hy - 24), 8, fill=(*tuple(int(c * 1.15) for c in hair), 255))
        else:
            d.ellipse((hx - 34, hy - 20, hx - 8, hy + 62), fill=(*hair, 255))   # hair down the back
        d.ellipse((hx + 7, hy - 4, hx + 15, hy + 4), fill=(30, 24, 22, 255))
        d.arc((hx + 2, hy + 8, hx + 24, hy + 30), 20, 110, fill=(90, 52, 44, 220), width=3)
        # break it into mosaic: small pieces, each a little off, grout showing through
        a = np.asarray(im).astype('f4'); out = np.zeros_like(a); t = 6
        yy, xx = np.mgrid[0:H, 0:W]
        for y in range(0, H, t):
            for x in range(0, W, t):
                cell = a[y:y + t, x:x + t]
                if cell[..., 3].max() < 40: continue
                k = float(r.uniform(.55, .85)); tint = r.uniform(.92, 1.08, 3)
                got = cell.copy(); got[..., :3] = np.clip(got[..., :3] * k * tint, 0, 255)
                got[0, :, 3] *= .25; got[:, 0, 3] *= .25
                out[y:y + t, x:x + t] = got
        return Image.fromarray(np.clip(out, 0, 255).astype('u1'))
    people = [
        ((38, 92, 96), (42, 40, 52), (196, 150, 118), (36, 28, 24), (196, 120, 40), 1, 3),
        ((150, 48, 42), (30, 32, 44), (122, 82, 62), (20, 18, 18), (44, 70, 92), -1, 8),
        ((64, 70, 110), (70, 62, 54), (222, 182, 148), (92, 62, 38), (178, 160, 60), 1, 13),
        ((92, 110, 62), (38, 36, 38), (150, 104, 78), (24, 20, 18), (150, 52, 70), -1, 20),
    ]
    sheet = Image.new('RGBA', (W * 4, H), (0, 0, 0, 0))
    for i, p in enumerate(people): sheet.paste(figure(*p), (i * W, 0))
    return {'decal_ts_people': sheet}

# Bucket drums and a speaker in the plaza, with a hat out for tips.
def build(m):
    m.top(.010, -2.2, 2.2, -1.6, 1.6, 'decal_performer_shade', (0, 0, 1, 1))
    for x, d, h, c in ((-.65, 0, .42, 0), (0, -.18, .48, 1), (.65, 0, .42, 2), (-.35, .48, .36, 3), (.38, .48, .38, 0)):
        tube(m, (x, d, 0), 'h', .20, h, 'flat_buckets', 18, rr=(c / 4, 0, c / 4 + .25, 1), r2=.24)
        disc(m, (x, d, h + .005), .235, 'flat_buckets', (.8, .8, 1, 1), 18)
        tube(m, (x, d, h - .04), 'h', .245, .035, 'dark', 18)
    for s in (-1, 1): rod(m, (s * .12, .82, .72), (s * .34, .18, .55), .013, 'flat_drumsticks', 7)
    # speaker on a crate, amp, cables, tip hat and a handwritten sign
    m.box(1.15, 1.85, .35, .95, 0, .42, 'flat_performer_crates', scale=.5)
    m.box(1.20, 1.82, .38, .92, .42, 1.22, 'flat_speaker_box', faces={'d-': (0, 0, .6, 1), 'x+': (.6, 0, 1, 1), 'x-': (.6, 0, 1, 1), 'h+': (.6, 0, 1, .4)})
    m.box(-1.75, -1.15, .45, .90, 0, .55, 'flat_speaker_box', faces={'d-': (0, 0, .6, 1), 'h+': (.6, 0, 1, .4)})
    pts = [(1.2, .5, .03), (.7, .9, .03), (.0, 1.05, .03), (-.7, .8, .03), (-1.15, .65, .03)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .018, 'prop_rubber', 6)
    tube(m, (0, -1.05, 0), 'h', .30, .05, 'dark', 20); tube(m, (0, -1.05, .05), 'h', .18, .13, 'dark', 18)
    disc(m, (0, -1.05, .185), .16, 'flat_tip_money', (0, 0, 1, 1), 18)
    slab(m, (-.55, -1.35, .02), (1.1, 0, 0), (0, .22, .62), (0, 0, .025), 'flat_performer_sign', (0, 0, 1, 1))
    tube(m, (-1.55, -.55, 0), 'h', .16, .44, 'flat_buckets', 16, rr=(.25, 0, .5, 1), r2=.19)   # the seat bucket

def paint():
    pic = Image.new('RGB', (512, 256), (230, 230, 228)); d = ImageDraw.Draw(pic)
    for i, c in enumerate([(240, 240, 238), (30, 80, 170), (220, 120, 30), (40, 40, 46)]):
        x = i * 128; d.rectangle((x, 0, x + 128, 256), fill=c)
        d.rectangle((x + 18, 70, x + 110, 150), fill=(245, 245, 242)); d.text((x + 34, 92), 'PAINT', font=font(28), fill=(40, 40, 46))
        for k in range(30):
            px, py = x + (k * 37) % 120, (k * 53) % 240; d.ellipse((px, py, px + 7, py + 12), fill=(120, 120, 124))
    s = Image.new('RGB', (512, 256), (22, 22, 26)); e = ImageDraw.Draw(s)
    e.ellipse((46, 30, 252, 226), fill=(42, 42, 48)); e.ellipse((86, 70, 212, 186), fill=(18, 18, 22)); e.ellipse((126, 106, 172, 150), fill=(60, 60, 68))
    for i in range(12): e.line((46, 30 + i * 17, 252, 30 + i * 17), fill=(30, 30, 36), width=3)
    sign = Image.new('RGB', (512, 256), (226, 214, 190)); f = ImageDraw.Draw(sign)
    f.text((66, 44), 'BUCKET', font=font(78), fill=(34, 34, 42)); f.text((84, 134), 'DRUMS', font=font(78), fill=(190, 40, 50))
    money = Image.new('RGB', (128, 128), (50, 70, 54)); g = ImageDraw.Draw(money)
    for i in range(16): g.rectangle(((i * 29) % 90, (i * 41) % 100, (i * 29) % 90 + 38, (i * 41) % 100 + 16), fill=(140, 170, 140))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .48
    return {'flat_buckets': pic, 'flat_speaker_box': s, 'flat_performer_sign': sign, 'flat_tip_money': money,
            'flat_performer_crates': np.ones((128, 128, 3), 'f4') * np.array((.18, .28, .42)), 'flat_drumsticks': np.ones((128, 128, 3), 'f4') * np.array((.78, .64, .44)), 'decal_performer_shade': sh}

def hear():
    n = 48000 * 8; out = np.zeros(n); beat = 112 / 60; r = np.random.default_rng(4)
    def hit(at, f, loud, long=.22):
        k = int(at * 48000); m = int(long * 48000); tt = np.arange(m) / 48000
        v = (np.sin(2 * np.pi * f * tt) + .6 * np.sin(2 * np.pi * f * 1.48 * tt) + .3 * np.sin(2 * np.pi * f * 2.2 * tt)) * np.exp(-tt * 22)
        v += r.normal(0, 1, m) * np.exp(-tt * 180) * .8
        out[k:k + m] += (v * loud)[:max(0, n - k)]
        j = k + 7000; out[j:j + m] += (v * loud * .28)[:max(0, n - j)]
    for bar in range(4):
        t0 = bar * 4 / beat
        for i in range(16):
            at = t0 + i / beat / 4
            if i % 4 == 0: hit(at, 92, .9, .3)
            if i in (4, 12): hit(at, 190, .8)
            if i % 2 == 0: hit(at, 320 + (i % 3) * 70, .38)
            if i in (7, 11, 14, 15): hit(at, 250 + i * 12, .55)
    return {'plaza_drums.ogg': out / np.abs(out).max() * .86}

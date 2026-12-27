# A corner newsstand, papers and magazines and gum, lit from inside.
def build(m):
    m.top(.010, -2.2, 2.2, -1.3, 1.3, 'decal_corner_shade', (0, 0, 1, 1))
    m.box(-1.7, 1.7, -.15, 1.0, 0, 2.55, 'flat_newsstand', faces={'x+': (.7, 0, 1, 1), 'x-': (.7, 0, 1, 1), 'd+': (.7, 0, 1, 1), 'h+': (.7, .85, 1, 1)})
    m.front(-.17, -1.62, 1.62, .95, 2.42, 'glow_newsstand', (0, 0, 1, .78), -1)
    m.box(-1.7, 1.7, -.42, -.12, 0, .95, 'flat_newsstand', faces={'d-': (0, .55, .7, 1), 'h+': (0, .5, .3, .6)})
    # stacks of papers on the counter, tied bundles on the ground
    for i in range(8):
        x = -1.42 + i * .40
        m.box(x - .17, x + .17, -.40, -.16, .95, 1.02 + (i % 3) * .035, 'flat_newspapers', faces={'h+': (i % 4 / 4, 0, i % 4 / 4 + .25, 1), 'd-': (0, .92, .25, 1)})
    for x, d in ((-2.0, -.6), (-1.55, -.75), (1.95, -.55)):
        m.box(x - .28, x + .28, d - .20, d + .20, 0, .34, 'flat_newspapers', faces={'h+': (0, 0, .25, 1), 'd-': (0, .9, .25, 1), 'x+': (0, .9, .25, 1)})
        m.box(x - .29, x + .29, d - .02, d + .02, 0, .355, 'dark', scale=.2)
    # the awning that rolls up, and the sign
    slab(m, (-1.85, -1.05, 2.28), (3.7, 0, 0), (0, .98, .42), (0, 0, .03), 'soft_news_awning', (0, 0, 1, 1))
    tube(m, (-1.85, -1.05, 2.24), 'x', .055, 3.7, 'soft_news_awning', 12)
    m.box(-1.75, 1.75, -.22, -.05, 2.55, 3.0, 'glow_newsstand', faces={'d-': (0, .78, 1, 1), 'h+': (0, .95, .3, 1)})
    for s in (-1, 1):
        tube(m, (s * 1.78, -1.0, 0), 'h', .025, 2.28, 'dark', 9)
        # postcard spinners at both ends
        tube(m, (s * 2.05, -.95, 0), 'h', .20, .05, 'dark', 14); tube(m, (s * 2.05, -.95, .05), 'h', .022, 1.75, 'steel', 9)
        for j in range(4):
            for k in range(6):
                a = k * math.pi / 3 + j * .3
                cx, cd = s * 2.05 + math.cos(a) * .26, -.95 + math.sin(a) * .26
                slab(m, (cx - math.sin(a) * .11, cd + math.cos(a) * .11, .45 + j * .36), (math.sin(a) * .22, -math.cos(a) * .22, 0), (0, 0, .30), (math.cos(a) * .015, math.sin(a) * .015, 0), 'flat_corner_cards', ((j + k) % 4 / 4, 0, (j + k) % 4 / 4 + .25, 1))

def paint():
    rng = np.random.default_rng(5)
    a = np.ones((256, 512, 3), 'f4') * np.array((.16, .28, .26)); a *= (.78 + .36 * noise(256, 512, [(44, 1), (9, .5)], 3))[..., None]
    g = Image.new('RGB', (1024, 512), (238, 216, 178)); d = ImageDraw.Draw(g)
    for row in range(3):
        y = 24 + row * 122
        for i in range(14):
            x = 22 + i * 72; c = [(210, 60, 70), (50, 110, 190), (250, 190, 60), (40, 170, 140), (150, 70, 180)][(i + row * 2) % 5]
            d.rectangle((x, y, x + 62, y + 108), fill=c)
            d.text((x + 7, y + 8), ['CITY', 'STAGE', 'WEEK', 'NIGHT', 'SPORT'][(i + row) % 5], font=font(22), fill=(255, 252, 246))
            d.ellipse((x + 14, y + 40, x + 50, y + 82), fill=(238, 206, 182))
        d.rectangle((0, y + 108, 1024, y + 116), fill=(90, 78, 66))
    d.rectangle((0, 400, 1024, 512), fill=(18, 52, 48)); d.text((300, 424), 'NEWSSTAND', font=font(66), fill=(255, 244, 210))
    p = Image.new('RGB', (512, 256), (242, 240, 234)); e = ImageDraw.Draw(p)
    for i, t in enumerate(['THE DAILY', 'CITY PAPER', 'MORNING', 'THE POSTER']):
        x = i * 128; e.text((x + 8, 10), t, font=font(24), fill=(20, 20, 26))
        e.rectangle((x + 10, 48, x + 118, 130), fill=(90, 110, 140)); e.ellipse((x + 76, 58, x + 108, 90), fill=(250, 230, 180))
        for k in range(14): e.line((x + 10, 144 + k * 7, x + 118 - (k % 3) * 18, 144 + k * 7), fill=(120, 120, 126), width=3)
    c = Image.new('RGB', (512, 256), (240, 240, 240)); f = ImageDraw.Draw(c)
    for i, t in enumerate(['NEW YORK', 'THE BALL', '42 ST', 'SUBWAY']):
        x = i * 128; f.rectangle((x, 0, x + 128, 256), fill=[(40, 70, 150), (150, 40, 110), (220, 120, 40), (30, 130, 120)][i])
        for k in range(10): f.rectangle((x + 6 + k * 12, 200 - (k * 41) % 130, x + 16 + k * 12, 210), fill=(24, 30, 54))
        f.text((x + 10, 214), t, font=font(26), fill=(255, 250, 240))
    aw = np.zeros((256, 256, 3), 'f4')
    for i in range(10): aw[:, i * 25:(i + 1) * 25] = (.08, .38, .32) if i % 2 == 0 else (.92, .90, .84)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_newsstand': a, 'glow_newsstand': g, 'flat_newspapers': p, 'flat_corner_cards': c, 'soft_news_awning': aw, 'decal_corner_shade': sh}

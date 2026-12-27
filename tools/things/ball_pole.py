# The tower and the ball, lit and waiting. The numbers under it change with nothing but time.
def _tower(m, year):
    F = 'flat_ball_tower'; G = 'glow_ball_tower'
    m.box(-2.6, 2.6, -.6, 1.2, 0, 10.2, F, faces={'d-': (0, 0, .66, 1), 'x+': (.66, 0, 1, 1), 'x-': (.66, 0, 1, 1), 'h+': (.66, .9, 1, 1)})
    # screens up the tower, then the year in big lamps
    for i, (lo, hi) in enumerate(((1.0, 3.4), (3.6, 5.8), (6.0, 7.8))):
        m.box(-2.35, 2.35, -.78, -.58, lo, hi, G, faces={'d-': (i * .25, .42, i * .25 + .25, 1), 'x+': (0, .95, .08, 1), 'x-': (0, .95, .08, 1)})
    m.box(-2.45, 2.45, -.82, -.58, 8.05, 9.65, G, faces={'d-': (year * .5, 0, year * .5 + .5, .42), 'x+': (0, .95, .08, 1), 'x-': (0, .95, .08, 1)})
    m.box(-2.8, 2.8, -.8, 1.4, 10.2, 10.55, F, faces={'h+': (.66, .9, 1, 1), 'd-': (.66, 0, 1, .2)})
    # the flagpole and its bracing
    tube(m, (0, .3, 10.5), 'h', .09, 5.2, 'steel', 14)
    for s in (-1, 1):
        rod(m, (s * 2.4, .3, 10.55), (0, .3, 13.0), .035, 'dark', 8)
        rod(m, (0, .3 + s * 1.0, 10.55), (0, .3, 12.6), .030, 'dark', 8)
    for i in range(10): tube(m, (0, .3, 10.9 + i * .5), 'h', .13, .05, 'dark', 12)
    # the ball itself, faceted and full of color
    ball(m, (0, .3, 14.9), (1.45, 1.45, 1.45), 'glow_ball_itself', (0, 0, 1, 1), 28, 20)
    return []
def build(m): return _tower(m, 0)
FLOOR = False

def paint():
    rng = np.random.default_rng(12)
    a = np.ones((512, 1024, 3), 'f4') * np.array((.34, .32, .34)); a *= (.76 + .40 * noise(512, 1024, [(46, 1), (9, .6)], 3))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for r in range(14):
        for c in range(9):
            x, y = 30 + c * 72, 20 + r * 36
            d.rectangle((x, y, x + 44, y + 24), fill=(252, 222, 160) if (r * 7 + c * 3) % 5 == 0 else (38, 46, 66))
    g = Image.new('RGB', (1024, 512), (12, 12, 22)); e = ImageDraw.Draw(g)
    for i, t in enumerate(['2050', '2051']):
        e.rectangle((i * 512, 0, i * 512 + 512, 215), fill=(10, 12, 24))
        e.text((i * 512 + 62, 34), t, font=font(168), fill=(255, 232, 190))
        for k in range(600):
            x, y = i * 512 + rng.random() * 512, rng.random() * 215; e.ellipse((x, y, x + 4, y + 4), fill=(60, 70, 110))
    for i, (c, t) in enumerate([((200, 26, 60), 'NEW'), ((20, 80, 200), 'YEAR'), ((20, 170, 150), 'EVE'), ((140, 40, 190), 'LIVE')]):
        x = i * 256; e.rectangle((x, 215, x + 256, 512), fill=c)
        for k in range(30):
            px, py = x + rng.random() * 250, 230 + rng.random() * 270
            for q in range(9): e.line((px, py, px + 28 * np.cos(q * .7 + k), py + 28 * np.sin(q * .7 + k)), fill=(255, 238, 180), width=3)
        e.text((x + 30, 310), t, font=font(76), fill=(255, 252, 244))
    b = np.zeros((256, 512, 3), 'f4')
    cols = [(.95, .25, .55), (.25, .70, 1), (.35, .95, .60), (1, .82, .30), (.70, .40, 1), (.95, .95, .95)]
    for r in range(16):
        for c in range(32): b[r * 16:(r + 1) * 16, c * 16:(c + 1) * 16] = cols[(r * 7 + c * 3 + (r // 3)) % 6]
    b *= (.65 + .55 * noise(256, 512, [(14, 1), (6, .6)], 5))[..., None]
    return {'flat_ball_tower': pic, 'glow_ball_tower': g, 'glow_ball_itself': b}

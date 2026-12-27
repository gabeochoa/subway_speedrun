# The news ticker round a corner, letters made of dots. Each piece is the same band a little further along.
def _band(k):
    def f(m):
        u = k / 12
        # the glowing screen it hangs on, then one band folded round the corner: the words carry
        # straight on, because the second leg starts where the first leg's letters end
        m.box(-8.6, 8.6, .05, .55, 4.6, 12.6, 'dark', scale=1.0)
        m.front(.0, -8.4, 8.4, 4.9, 12.3, 'glow_ticker_screen', (0, 0, 1, 1), -1)
        m.box(8.05, 8.60, -6.2, .55, 4.6, 12.6, 'dark', scale=1.0)
        m.poly([(8.0, 0, 4.9), (8.0, -6.0, 4.9), (8.0, -6.0, 12.3), (8.0, 0, 12.3)], 'glow_ticker_screen', [(0, 1), (.45, 1), (.45, 0), (0, 0)])
        m.box(-8.2, 8.2, -.18, .05, 6.35, 7.35, 'dark', scale=1.0)
        m.front(-.20, -8.0, 8.0, 6.45, 7.25, 'glow_ticker_news', (u, 0, u + .58, 1), -1)
        m.box(7.85, 8.08, -6.2, -.05, 6.35, 7.35, 'dark', scale=1.0)
        m.poly([(7.82, -.10, 6.45), (7.82, -6.0, 6.45), (7.82, -6.0, 7.25), (7.82, -.10, 7.25)], 'glow_ticker_news',
               [(u + .58, 1), (u + .79, 1), (u + .79, 0), (u + .58, 0)])
        return []
    return f
def build(m): return _band(0)(m)
PIECES = {'ticker_%d' % k: _band(k) for k in range(1, 12)}
FLOOR = False

def paint():
    words = '  SNOW TONIGHT, TRAINS RUNNING  +++  SHUTTLE EVERY FOUR MINUTES  +++  CROWD EXPECTED FOR THE BALL  +++  LOCAL TEAM WINS IN OVERTIME  +++  '
    small = Image.new('RGB', (2048, 64), (8, 8, 14)); d = ImageDraw.Draw(small)
    d.text((0, 6), words, font=font(52), fill=(255, 196, 60))
    a = np.asarray(small)
    pic = Image.new('RGB', (1024, 128), (8, 8, 14)); e = ImageDraw.Draw(pic)
    # dots, because the real one is dots: sample the letters and light a lamp wherever they are
    for j in range(28):
        for i in range(341):
            if a[min(63, j * 2 + 4), min(2047, i * 6 + 2)].max() > 70:
                e.ellipse((i * 3, 8 + j * 4, i * 3 + 3.4, 11 + j * 4), fill=(255, 206, 80))
    scr = Image.new('RGB', (1024, 512), (18, 34, 96)); f = ImageDraw.Draw(scr)
    for y in range(512): f.line((0, y, 1024, y), fill=(int(16 + y * .16), int(40 + y * .28), int(130 + y * .18)))
    for i in range(46):
        bx = i * 23; bh = 90 + (i * 67) % 240; f.rectangle((bx, 512 - bh, bx + 19, 512), fill=(14, 22, 58))
        for k in range(28): f.rectangle((bx + 3 + (k % 3) * 6, 512 - bh + 8 + (k // 3) * 24, bx + 7 + (k % 3) * 6, 512 - bh + 16 + (k // 3) * 24), fill=(255, 220, 150))
    f.ellipse((760, 40, 910, 170), fill=(248, 244, 224))
    f.text((46, 46), 'THE CITY', font=font(104), fill=(240, 250, 255))
    f.text((50, 172), 'TONIGHT', font=font(72), fill=(255, 206, 80))
    a = np.asarray(scr).astype('f4'); a[::3] *= .82; a[:, ::3] *= .9
    return {'glow_ticker_news': pic, 'glow_ticker_screen': Image.fromarray(np.clip(a, 0, 255).astype('u1'))}

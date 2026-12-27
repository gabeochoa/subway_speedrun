# Pedestrian signals at the crosswalks. The housing is one piece; what it says is a piece of its own, so the game can change its mind.
def build(m):
    tube(m, (0, 0, 0), 'h', .055, 3.15, 'grass', 12); tube(m, (0, 0, 0), 'h', .17, .14, 'iron', 14, r2=.09)
    m.box(-.22, .22, -.10, .10, 2.45, 3.05, 'dark', scale=.3)
    m.box(-.24, .24, -.12, .12, 3.05, 3.10, 'dark', scale=.3)
    for s in (-1, 1):   # visors, both ways
        slab(m, (-.20, s * .10, 3.02), (.40, 0, 0), (0, s * .16, -.05), (0, 0, .018), 'dark', (0, 0, 1, 1))
    m.box(-.09, .09, -.06, .06, 1.02, 1.30, 'flat_signal_button', faces={'d-': (0, 0, .5, 1), 'd+': (.5, 0, 1, 1), 'x+': (0, .8, .2, 1), 'x-': (0, .8, .2, 1)})
    tube(m, (0, -.07, 1.16), 'd', .035, -.025, 'steel', 12)

def _face(i):
    def f(m):
        for s in (-1, 1): m.front(s * .105, -.19, .19, 2.50, 3.00, 'glow_walk_signal', (i / 16, 0, (i + 1) / 16, 1), s)
        return []
    return f
PIECES = {'signal_walk': _face(0), 'signal_hand': _face(1), **{'signal_count_%d' % n: _face(1 + n) for n in range(1, 13)}}
FLOOR = False

def paint():
    pic = Image.new('RGB', (1024, 128), (12, 12, 14)); d = ImageDraw.Draw(pic)
    def dots(x, draw):
        # everything is made of dots, because it is
        small = Image.new('RGB', (32, 64), (12, 12, 14)); draw(ImageDraw.Draw(small))
        a = np.asarray(small)
        for j in range(64):
            for i in range(32):
                if a[j, i].max() > 60: d.ellipse((x + i * 2, j * 2, x + i * 2 + 2.4, j * 2 + 2.4), fill=tuple(a[j, i]))
    def walker(e, c=(235, 240, 245)):
        e.ellipse((13, 3, 20, 10), fill=c); e.line((16, 10, 15, 30), fill=c, width=5)
        e.line((15, 30, 7, 46), fill=c, width=5); e.line((7, 46, 8, 60), fill=c, width=4)
        e.line((15, 30, 24, 42), fill=c, width=5); e.line((24, 42, 27, 58), fill=c, width=4)
        e.line((16, 14, 6, 28), fill=c, width=4); e.line((16, 14, 26, 24), fill=c, width=4)
    def hand(e, c=(245, 110, 30)):
        e.rectangle((9, 26, 24, 52), fill=c)
        for i, h in enumerate((10, 5, 7, 13)): e.rectangle((9 + i * 4, h, 12 + i * 4, 30), fill=c)
        e.polygon([(9, 34), (2, 26), (5, 20), (10, 26)], fill=c)
    dots(0, lambda e: walker(e)); dots(64, lambda e: hand(e))
    for n in range(1, 13):
        def both(e, n=n):
            # the hand on the left half, the count on the right, the way the real ones split it
            small = Image.new('RGB', (32, 64), (12, 12, 14)); hand(ImageDraw.Draw(small)); e._image.paste(small.resize((16, 64)), (0, 0)) if hasattr(e, '_image') else None
            e.text((17, 14), str(n), font=font(30 if n < 10 else 24), fill=(245, 110, 30))
        dots(64 + n * 64, both)
    b = Image.new('RGB', (256, 256), (30, 32, 34)); e = ImageDraw.Draw(b)
    for x in (0, 128):
        e.rectangle((x + 14, 14, x + 114, 120), fill=(240, 240, 238)); e.text((x + 28, 28), 'PUSH', font=font(32), fill=(30, 32, 36)); e.text((x + 24, 68), 'BUTTON', font=font(24), fill=(30, 32, 36))
        e.polygon([(x + 54, 140), (x + 74, 140), (x + 64, 176)], fill=(240, 240, 238))
    return {'glow_walk_signal': pic, 'flat_signal_button': b}

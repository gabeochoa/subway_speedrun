# The chess tables in the park: concrete, a board set into the top, stools, and one game left where it stopped.
def _table(m, x, d, game, seed):
    m.box(x - .30, x + .30, d - .30, d + .30, 0, .66, 'flat_chess_concrete', faces={'d-': (0, .5, 1, 1), 'd+': (0, .5, 1, 1), 'x+': (0, .5, 1, 1), 'x-': (0, .5, 1, 1), 'h+': (0, .5, .2, .7)})
    m.box(x - .48, x + .48, d - .48, d + .48, .66, .74, 'flat_chess_concrete', faces={'h+': (0, 0, .5, .5), 'd-': (0, .5, 1, .62), 'd+': (0, .5, 1, .62), 'x+': (0, .5, 1, .62), 'x-': (0, .5, 1, .62)})
    for s in (-1, 1):
        tube(m, (x, d + s * .82, 0), 'h', .17, .42, 'flat_chess_concrete', 14, rr=(.5, .5, 1, 1))
        tube(m, (x, d + s * .82, .42), 'h', .21, .06, 'flat_chess_concrete', 14, rr=(.5, .5, 1, 1))
    if not game: return
    rng = np.random.default_rng(seed)
    squares = [(i, j) for i in range(8) for j in range(8)]; rng.shuffle(squares)
    for k, (i, j) in enumerate(sorted(squares[:19], key=lambda q: q[1])):
        px = x - .35 + (i + .5) * .0875; pd = d - .35 + (j + .5) * .0875
        tall = .055 + (k % 5) * .011; mat = 'cream' if j < 4 else 'dark'
        tube(m, (px, pd, .74), 'h', .026, .012, mat, 10); tube(m, (px, pd, .75), 'h', .014, tall, mat, 10, r2=.019)
        ball(m, (px, pd, .76 + tall), (.018, .018, .018), mat, (0, 0, 1, 1), 8, 6)
    # the clock, and a coffee going cold
    m.box(x + .36, x + .56, d - .10, d - .03, .74, .86, 'flat_chess_concrete', faces={'d-': (.5, 0, 1, .25), 'h+': (.5, .25, .7, .35), 'x+': (.5, .25, .7, .35), 'x-': (.5, .25, .7, .35), 'd+': (.5, 0, 1, .25)})
    for s in (-1, 1): tube(m, (x + .46 + s * .05, d - .065, .86), 'h', .012, .025, 'steel', 6)
    tube(m, (x - .42, d + .38, .74), 'h', .032, .11, 'cream', 12, r2=.040); tube(m, (x - .42, d + .38, .85), 'h', .042, .015, 'cream', 12)

def build(m):
    m.top(.010, -2.2, 2.2, -1.3, 1.3, 'decal_chess_shade', (0, 0, 1, 1))
    _table(m, -1.45, 0, True, 4); _table(m, 0, .25, False, 8); _table(m, 1.45, 0, True, 15)
    m.box(.62, 1.02, -.95, -.70, 0, .28, 'navy', scale=.3)   # a bag left under a table
    rod(m, (.70, -.82, .28), (.82, -.82, .42), .012, 'dark', 6); rod(m, (.82, -.82, .42), (.95, -.82, .28), .012, 'dark', 6)

def paint():
    a = np.ones((512, 512, 3), 'f4') * np.array((.58, .58, .56))
    a *= (.76 + .38 * noise(512, 512, [(44, 1), (9, .6), (3, .4)], 6))[..., None]
    a[430:] *= np.linspace(1, .62, 82)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic); rng = np.random.default_rng(5)
    # the board, top left: stone squares worn where hands go
    d.rectangle((0, 0, 256, 256), fill=(150, 148, 142))
    for i in range(8):
        for j in range(8):
            x, y = 18 + i * 27.5, 18 + j * 27.5
            d.rectangle((x, y, x + 27.5, y + 27.5), fill=(228, 224, 212) if (i + j) % 2 else (52, 56, 58))
    d.rectangle((14, 14, 242, 242), outline=(90, 88, 84), width=5)
    for i in range(260):
        x, y = rng.random() * 256, rng.random() * 256; d.ellipse((x, y, x + 5, y + 3), fill=(120, 116, 108))
    # the clock, top right
    d.rectangle((256, 0, 512, 128), fill=(46, 42, 40))
    for cx in (330, 440):
        d.ellipse((cx - 52, 12, cx + 52, 116), fill=(240, 238, 230))
        for k in range(12):
            a2 = k * 3.14159 / 6; d.line((cx + 40 * np.sin(a2), 64 - 40 * np.cos(a2), cx + 48 * np.sin(a2), 64 - 48 * np.cos(a2)), fill=(30, 30, 32), width=3)
        d.line((cx, 64, cx + 30, 40), fill=(20, 20, 22), width=5); d.line((cx, 64, cx - 8, 26), fill=(20, 20, 22), width=4)
        d.polygon([(cx + 30, 18), (cx + 48, 26), (cx + 32, 38)], fill=(200, 50, 40))
    for i in range(40):   # gum and stains on the concrete
        x, y = rng.random() * 512, 270 + rng.random() * 230; d.ellipse((x, y, x + 14, y + 7), fill=(96, 94, 90))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_chess_concrete': pic, 'decal_chess_shade': sh}

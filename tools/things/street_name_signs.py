# Green street name blades on the corner poles, the right two at every corner. Each corner is a piece of its own.
CORNERS = {
    'signs_14_bway': ('E 14 St', 'Broadway'),
    'signs_14_4av': ('E 14 St', '4 Av'),
    'signs_14_irving': ('E 14 St', 'Irving Pl'),
    'signs_15_west': ('E 15 St', 'Union Sq West'),
    'signs_15_east': ('E 15 St', 'Union Sq East'),
    'signs_16_west': ('E 16 St', 'Union Sq West'),
    'signs_15_irving': ('E 15 St', 'Irving Pl'),
}

def _pole(m, name):
    i = list(CORNERS).index(name); v = i / 8; w = 1 / 8
    tube(m, (0, 0, 0), 'h', .055, 3.6, 'grass', 12); tube(m, (0, 0, 0), 'h', .16, .14, 'iron', 14, r2=.09)
    tube(m, (0, 0, 3.58), 'h', .07, .05, 'grass', 10)
    # one blade along x at the top, the other across it just below, each readable from both sides
    m.box(-.06, 1.28, -.016, .016, 3.18, 3.48, 'flat_street_blades', faces={'d-': (0, v, .5, v + w / 2), 'd+': (0, v, .5, v + w / 2), 'h+': (0, v, .1, v + .02), 'x+': (0, v, .05, v + w / 2)})
    m.box(-.016, .016, -.06, 1.28, 2.84, 3.14, 'flat_street_blades', faces={'x+': (.5, v, 1, v + w / 2), 'x-': (.5, v, 1, v + w / 2), 'h+': (.5, v, .6, v + .02)})
    for h in (3.0, 3.33): tube(m, (0, 0, h - .04), 'h', .075, .08, 'grass', 10)

def build(m): _pole(m, 'signs_14_bway')
PIECES = {n: (lambda n: lambda m: _pole(m, n))(n) for n in CORNERS if n != 'signs_14_bway'}

def paint():
    H = 1024
    pic = Image.new('RGB', (1024, H), (10, 74, 52)); d = ImageDraw.Draw(pic)
    for i, (a, b) in enumerate(CORNERS.values()):
        for k, t in enumerate((a, b)):
            x, y = k * 512, i * 128
            d.rectangle((x + 4, y + 4, x + 508, y + 60), outline=(240, 242, 238), width=5)
            size = 46
            while d.textlength(t, font=font(size)) > 460: size -= 3
            d.text((x + 26, y + 8), t, font=font(size), fill=(245, 247, 244))
            d.rectangle((x, y + 64, x + 512, y + 128), fill=(8, 60, 43))
    a = np.asarray(pic).astype('f4') / 255
    a *= (.82 + .26 * noise(H, 1024, [(60, 1), (9, .5)], 4))[..., None]
    return {'flat_street_blades': np.clip(a, 0, 1)}

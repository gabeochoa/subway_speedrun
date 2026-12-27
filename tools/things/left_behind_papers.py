# Papers people left on the seats: a tabloid folded in half, a broadsheet, and a magazine.
def sheet(m, wide, long, mat, uv, curl=.018, thick=.006):
    n, k = 7, 5
    def at(i, j, up=0):
        u, v = i / n, j / k
        h = curl * ((u - .5) * 2) ** 4 + curl * .7 * ((v - .5) * 2) ** 4 + .004 * abs(u - .5)
        return ((u - .5) * wide, (v - .5) * long, h + up)
    for j in range(k):
        for i in range(n):
            q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)]
            a = (uv[0] + (uv[2] - uv[0]) * i / n, uv[1] + (uv[3] - uv[1]) * j / k)
            b = (uv[0] + (uv[2] - uv[0]) * (i + 1) / n, uv[1] + (uv[3] - uv[1]) * (j + 1) / k)
            m.poly(q, mat, [(a[0], b[1]), (b[0], b[1]), (b[0], a[1]), (a[0], a[1])])
            m.poly([at(i, j, -thick), at(i, j + 1, -thick), at(i + 1, j + 1, -thick), at(i + 1, j, -thick)], 'soft_left_behind_papers_edge', [(0, 1), (1, 1), (1, 0), (0, 0)])
def tabloid(m): sheet(m, .30, .38, 'soft_left_behind_papers', (0, 0, .5, .5))
def broadsheet(m): sheet(m, .20, .44, 'soft_left_behind_papers', (.5, 0, 1, .5), .012, .009)
def magazine(m): sheet(m, .22, .29, 'soft_left_behind_papers', (0, .5, .5, 1), .008, .010)
PIECES = {'left_behind_papers_tabloid': tabloid, 'left_behind_papers_broad': broadsheet, 'left_behind_papers_mag': magazine}
def paint():
    im = Image.new('RGB', (1024, 1024), (236, 234, 228)); d = ImageDraw.Draw(im)
    serif = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', int(s))
    serif_r = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', int(s))
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    def columns(x, y, w, n, rows, gap=14):
        for c in range(n):
            cx = x + c * (w / n + gap)
            for i in range(rows): d.line((cx, y + i * 9, cx + w / n - (i * 37 % 23), y + i * 9), fill=(150, 150, 146), width=3)
    # tabloid, folded so the front page shows
    d.rectangle((0, 0, 512, 74), fill=(178, 30, 34)); d.text((256, 38), 'THE MORNING LEDGER', font=cond(48), fill='white', anchor='mm')
    d.text((28, 92), 'COLD SNAP', font=cond(92), fill=(24, 24, 28)); d.text((28, 178), 'HOLDS ON', font=cond(92), fill=(24, 24, 28))
    d.rectangle((28, 286, 310, 430), fill=(92, 116, 140))
    for i in range(14): x = 36 + i * 20; h = 50 + (i * 43) % 80; d.rectangle((x, 430 - h, x + 15, 430), fill=(52, 66, 84))
    d.text((330, 292), 'Trains run\non time,\nmostly', font=font(28), fill=(40, 40, 46), spacing=5); columns(330, 392, 130, 1, 8)
    d.text((28, 448), 'Weather, page 3    Sports, page 28', font=font(18), fill=(120, 118, 112))
    # broadsheet
    d.text((768, 42), 'The Union Square Times', font=serif(34), fill=(30, 30, 34), anchor='mm'); d.line((544, 78, 992, 78), fill=(30, 30, 34), width=4); d.line((544, 86, 992, 86), fill=(30, 30, 34), width=1)
    d.text((544, 104), 'City Restores', font=serif(48), fill=(30, 30, 34)); d.text((544, 156), 'the Old Stations', font=serif(48), fill=(30, 30, 34))
    d.text((544, 222), 'Tile by tile, the work goes on\nbelow the avenue', font=serif_r(22), fill=(96, 96, 100), spacing=5)
    d.rectangle((544, 286, 790, 410), fill=(196, 188, 168))
    for i in range(8): d.rectangle((556 + i * 29, 300, 578 + i * 29, 396), outline=(150, 140, 120), width=3)
    columns(816, 292, 150, 1, 16); columns(544, 432, 400, 3, 7)
    # magazine
    d.rectangle((0, 512, 512, 1024), fill=(28, 58, 74))
    d.ellipse((90, 610, 430, 900), fill=(232, 178, 92)); d.polygon([(0, 880), (150, 700), (260, 880)], fill=(38, 76, 80)); d.polygon([(180, 880), (340, 660), (512, 880)], fill=(24, 52, 62))
    d.text((30, 540), 'THE CITY', font=cond(84), fill=(248, 240, 220)); d.text((32, 900), 'Walking the whole', font=serif(34), fill='white'); d.text((32, 942), 'subway, one stop at a time', font=serif_r(24), fill=(210, 224, 228))
    a = np.asarray(im).astype('f4') / 255; a = a ** 1.12 * .80 * (.92 + .08 * noise(1024, 1024, [(160, 1), (12, .5)], 8))[..., None]
    return {'soft_left_behind_papers': a, 'soft_left_behind_papers_edge': np.full((128, 128, 3), .72, 'f4')}

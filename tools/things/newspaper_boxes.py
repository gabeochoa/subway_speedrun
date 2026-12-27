# Three newspaper boxes chained together, one of them on its side and empty since nobody knows when.
def _box(m, x, d, i):
    F = 'flat_news_boxes'
    for s in (-1, 1): m.box(x + s * .20 - .03, x + s * .20 + .03, d - .18, d + .18, 0, .10, 'dark', scale=.2)
    m.box(x - .27, x + .27, d - .24, d + .24, .10, 1.08, F, faces={'d-': (i / 4, 0, i / 4 + .25, 1), 'd+': (.75, 0, 1, 1), 'x+': (.75, 0, 1, 1), 'x-': (.75, 0, 1, 1), 'h+': (.75, 0, 1, .2)})
    m.box(x - .29, x + .29, d - .26, d + .26, 1.08, 1.14, F, faces={'h+': (.75, 0, 1, .3), 'd-': (i / 4, 0, i / 4 + .25, .1)})
    m.box(x + .10, x + .22, d - .27, d - .23, .72, .96, 'steel', scale=.2)   # the coin box

def build(m):
    m.top(.010, -1.2, 1.2, -.7, .7, 'decal_news_shade', (0, 0, 1, 1))
    _box(m, -.62, 0, 0); _box(m, -.05, .03, 1)
    # the third one went over, door up
    slab(m, (.38, -.30, .02), (.54, .10, 0), (-.10, .48, 0), (0, 0, .98), 'flat_news_boxes', faces={'t': (.5, 0, .75, 1), 'f': (.75, 0, 1, 1), 'l': (.75, 0, 1, 1), 'r': (.75, 0, 1, 1), 'b': (.75, 0, 1, 1)}) if False else None
    # lying on its back: wide in x, long in d, low
    m.box(.42, .96, -.55, .48, .02, .50, 'flat_news_boxes', faces={'h+': (.5, 0, .75, 1), 'd-': (.75, 0, 1, .5), 'x+': (.75, 0, 1, 1), 'x-': (.75, 0, 1, 1), 'd+': (.75, 0, 1, .5)})
    for a, b in (((-.35, .22, .55), (-.30, .26, .42)), ((-.30, .26, .42), (-.12, .24, .55))): rod(m, a, b, .012, 'dark', 6)   # the chain
    m.box(-.95, -.62, -.62, -.38, .012, .03, 'cream', scale=.2)   # a paper that got out

def paint():
    rng = np.random.default_rng(4)
    pic = Image.new('RGB', (1024, 512), (40, 42, 46)); d = ImageDraw.Draw(pic)
    papers = [('THE DAILY', (18, 52, 110), 'TRAINS RUN\nON TIME'), ('EVENING\nPOSTER', (150, 34, 30), 'SNOW AGAIN\nTONIGHT'), ('FREE\nWEEKLY', (210, 140, 24), 'BEST OF\nTHE CITY')]
    for i, (name, c, head) in enumerate(papers):
        x = i * 256; d.rectangle((x, 0, x + 256, 512), fill=c)
        for j, line in enumerate(name.split('\n')): d.text((x + 20, 18 + j * 44), line, font=font(38), fill=(248, 248, 246))
        d.rectangle((x + 22, 118, x + 234, 360), fill=(240, 238, 232))   # today's paper behind the glass
        d.rectangle((x + 22, 118, x + 234, 150), fill=(30, 32, 38))
        for j, line in enumerate(head.split('\n')): d.text((x + 34, 166 + j * 42), line, font=font(34), fill=(22, 24, 28))
        d.rectangle((x + 34, 262, x + 140, 340), fill=(120, 132, 146))
        for yy in range(266, 340, 9): d.line((x + 150, yy, x + 224, yy), fill=(90, 92, 96), width=3)
        d.rectangle((x + 22, 118, x + 234, 360), outline=(24, 26, 30), width=8)
        d.polygon([(x + 150, 118), (x + 234, 118), (x + 180, 360), (x + 120, 360)], fill=(200, 214, 224))   # the glare
        d.rectangle((x + 30, 392, x + 130, 452), fill=(240, 238, 232)); d.text((x + 44, 406), '$2.00', font=font(34), fill=(30, 32, 38))
        d.rectangle((x + 150, 384, x + 226, 470), fill=(170, 174, 178))
    d.rectangle((768, 0, 1024, 512), fill=(54, 58, 62))
    a = np.asarray(pic).astype('f4') / 255
    a *= (.76 + .36 * noise(512, 1024, [(50, 1), (9, .6)], 6))[..., None]
    a[440:] *= np.linspace(1, .6, 72)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for i in range(90):
        x, y = rng.random() * 1024, rng.random() * 512; d.ellipse((x, y, x + 14, y + 6), fill=(86, 74, 64) if i % 2 else (180, 182, 180))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_news_boxes': pic, 'decal_news_shade': sh}

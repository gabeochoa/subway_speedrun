# Hand sanitizer on a column. It has been empty for a long time and everybody presses it anyway.
def build(m):
    # a steel shroud strapped to the column, the dispenser inside it, the window showing nothing left
    m.box(-.13, .13, -.145, 0, 1.02, 1.52, 'steel', scale=.35)
    m.box(-.145, .145, -.155, -.01, 1.50, 1.55, 'steel', scale=.3)
    for s in (-1, 1): m.box(s * .13 - .008, s * .13 + .008, -.16, 0, 1.02, 1.52, 'steel', scale=.3)
    m.box(-.105, .105, -.155, -.12, 1.06, 1.48, 'flat_sanitizer', r=(0, 0, .5, 1))
    m.front(-.158, -.105, .105, 1.06, 1.48, 'flat_sanitizer', (0, 0, .5, 1), -1)
    # the lever people keep pressing, and the drip tray under it with old drips set hard
    slab(m, V3((-.07, -.16, 1.10)), (.14, 0, 0), (0, -.075, -.045), (0, 0, -.018), 'flat_sanitizer', r=(.5, 0, 1, .5))
    m.box(-.03, .03, -.18, -.13, 1.03, 1.09, 'car_dark', scale=.1)
    m.box(-.11, .11, -.22, -.02, .94, .975, 'steel', scale=.25)
    m.top(.978, -.10, .10, -.21, -.03, 'flat_sanitizer', (.5, .5, 1, 1))
    for s in (-1, 1):
        rod(m, (s * .10, -.20, .96), (s * .10, -.02, 1.04), .006, 'steel', 5)
        m.box(s * .13 - .012, s * .13 + .012, -.02, .10, 1.16, 1.22, 'steel', scale=.15)   # straps round the column
        m.box(s * .13 - .012, s * .13 + .012, -.02, .10, 1.38, 1.44, 'steel', scale=.15)
    m.front(-.162, -.075, .075, 1.50, 1.60, 'flat_sanitizer', (.5, 0, 1, .2), -1)
FLOOR = False
def paint():
    rng = np.random.default_rng(43); pic = Image.new('RGB', (512, 256), (232, 234, 236)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 256), fill=(236, 238, 240))
    q.rectangle((86, 26, 170, 176), fill=(196, 204, 208), outline=(120, 128, 134), width=4)   # the window
    q.rectangle((90, 162, 166, 172), fill=(150, 190, 200))                                      # what is left of it
    q.rectangle((24, 190, 232, 232), fill=(30, 90, 150)); q.text((128, 198), 'SANITIZER', font=font(26), fill=(244, 248, 250), anchor='ma')
    q.ellipse((30, 36, 76, 82), fill=(30, 90, 150)); q.text((53, 42), '+', font=font(40), fill=(244, 248, 250), anchor='ma')
    for i in range(160): x, y = rng.random() * 256, rng.random() * 256; q.line((x, y, x + rng.normal(0, 16), y + rng.normal(0, 12)), fill=(196, 200, 204), width=3)
    q.rectangle((256, 0, 512, 128), fill=(70, 76, 82))
    q.rectangle((256, 128, 512, 256), fill=(120, 126, 130))
    for i in range(90): x, y = 256 + rng.random() * 256, 128 + rng.random() * 128; s = rng.random() * 22 + 4; q.ellipse((x, y, x + s, y + s * .6), fill=(170, 196, 200))
    a = np.asarray(pic, 'f4') / 255; a *= (.88 + .12 * noise(256, 512, [(70, 1), (10, .4)], 17))[..., None]
    return {'flat_sanitizer': a}

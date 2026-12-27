# A cash machine for a bank that exists only here, with a queue's worth of wear on the keys.
def build(m):
    m.box(-.45, .45, -.55, 0, .06, 1.78, 'flat_cash_machine', r=(.75, 0, 1, 1))
    m.box(-.41, .41, -.52, -.03, 0, .08, 'car_dark', scale=.5)
    # the face steps back as it rises, the way these do, and the header lights the pavement
    m.box(-.45, .45, -.58, -.50, .08, 1.74, 'flat_cash_machine', r=(0, 0, .625, 1))
    m.front(-.584, -.45, .45, .08, 1.74, 'flat_cash_machine', (0, 0, .625, 1), -1)
    m.box(-.47, .47, -.56, -.02, 1.74, 1.98, 'car_dark', scale=.4)
    m.front(-.565, -.46, .46, 1.76, 1.96, 'glow_cash_machine', (0, 0, 1, .25), -1)
    m.box(-.40, .40, -.60, -.50, 1.70, 1.74, 'glow_cash_machine', r=(0, .25, 1, .32))
    # screen in its recess, privacy wings, and the shelf hands rest on
    def face_d(h): return -.59
    m.box(-.34, .14, face_d(1.30) + .005, face_d(1.30) + .04, 1.02, 1.62, 'car_dark', scale=.3)
    m.front(-.596, -.31, .11, 1.06, 1.58, 'glow_cash_machine', (0, .32, .625, 1), -1)
    for s in (-1, 1): slab(m, V3((-.10 + s * .26, face_d(1.30) + .02, 1.04)), (0, -.13, 0), (0, .02, .60), (s * .010, 0, 0), 'car_dark', r=(0, 0, .3, .3))
    m.box(-.38, .38, -.70, -.52, .90, .95, 'brushed', scale=.4)
    # keypad, card slot with its green throat, receipt and cash slots, camera dot
    slab(m, V3((-.24, -.69, .955)), (.26, 0, 0), (0, .15, .035), (0, 0, -.010), 'flat_cash_machine', r=(.625, .5, .75, .75), faces={'t': (.625, .5, .75, .75), 'f': (.625, .5, .75, .75)})
    m.box(.20, .38, face_d(1.30) - .035, face_d(1.30) + .02, 1.22, 1.42, 'car_dark', scale=.2)
    m.front(face_d(1.30) - .04, .225, .355, 1.30, 1.335, 'glow_cash_machine', (.7, .32, .8, .42), -1)
    m.box(.18, .40, face_d(1.55) - .02, face_d(1.55) + .03, 1.52, 1.58, 'car_dark', scale=.15)
    m.box(-.36, .12, -.615, -.56, .58, .78, 'car_dark', scale=.3)
    m.front(-.618, -.34, .10, .64, .72, 'flat_cash_machine', (.625, .75, .75, .85), -1)
    tube(m, (.30, face_d(1.68), 1.68), 'd', .014, -.012, 'car_dark', 10, cap=('glow_cash_machine', (.85, .32, .9, .4)))
    # receipts nobody took, in the bin slot and on the floor
    for i in range(3):
        slab(m, V3((.16 + i * .012, -.60, .42 - i * .01)), (.16, 0, .01 * i), (0, -.05, .10), (0, -.004, 0), 'flat_cash_machine', r=(.625, .85, .75, 1))
    # cable and conduit up the side
    tube(m, (.47, -.10, .4), 'h', .016, 2.3, 'steel', 8)
def receipts(m): m.top(.006, -.5, .6, -1.35, -.55, 'decal_cash_machine', (0, 0, 1, 1)); return []
PIECES = {'cash_machine_paper': receipts}
def paint():
    rng = np.random.default_rng(33)
    g = Image.new('RGB', (512, 512), (16, 70, 74)); q = ImageDraw.Draw(g)
    q.rectangle((0, 0, 512, 128), fill=(12, 84, 88)); q.text((256, 26), 'HARBOR & VINE', font=font(56), fill=(240, 250, 248), anchor='ma')
    q.text((256, 90), 'B A N K', font=font(24), fill=(170, 226, 222), anchor='ma')
    q.rectangle((0, 128, 512, 164), fill=(226, 244, 242))
    q.rectangle((0, 164, 320, 512), fill=(18, 92, 98))
    q.text((36, 196), 'Insert card', font=font(42), fill=(244, 252, 250))
    q.text((36, 252), 'or tap to begin', font=font(30, False), fill=(196, 236, 232))
    for i, t in enumerate(('English', 'Espanol', 'More languages')):
        q.rounded_rectangle((36, 322 + i * 58, 246, 366 + i * 58), 10, fill=(240, 250, 248))
        q.text((58, 332 + i * 58), t, font=font(24), fill=(14, 70, 74))
    q.ellipse((206, 178, 306, 278), outline=(140, 220, 214), width=6)
    q.rectangle((358, 164, 410, 216), fill=(40, 220, 140)); q.rectangle((434, 164, 460, 205), fill=(220, 60, 50))
    a = np.asarray(g, 'f4') / 255; a *= (.92 + .08 * noise(512, 512, [(50, 1)], 6))[..., None]
    pic = Image.new('RGB', (512, 512), (64, 70, 74)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 320, 512), fill=(86, 94, 100))
    for i in range(700): x, y = rng.random() * 320, rng.random() * 512; q.line((x, y, x, y + rng.random() * 40), fill=(74, 82, 88) if rng.random() < .5 else (104, 112, 118), width=1)
    q.rectangle((0, 420, 320, 512), fill=(58, 64, 68))          # kicked
    for i in range(160): x, y = rng.random() * 320, 400 + rng.random() * 112; q.line((x, y, x + rng.normal(0, 26), y + rng.normal(0, 5)), fill=(44, 48, 52), width=3)
    q.rectangle((384, 0, 512, 512), fill=(52, 60, 66))
    q.rectangle((320, 256, 384, 384), fill=(40, 44, 48))        # keypad
    for r in range(4):
        for c in range(3):
            x, y = 326 + c * 20, 262 + r * 30; worn = (r * 3 + c) in (1, 4, 5, 7, 10)
            q.rounded_rectangle((x, y, x + 16, y + 24), 4, fill=(196, 200, 204) if worn else (150, 156, 162))
            q.text((x + 8, y + 3), '123456789*0#'[r * 3 + c], font=font(14), fill=(40, 44, 48), anchor='ma')
    q.rectangle((320, 384, 384, 436), fill=(22, 24, 26))
    q.rectangle((320, 436, 384, 512), fill=(240, 238, 232))
    for r in range(6): q.rectangle((328, 446 + r * 10, 376 - (r * 11) % 30, 450 + r * 10), fill=(150, 150, 148))
    b = np.asarray(pic, 'f4') / 255; b *= (.87 + .13 * noise(512, 512, [(80, 1), (10, .4)], 13))[..., None]
    p = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); q = ImageDraw.Draw(p)
    for i in range(9):
        x, y = rng.random() * 200, rng.random() * 210; q.rectangle((x, y, x + 34, y + 58), fill=(238, 236, 230, 235))
        for r in range(5): q.rectangle((x + 4, y + 8 + r * 9, x + 28 - (r * 5) % 12, y + 11 + r * 9), fill=(160, 160, 156, 235))
    return {'glow_cash_machine': a, 'flat_cash_machine': b, 'decal_cash_machine': p}

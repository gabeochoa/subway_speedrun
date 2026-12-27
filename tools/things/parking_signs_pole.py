# Three parking signs on one pole, and between them nobody can work out whether you can park there.
def build(m):
    tube(m, (0, 0, 0), 'h', .042, 3.3, 'grass', 12); tube(m, (0, 0, 0), 'h', .14, .12, 'iron', 14, r2=.08)
    for i, h in enumerate((2.62, 1.98, 1.42)):
        w = .34 if i else .38; tall = .60 if i < 2 else .50
        # the middle one has been bent by a truck
        turn = .16 if i == 1 else -.03 * i
        c, s = math.cos(turn), math.sin(turn)
        slab(m, (-w * c, -w * s, h), (2 * w * c, 2 * w * s, 0), (0, 0, tall), (-.014 * s, .014 * c, 0), 'flat_parking_signs',
             faces={'f': (i / 4, 0, (i + 1) / 4, 1), 'b': (i / 4, 0, (i + 1) / 4, 1), 't': (0, .96, .1, 1), 'l': (0, .9, .04, 1), 'r': (0, .9, .04, 1)})
        for dh in (.08, tall - .08): tube(m, (0, 0, h + dh - .03), 'h', .06, .06, 'steel', 10)

def paint():
    pic = Image.new('RGB', (1024, 512), (242, 242, 240)); d = ImageDraw.Draw(pic)
    def sign(x, color, head, lines):
        d.rectangle((x + 8, 8, x + 248, 504), outline=color, width=8)
        y = 28
        for t, size in head:
            w = d.textlength(t, font=font(size)); d.text((x + 128 - w / 2, y), t, font=font(size), fill=color); y += size + 12
        d.line((x + 20, y + 6, x + 236, y + 6), fill=color, width=5); y += 30
        for t in lines:
            size = 30
            while d.textlength(t, font=font(size)) > 214: size -= 2
            w = d.textlength(t, font=font(size)); d.text((x + 128 - w / 2, y), t, font=font(size), fill=color if 'EXCEPT' not in t else (40, 40, 44)); y += 42
        d.polygon([(x + 100, 452), (x + 196, 452), (x + 196, 436), (x + 226, 464), (x + 196, 492), (x + 196, 476), (x + 100, 476)], fill=color)
    sign(0, (190, 30, 28), [('NO', 74), ('STANDING', 40)], ['7AM-7PM', 'MON - FRI', 'EXCEPT SUNDAY'])
    sign(256, (14, 92, 54), [('2 HR', 62), ('PARKING', 40)], ['9AM-7PM', 'EXCEPT SUNDAY', 'METERED'])
    sign(512, (190, 30, 28), [('NO PARKING', 38)], ['8AM-9:30AM', 'TUES & FRI', 'STREET', 'CLEANING'])
    a = np.asarray(pic).astype('f4') / 255
    a *= (.80 + .30 * noise(512, 1024, [(50, 1), (8, .5)], 7))[..., None]
    return {'flat_parking_signs': np.clip(a, 0, 1)}

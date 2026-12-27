# The framed posters in the old Broadway cars. A map in one frame of each car, and the rest change from car to car.
GAPS = [(3.50, 7.83), (9.13, 13.47), (14.77, 19.10)]
ROWS = [[0, 3, 5, 2, 7, 4], [4, 1, 6, 0, 3, 7], [7, 5, 0, 6, 2, 1], [2, 7, 4, 5, 0, 6]]
def row(which):
    def build(m):
        inn = 1.41
        k = 0
        for side in (1, -1):
            for a, b in GAPS:
                card = ROWS[which][k]; k += 1
                d0, d1 = a + .68, a + 1.36
                lo, hi = sorted((side * (inn - .038), side * inn))
                m.box(lo, hi, d0, d1, .92, 1.66, 'wood', scale=.7)
                # the inner lip, then the poster behind its scuffed plastic
                lo, hi = sorted((side * (inn - .044), side * (inn - .034)))
                m.box(lo, hi, d0 + .025, d1 - .025, .945, 1.635, 'flat_old_car_posters_frame', r=(0, 0, 1, .2))
                u, v = (card % 4) / 4, (card // 4) / 2
                m.side(side * (inn - .046), d0 + .055, d1 - .055, .975, 1.605, 'flat_old_car_posters', (u, v, u + .25, v + .5), -side)
        return []
    return build
PIECES = {f'old_car_posters_{i}': row(i) for i in range(4)}
def paint():
    W, H = 256, 512
    serif = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', int(s))
    serif_r = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', int(s))
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    cards = []
    def new(bg):
        im = Image.new('RGB', (W, H), bg); cards.append(im); return ImageDraw.Draw(im)
    # 0 the system map, drawn for this game
    d = new((238, 236, 226)); d.rectangle((0, 0, W, 46), fill=(24, 24, 28)); d.text((16, 10), 'Subway Map', font=font(26), fill='white')
    d.polygon([(92, 70), (132, 60), (150, 190), (128, 330), (96, 350), (82, 220)], fill=(224, 218, 196))
    d.polygon([(160, 90), (256, 70), (256, 512), (150, 512), (138, 350), (158, 200)], fill=(228, 222, 202))
    d.polygon([(0, 120), (76, 100), (88, 512), (0, 512)], fill=(232, 226, 208))
    lines = [((210, 40, 40), [(118, 66), (112, 180), (104, 300), (70, 400), (42, 490)]), ((38, 120, 70), [(140, 62), (132, 180), (122, 300), (150, 410), (190, 500)]),
             ((240, 180, 30), [(200, 70), (150, 150), (116, 260), (96, 360), (130, 480)]), ((50, 90, 180), [(70, 90), (100, 190), (108, 310), (180, 390), (240, 430)]),
             ((130, 130, 134), [(20, 300), (110, 292), (190, 320), (250, 360)]), ((150, 84, 44), [(230, 90), (170, 180), (126, 280), (112, 370)])]
    for c, pts in lines:
        d.line(pts, fill=c, width=7, joint='curve')
        for x, y in pts: d.ellipse((x - 5, y - 5, x + 5, y + 5), fill='white', outline=(30, 30, 34), width=2)
    for t, x, y in (('HARLEM', 92, 96), ('QUEENS', 190, 150), ('14 St', 126, 278), ('BROOKLYN', 150, 452), ('THE BRONX', 170, 66)): d.text((x, y), t, font=font(13), fill=(90, 88, 80))
    # 1 poem
    d = new((244, 240, 228)); d.rectangle((0, 0, W, 58), fill=(42, 70, 92)); d.text((20, 16), 'POETRY ON THE TRAIN', font=font(15), fill='white')
    d.ellipse((70, 84, 190, 204), fill=(196, 214, 224)); d.polygon([(58, 190), (116, 120), (150, 190)], fill=(86, 112, 128)); d.polygon([(118, 190), (168, 132), (206, 190)], fill=(64, 88, 106))
    for i, t in enumerate(('The river does not hurry', 'for the train above it.', 'It keeps the light a while,', 'then gives it to the sea.')): d.text((24, 238 + i * 34), t, font=serif_r(19), fill=(52, 56, 66))
    d.text((24, 402), 'E. Halloran', font=font(15, 0), fill=(130, 126, 114)); d.text((24, 462), 'A new poem every season', font=font(13), fill=(42, 70, 92))
    # 2 courtesy
    d = new((24, 24, 30)); d.text((24, 30), 'OFFER', font=cond(76), fill='white'); d.text((24, 100), 'YOUR', font=cond(76), fill='white'); d.text((24, 170), 'SEAT', font=cond(76), fill=(240, 190, 50))
    d.rectangle((24, 278, 120, 286), fill=(240, 190, 50)); d.text((24, 308), 'To an older person,\na pregnant person,\nor anybody who needs it\nmore than you do.', font=font(19, 0), fill=(206, 206, 212), spacing=8)
    # 3 museum
    d = new((30, 32, 48))
    for i in range(70): x, y = (i * 67) % 240 + 8, (i * 43) % 250 + 70; d.ellipse((x, y, x + 4, y + 4), fill=(232, 214, 170))
    d.ellipse((58, 96, 198, 236), outline=(198, 156, 76), width=5); d.ellipse((96, 132, 162, 200), fill=(198, 156, 76))
    d.text((22, 24), 'MERIDIAN MUSEUM', font=font(15), fill=(198, 156, 76)); d.text((22, 356), 'The Night Sky,', font=serif(30), fill=(244, 240, 228)); d.text((22, 396), 'printed by hand', font=serif_r(24), fill=(196, 200, 216)); d.text((22, 462), 'Through March', font=font(15), fill=(198, 156, 76))
    # 4 college
    d = new((20, 48, 92)); d.polygon([(28, 300), (80, 170), (104, 170), (104, 132), (152, 132), (152, 170), (178, 170), (232, 300)], fill=(238, 230, 212))
    for x in range(64, 200, 28): d.rectangle((x, 216, x + 14, 260), fill=(20, 48, 92))
    d.rectangle((116, 248, 142, 300), fill=(90, 60, 36))
    d.text((22, 26), 'NORTHFIELD', font=cond(52), fill='white'); d.text((24, 82), 'COLLEGE', font=font(18), fill=(244, 198, 82)); d.text((24, 336), 'Open house\nSaturday', font=font(30), fill='white', spacing=6); d.text((24, 430), 'Evening classes\nfor working adults', font=font(16, 0), fill=(196, 214, 238), spacing=5)
    # 5 dental
    d = new((238, 246, 246)); d.rectangle((0, 0, W, 210), fill=(24, 104, 124))
    for i in range(4): d.rounded_rectangle((28 + i * 56, 62 + (i % 2) * 12, 72 + i * 56, 168 - (i % 2) * 8), 20, fill=(248, 250, 248))
    d.text((24, 238), 'Harlow\nDental', font=font(42), fill=(22, 54, 68), spacing=4); d.text((24, 356), 'Cleanings and fillings,\ntwo blocks from\nUnion Square', font=font(18, 0), fill=(80, 96, 102), spacing=6); d.text((24, 462), '212-555-0147', font=font(18), fill=(24, 104, 124))
    # 6 theatre
    d = new((64, 20, 38))
    for i in range(10): x = i * 28; d.line((x, 0, x + 40, 250), fill=(96, 32, 56) if i % 2 else (46, 14, 30), width=18)
    d.text((22, 274), 'THE LANTERN', font=font(15), fill=(240, 202, 110)); d.text((22, 306), 'A Street\nin Winter', font=serif(40), fill=(248, 240, 226), spacing=5); d.text((22, 434), 'Previews Tuesday\nRush tickets at the door', font=font(15, 0), fill=(224, 198, 202), spacing=6)
    # 7 bagels
    d = new((176, 44, 34))
    for i in range(6): cx, cy = 54 + (i % 3) * 76, 150 + (i // 3) * 92; d.ellipse((cx - 42, cy - 38, cx + 42, cy + 38), fill=(234, 194, 132)); d.ellipse((cx - 12, cy - 10, cx + 12, cy + 10), fill=(176, 44, 34)); d.arc((cx - 36, cy - 32, cx + 36, cy + 32), 200, 330, fill=(196, 140, 78), width=5)
    d.text((22, 24), 'HOT', font=cond(64), fill=(252, 240, 214)); d.text((130, 24), 'BAGELS', font=cond(64), fill=(252, 240, 214)); d.text((24, 360), 'Veselka Lane Bakery', font=serif(24), fill=(252, 240, 214)); d.text((24, 404), 'Out of the oven\nevery hour', font=font(18, 0), fill=(246, 206, 178), spacing=6)
    im = Image.new('RGB', (1024, 1024))
    for i, c in enumerate(cards):
        a = np.asarray(c).astype('f4') / 255
        y, x = np.mgrid[0:H, 0:W].astype('f4')
        a += (np.exp(-((x - y * .35 - 40) / 46) ** 2) * .10)[..., None]  # light on the plastic
        a *= (.88 + .12 * noise(H, W, [(80, 1), (9, .5)], 50 + i))[..., None]
        im.paste(Image.fromarray((np.clip(a ** 1.15 * .78, 0, 1) * 255).astype('u1')), ((i % 4) * W, (i // 4) * H))
    f = np.full((128, 256, 3), .14, 'f4') * (.7 + .55 * noise(128, 256, [(40, 1), (5, .6)], 3))[..., None]
    return {'flat_old_car_posters': im, 'flat_old_car_posters_frame': f}

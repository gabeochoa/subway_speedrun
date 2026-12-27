# The cards over the windows. Four sets for each kind of car, so no two cars next to each other carry the same row.
# The strip maps on the newer cars keep their places. Everything advertised here is made up.
import math
CARS = {'r160': (18.75, 1.50), 'r68': (22.95, 1.50), 'r142': (15.60, 1.33)}
# -1 leaves the holder empty, with the marks of the card that was there before.
ROWS = [
    [0, 5, 9, 3, 11, 7, 14, 2, 8, 12, 4, 15, 6, 10, 13, 1],
    [11, 2, -1, 8, 5, 13, 0, 10, 7, 15, 3, 9, 14, 6, 12, 4],
    [7, 14, 4, 12, 1, 8, 11, 5, 13, 0, 10, 2, -1, 15, 9, 3],
    [13, 8, 15, 6, 10, 3, 2, -1, 4, 11, 14, 7, 0, 5, 1, 12],
]

def row(kind, which):
    def build(m):
        pitch, half = CARS[kind]
        length, inn, new = pitch - .35, half - .09, kind != 'r68'
        n = round((length - .16) / 1.62)
        def face(pts, mat, uv):
            m.poly(pts, mat, [(uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1])])
        for side in (1, -1):
            order = ROWS[which] if side > 0 else ROWS[(which + 2) % 4][::-1]
            # the wall over the windows leans in from the window head to the lamps, as in tools/train.py
            a0, a1 = (inn, 1.74), (inn - .27, 2.03)
            lean = (-side * (a1[1] - a0[1]), 0, -(a0[0] - a1[0]))
            size = math.hypot(lean[0], lean[2])
            def at(d, t, off):
                return (side * (a0[0] + (a1[0] - a0[0]) * t) + lean[0] / size * off, d, a0[1] + (a1[1] - a0[1]) * t + lean[2] / size * off)
            for i in range(n):
                if new and i % 3 == 1:
                    continue  # the strip map
                a = .08 + (length - .16) * i / n
                b = .08 + (length - .16) * (i + 1) / n
                card = order[i % len(order)]
                for lo, hi, inset, off, mat, uv in (
                        (.035, .965, .006, .009, 'flat_car_cards_holder', (0, 0, 1, 1)),
                        (.075, .925, .020, .014, f'flat_car_cards_{max(card, 0) // 8}' if card >= 0 else 'flat_car_cards_holder',
                         (0, (card % 8) / 8, 1, (card % 8 + 1) / 8) if card >= 0 else (.08, .55, .92, .98))):
                    p, q = (b - inset, a + inset) if side > 0 else (a + inset, b - inset)
                    face([at(p, lo, off), at(q, lo, off), at(q, hi, off), at(p, hi, off)], mat, uv)
        return []
    return build

PIECES = {f'car_cards_{kind}_{i}': row(kind, i) for kind in CARS for i in range(4)}

def paint():
    W, H = 1024, 128
    def face(name, size):
        return ImageFont.truetype(name, int(size))
    serif = lambda s: face('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', s)
    serif_r = lambda s: face('/System/Library/Fonts/Supplemental/Georgia.ttf', s)
    cond = lambda s: face('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', s)
    narrow = lambda s: face('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf', s)
    mono = lambda s: face('/System/Library/Fonts/Menlo.ttc', s)
    cards = []
    def new(bg):
        im = Image.new('RGB', (W, H), bg); cards.append(im); return ImageDraw.Draw(im)
    def fit(d, text, make, size, wide):
        while make(size).getlength(text) > wide and size > 12: size -= 2
        return make(size)
    # 0 dental
    d = new((238, 244, 244)); d.rectangle((0, 0, 300, H), fill=(24, 104, 124))
    for i in range(5): d.rounded_rectangle((34 + i * 52, 30 + (i % 2) * 7, 72 + i * 52, 98 - (i % 2) * 5), 16, fill=(246, 248, 246))
    d.text((336, 18), 'Harlow Dental', font=font(43), fill=(22, 54, 68)); d.text((338, 72), 'Cleanings and fillings, two blocks from Union Square', font=font(20, 0), fill=(70, 84, 90)); d.text((338, 101), 'Evenings until 8   212-555-0147', font=font(17), fill=(24, 104, 124))
    # 1 museum
    d = new((28, 30, 44))
    for i in range(26): x = 660 + (i * 47) % 330; y = 12 + (i * 29) % 100; d.ellipse((x, y, x + 4, y + 4), fill=(232, 214, 170))
    d.ellipse((800, 18, 902, 120), outline=(196, 154, 74), width=4); d.ellipse((828, 44, 876, 94), fill=(196, 154, 74))
    d.text((38, 14), 'MERIDIAN MUSEUM', font=font(17), fill=(196, 154, 74)); d.text((36, 38), 'The Night Sky,', font=serif(42), fill=(242, 238, 226)); d.text((36, 82), 'printed by hand', font=serif_r(30), fill=(206, 208, 220)); d.text((690, 102), 'Through March', font=font(16, 0), fill=(206, 208, 220))
    # 2 college
    d = new((20, 48, 92)); d.polygon([(700, H), (790, 26), (820, 26), (820, 8), (850, 8), (850, 26), (880, 26), (975, H)], fill=(238, 230, 212))
    for x in range(770, 920, 30): d.rectangle((x, 58, x + 13, 86), fill=(20, 48, 92))
    d.text((40, 16), 'NORTHFIELD', font=cond(58), fill='white'); d.text((42, 76), 'COLLEGE  •  OPEN HOUSE SATURDAY', font=font(19), fill=(244, 198, 82)); d.text((42, 101), 'Evening classes for working adults', font=font(17, 0), fill=(204, 218, 238))
    # 3 coffee
    d = new((243, 226, 196)); d.rectangle((748, 0, W, H), fill=(92, 48, 28))
    d.polygon([(838, 28), (922, 28), (912, 112), (848, 112)], fill=(250, 246, 238)); d.rectangle((832, 18, 928, 30), fill=(62, 34, 20)); d.rectangle((846, 58, 916, 84), fill=(176, 96, 48))
    for x in (868, 896): d.arc((x - 12, -8, x + 12, 22), 300, 130, fill=(243, 226, 196), width=4)
    d.text((42, 20), 'Kestrel Coffee', font=serif(46), fill=(72, 38, 22)); d.text((44, 78), 'Open at five. The first train is not the first thing awake.', font=font(19, 0), fill=(110, 76, 56))
    # 4 glasses
    d = new((232, 230, 224)); d.rectangle((0, 0, 300, H), fill=(196, 44, 38))
    for cx in (770, 900): d.rounded_rectangle((cx - 58, 34, cx + 58, 92), 18, outline=(28, 28, 32), width=7)
    d.line((828, 48, 842, 48), fill=(28, 28, 32), width=7); d.line((712, 44, 672, 28), fill=(28, 28, 32), width=6); d.line((958, 44, 998, 28), fill=(28, 28, 32), width=6)
    d.text((42, 18), 'READ THE', font=cond(52), fill='white'); d.text((42, 65), 'SMALL PRINT', font=cond(52), fill=(28, 28, 32)); d.text((330, 42), 'Bellweather Optical\nExams this week\nSecond pair half price', font=font(20, 0), fill=(70, 70, 74), spacing=7)
    # 5 credit union
    d = new((18, 82, 70))
    for i in range(8): d.rectangle((700 + i * 38, 104 - i * 9, 726 + i * 38, 110), fill=(240, 198, 82) if i == 7 else (120, 178, 162))
    d.text((40, 18), 'Aster Federal Credit Union', font=font(34), fill='white'); d.text((42, 64), 'A savings account that starts with twenty dollars', font=font(21, 0), fill=(206, 232, 222)); d.text((42, 98), 'Members in all five boroughs', font=font(16), fill=(240, 198, 82))
    # 6 bookstore
    d = new((232, 222, 198))
    cols = [(150, 52, 42), (42, 76, 96), (196, 150, 62), (66, 96, 70), (110, 64, 92), (180, 90, 48), (52, 54, 70)]
    x = 36
    for i, c in enumerate(cols * 2): w = 22 + (i * 13) % 18; d.rectangle((x, 18 + (i % 3) * 5, x + w, 114), fill=c); d.line((x + 4, 34, x + w - 4, 34), fill=(238, 228, 200), width=3); x += w + 4
    d.text((470, 20), 'Marlow & Sons', font=serif(42), fill=(54, 42, 30)); d.text((472, 72), 'USED BOOKS  •  BOUGHT AND SOLD', font=font(17), fill=(130, 84, 48)); d.text((472, 98), 'Open until midnight, every night', font=font(17, 0), fill=(90, 76, 62))
    # 7 gym
    d = new((24, 24, 28)); d.polygon([(620, H), (760, 0), (1024, 0), (1024, H)], fill=(238, 86, 34))
    d.text((42, 12), 'FIFTH', font=cond(66), fill='white'); d.text((42, 68), 'ROUND', font=cond(66), fill=(238, 86, 34)); d.text((300, 32), 'Boxing and conditioning', font=font(24), fill='white'); d.text((300, 68), 'First class free', font=font(19, 0), fill=(190, 190, 196)); d.text((810, 38), '6 AM', font=cond(62), fill=(24, 24, 28)); d.text((812, 98), 'TO 10 PM', font=font(17), fill=(24, 24, 28))
    # 8 pharmacy / flu
    d = new((214, 230, 246)); d.rectangle((0, 0, W, 18), fill=(30, 92, 170)); d.rectangle((46, 24, 126, 58), fill=(30, 92, 170));
    d.rectangle((68, 22, 104, 106), fill=(30, 92, 170)); d.rectangle((44, 46, 128, 82), fill=(30, 92, 170))
    d.text((168, 18), 'Flu shots, no appointment', font=font(38), fill=(24, 52, 88)); d.text((170, 70), 'Wexler Pharmacy, on the corner by the park', font=font(20, 0), fill=(80, 96, 116)); d.text((170, 100), 'Bring your insurance card', font=font(16), fill=(30, 92, 170))
    # 9 theatre
    d = new((64, 20, 38))
    for i in range(18): x = 700 + i * 18; d.line((x, 0, x + 24, H), fill=(92, 30, 54) if i % 2 else (48, 14, 30), width=10)
    d.text((42, 12), 'THE LANTERN THEATRE', font=font(16), fill=(240, 202, 110)); d.text((40, 36), 'A Street in Winter', font=serif(44), fill=(248, 240, 226)); d.text((42, 92), 'Previews begin Tuesday  •  Rush tickets at the door', font=font(17, 0), fill=(224, 198, 202))
    # 10 grocery
    d = new((226, 236, 198)); d.rectangle((0, 104, W, H), fill=(66, 104, 54))
    for cx, cy, c in ((790, 76, (214, 64, 42)), (850, 62, (238, 150, 38)), (912, 78, (120, 168, 62)), (960, 58, (214, 64, 42))): d.ellipse((cx - 38, cy - 36, cx + 38, cy + 38), fill=c); d.line((cx, cy - 34, cx + 8, cy - 50), fill=(70, 96, 48), width=6)
    d.text((42, 16), 'Greenmarket,', font=serif(42), fill=(52, 84, 40)); d.text((42, 64), 'four days a week', font=serif(42), fill=(52, 84, 40)); d.text((360, 42), 'Monday, Wednesday,\nFriday and Saturday\nIn the square, rain or not', font=font(19, 0), fill=(96, 94, 78), spacing=6)
    # 11 law
    d = new((30, 40, 74)); d.rectangle((720, 0, W, H), fill=(240, 238, 232)); d.rectangle((760, 18, 768, 110), fill=(190, 186, 174))
    d.text((52, 16), 'Hurt at work?', font=font(42), fill='white'); d.text((54, 72), 'Call before you sign anything.', font=font(21, 0), fill=(196, 206, 230)); d.text((800, 24), 'OSMAN\n& RUIZ', font=serif(28), fill=(30, 40, 74), spacing=4); d.text((800, 94), '212-555-0193', font=font(17), fill=(150, 52, 42))
    # 12 laundry
    d = new((44, 116, 158))
    for i in range(3): x = 740 + i * 92; d.rounded_rectangle((x, 16, x + 78, 114), 8, fill=(240, 246, 248), outline=(130, 158, 172), width=3); d.ellipse((x + 10, 34, x + 68, 100), outline=(70, 110, 140), width=7); d.arc((x + 16, 44, x + 62, 96), 20, 240, fill=(130, 190, 214), width=10)
    d.text((42, 18), 'Suds & Fold', font=cond(60), fill='white'); d.text((44, 84), 'Wash and fold by the pound  •  Same day before noon', font=font(19, 0), fill=(206, 230, 242))
    # 13 moving
    d = new((242, 196, 54)); d.polygon([(700, 108), (700, 42), (900, 42), (900, 108)], fill=(250, 248, 240)); d.polygon([(900, 108), (900, 58), (950, 58), (986, 84), (986, 108)], fill=(52, 70, 92))
    for cx in (746, 856, 946): d.ellipse((cx - 18, 92, cx + 18, 124), fill=(30, 30, 34)); d.ellipse((cx - 7, 102, cx + 7, 116), fill=(190, 190, 186))
    d.text((42, 14), 'MOVING?', font=cond(64), fill=(34, 34, 38)); d.text((44, 82), 'Two men and a truck  •  Halloran Moving, licensed and insured', font=font(18, 0), fill=(80, 66, 30))
    # 14 music school
    d = new((238, 226, 198)); d.rectangle((0, 0, 16, H), fill=(150, 44, 48))
    for i in range(5): d.line((620, 34 + i * 13, 1000, 34 + i * 13), fill=(70, 66, 60), width=2)
    for i, x in enumerate(range(660, 990, 46)): y = 78 - (i * 17) % 46; d.ellipse((x, y, x + 24, y + 16), fill=(34, 32, 38)); d.line((x + 22, y + 6, x + 22, y - 34), fill=(34, 32, 38), width=3)
    d.text((42, 18), 'Piano, violin, voice', font=serif(38), fill=(44, 40, 52)); d.text((44, 72), 'The Alcott School of Music  •  Lessons for adults', font=font(18, 0), fill=(110, 100, 92))
    # 15 bakery, the one everybody knows by sight
    d = new((176, 44, 34))
    for i in range(7): d.ellipse((720 + i * 42, 44 + (i % 2) * 18, 770 + i * 42, 92 + (i % 2) * 18), fill=(232, 190, 128)); d.arc((730 + i * 42, 50 + (i % 2) * 18, 760 + i * 42, 84 + (i % 2) * 18), 200, 340, fill=(190, 132, 72), width=4)
    d.text((42, 14), 'HOT BAGELS', font=cond(70), fill=(252, 240, 214)); d.text((44, 88), 'Veselka Lane Bakery  •  Out of the oven every hour', font=font(18, 0), fill=(246, 206, 178))
    out = {}
    for sheet in range(2):
        im = Image.new('RGB', (W, H * 8))
        for i in range(8): im.paste(cards[sheet * 8 + i], (0, i * H))
        a = np.asarray(im).astype('f4') / 255
        a = a ** 1.18 * .70 * (.92 + .08 * noise(H * 8, W, [(160, 1), (18, .45)], 31 + sheet))[..., None]  # the light grid runs hotter than the baked car
        out[f'flat_car_cards_{sheet}'] = a
    # the holder itself, and below it the pale marks an empty one keeps
    h = np.zeros((256, 512, 3), 'f4'); h[:] = (.16, .16, .17); h *= (.78 + .30 * noise(256, 512, [(70, 1), (9, .6)], 7))[..., None]
    h[8:14] *= 1.7; h[-14:-8] *= .55
    h[140:] = (.62, .60, .55) * (.74 + .34 * noise(116, 512, [(90, 1), (12, .7), (3, .4)], 9))[..., None]
    h[140:150] *= .62; h[:, :6] *= .6; h[:, -6:] *= .6
    out['flat_car_cards_holder'] = h
    return out

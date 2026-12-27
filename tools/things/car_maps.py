# Framed maps and poem cards on the door pockets of the newer cars.
def build(m):
    # a slim steel frame, front toward -d
    m.box(-.24, .24, -.025, 0, 0, .72, 'brushed', scale=.5)
    m.box(-.215, .215, -.030, -.020, .025, .695, 'flat_car_maps_frame', r=(0, 0, 1, .1))
    return []
def card(k):
    def build(m):
        m.box(-.24, .24, -.025, 0, 0, .72, 'brushed', scale=.5)
        m.front(-.028, -.205, .205, .035, .685, 'flat_car_maps', (k / 4, 0, (k + 1) / 4, 1), -1)
        return []
    return build
PIECES = {f'car_maps_{i}': card(i) for i in range(4)}
def paint():
    W, H = 256, 512; im = Image.new('RGB', (1024, 512), (238, 236, 228)); d = ImageDraw.Draw(im)
    serif = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf', int(s))
    serif_r = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf', int(s))
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    # 0 system map
    d.rectangle((0, 0, W, 48), fill=(24, 24, 28)); d.text((18, 11), 'Subway Map', font=font(27), fill='white')
    d.polygon([(92, 76), (134, 66), (152, 210), (128, 350), (94, 372), (80, 230)], fill=(224, 218, 196))
    d.polygon([(164, 96), (256, 76), (256, 512), (148, 512), (140, 370), (158, 210)], fill=(228, 222, 202))
    d.polygon([(0, 130), (74, 108), (88, 512), (0, 512)], fill=(232, 226, 208))
    lines = [((210, 40, 40), [(118, 72), (112, 190), (104, 320), (70, 420), (42, 500)]), ((38, 120, 70), [(142, 68), (132, 190), (122, 320), (150, 430), (192, 505)]), ((240, 180, 30), [(202, 76), (150, 160), (116, 280), (96, 380), (132, 495)]), ((50, 90, 180), [(68, 96), (100, 200), (108, 330), (182, 410), (242, 450)]), ((130, 130, 134), [(16, 318), (110, 310), (192, 338), (252, 380)]), ((150, 84, 44), [(232, 96), (170, 190), (126, 300), (112, 390)])]
    for c, pts in lines:
        d.line(pts, fill=c, width=7, joint='curve')
        for x, y in pts: d.ellipse((x - 5, y - 5, x + 5, y + 5), fill='white', outline=(30, 30, 34), width=2)
    for t, x, y in (('HARLEM', 88, 102), ('QUEENS', 188, 160), ('14 St', 128, 296), ('BROOKLYN', 148, 470), ('THE BRONX', 168, 72)): d.text((x, y), t, font=font(13), fill=(92, 90, 82))
    # 1 poem
    x = 256; d.rectangle((x, 0, x + W, 512), fill=(244, 240, 228)); d.rectangle((x, 0, x + W, 58), fill=(42, 70, 92)); d.text((x + 20, 17), 'POETRY ON THE TRAIN', font=font(15), fill='white')
    d.ellipse((x + 68, 86, x + 192, 210), fill=(196, 214, 224)); d.polygon([(x + 54, 198), (x + 116, 122), (x + 152, 198)], fill=(86, 112, 128)); d.polygon([(x + 118, 198), (x + 170, 136), (x + 210, 198)], fill=(64, 88, 106))
    for i, t in enumerate(('The river does not hurry', 'for the train above it.', 'It keeps the light a while,', 'then gives it to the sea.')): d.text((x + 24, 252 + i * 34), t, font=serif_r(19), fill=(52, 56, 66))
    d.text((x + 24, 418), 'E. Halloran', font=font(15, 0), fill=(130, 126, 114))
    # 2 courtesy
    x = 512; d.rectangle((x, 0, x + W, 512), fill=(24, 24, 30))
    for i, t in enumerate(('OFFER', 'YOUR', 'SEAT')): d.text((x + 24, 34 + i * 76), t, font=cond(82), fill=(240, 190, 50) if i == 2 else 'white')
    d.rectangle((x + 24, 284, x + 126, 292), fill=(240, 190, 50))
    d.text((x + 24, 318), 'To an older person,\na pregnant person,\nor anybody who needs\nit more than you do.', font=font(19, 0), fill=(206, 206, 212), spacing=8)
    # 3 service notice
    x = 768; d.rectangle((x, 0, x + W, 512), fill=(240, 238, 230)); d.rectangle((x, 0, x + W, 70), fill=(178, 30, 34)); d.text((x + 20, 14), 'PLANNED', font=cond(42), fill='white'); d.text((x + 20, 42), '', font=font(12), fill='white')
    d.text((x + 20, 88), 'Work on the', font=font(30), fill=(32, 32, 38)); d.text((x + 20, 126), 'weekend', font=font(30), fill=(32, 32, 38))
    for i, t in enumerate(('Trains run local in', 'both directions', 'after midnight.', '', 'Check the signs on', 'the platform before', 'you board.', '', 'Allow extra time.')):
        d.text((x + 20, 196 + i * 27), t, font=font(18, 0), fill=(80, 80, 86))
    d.rectangle((x + 20, 452, x + 236, 488), fill=(32, 32, 38)); d.text((x + 128, 470), 'THIS WEEKEND', font=font(16), fill='white', anchor='mm')
    a = np.asarray(im).astype('f4') / 255
    yy, xx = np.mgrid[0:512, 0:1024].astype('f4'); a += (np.exp(-(((xx % 256) - yy * .3 - 30) / 44) ** 2) * .07)[..., None]
    return {'flat_car_maps': a ** 1.12 * .82, 'flat_car_maps_frame': np.full((64, 64, 3), .15, 'f4')}

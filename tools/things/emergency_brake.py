# The emergency brake and the intercom beside the end door.
def build(m):
    # back plate, with the instructions printed on it
    m.box(-.16, .16, -.018, 0, 0, .52, 'flat_emergency_brake', r=(0, 0, .5, 1), faces={'d-': (0, 0, .5, 1)})
    # the red cover over the handle, hinged at the top and latched at the bottom
    m.box(-.085, .085, -.075, -.018, .20, .44, 'flat_emergency_brake', r=(.52, .05, .98, .45))
    m.box(-.09, .09, -.082, -.02, .425, .455, 'steel', scale=.3)
    tube(m, (-.09, -.05, .44), 'x', .012, .18, 'steel', 8)
    m.box(-.025, .025, -.09, -.07, .16, .21, 'steel', scale=.2)
    # intercom below: speaker grille, red button
    m.box(-.09, .09, -.045, -.012, -.30, -.04, 'brushed', scale=.4)
    m.front(-.047, -.075, .075, -.28, -.06, 'flat_emergency_brake', (.52, .5, .98, .98), -1)
    tube(m, (0, -.055, -.235), 'd', .022, .018, 'flat_emergency_brake', 14, rr=(.55, .05, .65, .15))
    return []
def paint():
    im = Image.new('RGB', (512, 512), (232, 230, 222)); d = ImageDraw.Draw(im)
    cond = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf', int(s))
    d.rectangle((0, 0, 256, 512), fill=(236, 234, 226)); d.rectangle((0, 0, 256, 84), fill=(178, 30, 34))
    d.text((128, 28), 'EMERGENCY', font=cond(42), fill='white', anchor='mm'); d.text((128, 64), 'BRAKE', font=cond(42), fill='white', anchor='mm')
    for i, t in enumerate(('1. Lift the cover', '2. Pull the handle', '   all the way down', '', 'Use only in a', 'real emergency.', 'The train will stop', 'where it is.')):
        d.text((22, 330 + i * 22), t, font=font(17, 0), fill=(52, 52, 58))
    d.text((128, 118), 'Penalty for misuse', font=font(15), fill=(178, 30, 34), anchor='mm')
    # the cover
    d.rectangle((266, 20, 502, 230), fill=(186, 34, 38)); d.rectangle((266, 20, 502, 44), fill=(210, 64, 62))
    d.text((384, 104), 'EMERGENCY', font=cond(40), fill='white', anchor='mm'); d.text((384, 148), 'BRAKE', font=cond(40), fill='white', anchor='mm')
    d.text((384, 196), 'LIFT TO OPEN', font=font(15), fill=(246, 206, 200), anchor='mm')
    # speaker grille
    d.rectangle((266, 256, 502, 502), fill=(196, 196, 192))
    for y in range(286, 400, 13):
        for x in range(300, 480, 13): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(70, 70, 74))
    d.text((384, 272), 'INTERCOM', font=font(17), fill=(70, 70, 76), anchor='mm'); d.text((384, 480), 'Press and speak', font=font(15, 0), fill=(100, 100, 106), anchor='mm')
    a = np.asarray(im).astype('f4') / 255; a *= (.88 + .12 * noise(512, 512, [(80, 1), (8, .5)], 14))[..., None]
    return {'flat_emergency_brake': a ** 1.1 * .84}

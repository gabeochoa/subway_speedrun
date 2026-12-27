# The steel grates over the station, set into the sidewalk. Steam finds them on a cold night.
def build(m):
    m.box(-.78, .78, -.50, .50, 0, .035, 'flat_sidewalk_grate', faces={'h+': (0, 0, 1, 1), 'd-': (0, .92, 1, 1), 'd+': (0, .92, 1, 1), 'x+': (0, .92, 1, 1), 'x-': (0, .92, 1, 1)})
    m.box(-.86, .86, -.57, -.50, 0, .025, 'iron', scale=.3); m.box(-.86, .86, .50, .57, 0, .025, 'iron', scale=.3)
    m.box(-.86, -.78, -.57, .57, 0, .025, 'iron', scale=.3); m.box(.78, .86, -.57, .57, 0, .025, 'iron', scale=.3)
    return []

def paint():
    a = np.zeros((512, 512, 3), 'f4'); a[:] = (.10, .105, .11)
    a *= (.7 + .55 * noise(512, 512, [(50, 1), (9, .6), (3, .4)], 4))[..., None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for i in range(13):   # slots, warm dark below because the station is lit down there
        x = 22 + i * 37
        for y in range(24, 470, 8):
            t = abs(y - 250) / 250
            d.rectangle((x, y, x + 17, y + 8), fill=(int(58 - 34 * t), int(38 - 20 * t), int(20 - 8 * t)))
        d.line((x - 3, 20, x - 3, 492), fill=(120, 126, 132), width=3)
    for y in (16, 250, 486): d.rectangle((0, y, 512, y + 12), fill=(52, 55, 58))
    rng = np.random.default_rng(1)
    for i in range(160):
        x, y = rng.random() * 512, rng.random() * 512; d.ellipse((x, y, x + 4, y + 3), fill=(150, 140, 120) if i % 3 else (90, 70, 55))
    return {'flat_sidewalk_grate': pic}

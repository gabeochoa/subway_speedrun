# The red fire alarm post that still stands on New York corners, with the handle behind glass.
def build(m):
    F = 'flat_fire_alarm'
    m.top(.010, -.35, .35, -.35, .35, 'decal_alarm_shade', (0, 0, 1, 1))
    tube(m, (0, 0, 0), 'h', .19, .07, 'iron', 16, r2=.13); tube(m, (0, 0, .05), 'h', .075, .62, F, 14, rr=(.75, 0, 1, 1), r2=.062)
    tube(m, (0, 0, .60), 'h', .095, .06, F, 14, rr=(.75, 0, 1, 1))
    m.box(-.17, .17, -.11, .11, .66, 1.24, F, faces={'d-': (0, 0, .38, 1), 'd+': (.38, 0, .76, 1), 'x+': (.76, 0, 1, 1), 'x-': (.76, 0, 1, 1), 'h+': (.76, 0, 1, .2)})
    # gabled cap
    slab(m, (-.20, -.14, 1.24), (.40, 0, 0), (0, .14, .13), (0, 0, .025), F, (.76, 0, 1, .3))
    slab(m, (-.20, .14, 1.24), (.40, 0, 0), (0, -.14, .13), (0, 0, .025), F, (.76, 0, 1, .3))
    m.box(-.10, .10, -.125, -.105, .88, 1.08, 'dark', scale=.2)   # the glass
    m.box(-.055, .055, -.135, -.12, .95, 1.00, 'red_steel', scale=.2)
    tube(m, (0, 0, 1.37), 'h', .018, .12, 'iron', 8); ball(m, (0, 0, 1.52), (.045, .045, .045), F, (.8, .2, 1, .5), 10, 7)

def paint():
    rng = np.random.default_rng(8)
    a = np.ones((512, 512, 3), 'f4') * np.array((.55, .08, .07))
    a *= (.70 + .50 * noise(512, 512, [(48, 1), (9, .6), (3, .4)], 5))[..., None]
    a[440:] *= np.linspace(1, .5, 72)[:, None, None]
    pic = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    for x in (0, 195):
        d.rectangle((x + 12, 12, x + 183, 500), outline=(110, 22, 20), width=6)
        d.rectangle((x + 24, 30, x + 171, 112), fill=(240, 238, 232)); d.text((x + 60, 42), 'FIRE', font=font(46), fill=(170, 28, 24))
        d.text((x + 34, 130), 'ALARM', font=font(38), fill=(245, 242, 236))
        d.rectangle((x + 34, 196, x + 161, 340), fill=(34, 36, 40))
        d.text((x + 28, 360), 'BREAK GLASS', font=font(20), fill=(245, 242, 236)); d.text((x + 40, 388), 'PULL DOWN', font=font(20), fill=(245, 242, 236))
        d.ellipse((x + 76, 430, x + 120, 474), outline=(240, 238, 232), width=4); d.text((x + 86, 442), '14', font=font(22), fill=(240, 238, 232))
    for i in range(120):
        x, y = rng.random() * 512, rng.random() * 512; d.ellipse((x, y, x + 7, y + 4), fill=(96, 66, 52) if i % 2 else (170, 165, 158))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .55
    return {'flat_fire_alarm': pic, 'decal_alarm_shade': sh}

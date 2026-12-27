# A stand of invented flags and scarves, bright against the night.
def build(m):
    m.top(.010, -1.8, 1.8, -.8, .8, 'decal_flag_shade', (0, 0, 1, 1))
    m.box(-1.4, 1.4, -.4, .4, 0, .82, 'flat_flag_table', faces={'d-': (0, 0, 1, 1), 'h+': (0, .8, .4, 1)})
    for tier in range(3):
        for i in range(9):
            x = -1.15 + i * .29; d = -.22 + tier * .24
            tube(m, (x, d, .82), 'h', .012, .72 + tier * .22, 'steel', 7)
            h = 1.50 + tier * .22
            secs = [[(x + .36 * t, d + .08 * math.sin(t * 6 + i), h - .34), (x + .36 * t, d + .10 * math.sin(t * 6 + i + 1), h)] for t in np.linspace(0, 1, 7)]
            loft(m, secs, [('soft_invented_flags', ((i + tier * 3) % 6 / 6, 0, (i + tier * 3) % 6 / 6 + .166, 1), None)], list(np.linspace(0, 1, 7)), closed=False, smooth=True)
    for i in range(7):
        x = -1.1 + i * .37
        slab(m, (x, .48, .95), (.26, 0, 0), (0, .06, .95), (0, .02, 0), 'soft_invented_flags', (i % 6 / 6, 0, i % 6 / 6 + .166, .35))
    tube(m, (-1.5, .5, 0), 'h', .025, 2.1, 'dark', 9); tube(m, (1.5, .5, 0), 'h', .025, 2.1, 'dark', 9); rod(m, (-1.5, .5, 2.05), (1.5, .5, 2.05), .018, 'dark', 7)

def paint():
    pic = Image.new('RGB', (1024, 256), (255, 255, 255)); d = ImageDraw.Draw(pic)
    pals = [((210, 40, 60), (250, 220, 80)), ((30, 80, 190), (250, 250, 250)), ((30, 160, 110), (250, 220, 80)), ((250, 150, 40), (90, 40, 140)), ((140, 60, 190), (250, 250, 250)), ((240, 220, 70), (200, 40, 60))]
    for i, (a, b) in enumerate(pals):
        x = i * 170; d.rectangle((x, 0, x + 170, 256), fill=a)
        if i % 3 == 0: d.ellipse((x + 45, 48, x + 125, 128), fill=b)
        elif i % 3 == 1:
            for k in range(4): d.rectangle((x, k * 64, x + 170, k * 64 + 32), fill=b)
        else: d.polygon([(x, 256), (x + 85, 30), (x + 170, 256)], fill=b)
    t = Image.new('RGB', (512, 128), (30, 34, 60)); e = ImageDraw.Draw(t); e.text((120, 38), 'FLAGS · SCARVES', font=font(42), fill=(255, 240, 200))
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'soft_invented_flags': pic, 'flat_flag_table': t, 'decal_flag_shade': sh}

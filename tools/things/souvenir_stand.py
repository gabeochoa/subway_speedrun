# A souvenir table under a bright lamp: snow globes, little towers, hats and shirts nobody needs.
def build(m):
    m.top(.010, -2.4, 2.4, -1.0, 1.0, 'decal_souvenir_shade', (0, 0, 1, 1))
    m.box(-1.9, 1.9, -.55, .55, .12, .88, 'flat_souvenir_table', faces={'d-': (0, 0, 1, .75), 'x+': (0, .75, .3, 1), 'x-': (0, .75, .3, 1), 'h+': (0, .75, .5, 1)})
    for tier, (lo, hi, d) in enumerate(((.88, .94, -.45), (1.22, 1.28, .02), (1.58, 1.64, .42))):
        m.box(-1.85, 1.85, d, d + .42, lo, hi, 'dark', scale=.6)
        for i in range(13):
            x = -1.68 + i * .28
            if tier == 0:      # snow globes
                tube(m, (x, d + .20, hi), 'h', .085, .05, 'dark', 14)
                ball(m, (x, d + .20, hi + .14), (.095, .095, .095), 'glow_snow_globes', (i % 4 / 4, 0, i % 4 / 4 + .25, 1), 16, 12)
            elif tier == 1:    # little towers
                tube(m, (x, d + .20, hi), 'h', .09, .04, 'dark', 12)
                m.box(x - .055, x + .055, d + .14, d + .26, hi + .04, hi + .30, 'flat_little_towers', scale=.3)
                tube(m, (x, d + .20, hi + .30), 'h', .012, .14, 'steel', 7)
            else:              # hats
                ball(m, (x, d + .20, hi + .05), (.11, .11, .08), 'soft_souvenir_hats', (i % 4 / 4, 0, i % 4 / 4 + .25, 1), 14, 9, flat=.2)
                disc(m, (x, d + .08, hi + .04), .10, 'soft_souvenir_hats', (i % 4 / 4, 0, i % 4 / 4 + .25, .3), 14)
    # the frame, shirts on a line, and a work lamp on a pole
    for s in (-1, 1):
        tube(m, (s * 1.95, .55, 0), 'h', .028, 2.9, 'dark', 9); tube(m, (s * 1.95, -.55, 0), 'h', .028, 2.55, 'dark', 9)
        rod(m, (s * 1.95, -.55, 2.55), (s * 1.95, .55, 2.9), .022, 'dark', 7)
    rod(m, (-1.95, .55, 2.9), (1.95, .55, 2.9), .022, 'dark', 7); rod(m, (-1.95, -.55, 2.55), (1.95, -.55, 2.55), .022, 'dark', 7)
    slab(m, (-2.05, -.65, 2.58), (4.1, 0, 0), (0, 1.3, .38), (0, 0, .03), 'soft_souvenir_canopy', (0, 0, 1, 1))
    for i in range(6):
        x = -1.55 + i * .62
        m.front(.52, x - .26, x + .26, 1.78, 2.72, 'flat_souvenir_shirts', (i / 6, 0, i / 6 + .166, 1), -1)
    tube(m, (2.25, -.2, 0), 'h', .025, 2.6, 'dark', 9)
    rod(m, (2.25, -.2, 2.6), (1.8, -.3, 2.75), .02, 'dark', 7)
    for i in range(3): ball(m, (1.35 + i * .4, -.34, 2.68), (.075, .075, .075), 'glow_snow_globes', (.8, 0, 1, .3), 12, 9)

def paint():
    rng = np.random.default_rng(3)
    pic = Image.new('RGB', (1024, 256), (24, 34, 80)); d = ImageDraw.Draw(pic)
    d.text((180, 42), 'NEW YORK CITY', font=font(92), fill=(255, 250, 238)); d.text((330, 158), 'GIFTS  ·  HATS  ·  SHIRTS', font=font(38), fill=(255, 206, 100))
    g = Image.new('RGB', (512, 256), (180, 210, 235)); e = ImageDraw.Draw(g)
    for i, c in enumerate([(210, 70, 60), (60, 110, 200), (50, 170, 140), (250, 190, 70)]):
        x = i * 128; e.rectangle((x, 150, x + 128, 256), fill=c)
        for k in range(9): e.rectangle((x + 8 + k * 13, 256 - 60 - (k * 37) % 90, x + 18 + k * 13, 256), fill=(40, 50, 84))
        for k in range(90):
            px, py = x + rng.random() * 124, rng.random() * 250; e.ellipse((px, py, px + 4, py + 4), fill=(255, 255, 255))
    s = Image.new('RGB', (1024, 256), (240, 240, 240)); f = ImageDraw.Draw(s)
    for i, (c, t) in enumerate([((24, 34, 80), 'NYC'), ((240, 240, 238), 'NYC'), ((190, 30, 40), '42 ST'), ((20, 140, 120), 'NYC'), ((30, 30, 36), 'TIMES'), ((250, 190, 60), 'NYC')]):
        x = i * 170; f.rectangle((x, 0, x + 170, 256), fill=(18, 18, 22))
        f.polygon([(x + 34, 256), (x + 34, 70), (x + 6, 96), (x + 22, 40), (x + 62, 16), (x + 108, 16), (x + 148, 40), (x + 164, 96), (x + 136, 70), (x + 136, 256)], fill=c)
        f.text((x + 48, 108), t, font=font(44), fill=(240, 240, 238) if i != 1 else (190, 30, 40))
        f.ellipse((x + 68, 52, x + 102, 86), fill=(220, 50, 60))
    h = np.zeros((128, 512, 3), 'f4')
    for i, c in enumerate(((.10, .14, .38), (.75, .12, .18), (.12, .12, .14), (.08, .45, .40))): h[:, i * 128:(i + 1) * 128] = c
    a = np.zeros((256, 256, 3), 'f4')
    for i in range(8): a[:, i * 32:(i + 1) * 32] = (.10, .16, .45) if i % 2 == 0 else (.92, .90, .86)
    y, x = np.mgrid[-1:1:128j, -1:1:128j]; sh = np.zeros((128, 128, 4), 'f4'); sh[..., 3] = np.clip((1 - np.hypot(x, y)) * 1.5, 0, 1) * .5
    return {'flat_souvenir_table': pic, 'glow_snow_globes': g, 'flat_souvenir_shirts': s, 'soft_souvenir_hats': h,
            'soft_souvenir_canopy': a, 'flat_little_towers': np.ones((128, 128, 3), 'f4') * np.array((.72, .74, .78)), 'decal_souvenir_shade': sh}

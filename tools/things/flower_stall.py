# Buckets of flower_stall by the newsstand, wrapped in paper, with the prices on cards.
def build(m):
    rng = np.random.default_rng(14)
    m.box(-1.85,1.85,-.10,0,0,2.72,'car_dark',scale=.3)
    m.front(-.11,-1.85,1.85,2.24,2.72,'glow_flower_stall',(0,0,1,.22),-1)
    m.front(-.11,-1.75,1.75,.1,2.24,'glow_flower_stall',(0,.22,1,1),-1)
    for x in (-1.8,-.6,.6,1.8): m.box(x-.03,x+.03,-.14,-.08,0,2.24,'iron',scale=.08)
    cols = [(.78, .16, .20), (.92, .55, .12), (.94, .80, .18), (.88, .42, .58), (.55, .36, .72), (.94, .92, .88)]
    def bouquet(x, d, h, c, seed):
        r = np.random.default_rng(seed)
        tube(m, (x, d, h - .22), 'h', .035, .24, 'soft_flower_stall', 10, rr=(.5, 0, 1, 1), r2=.105)   # paper wrap
        for i in range(8):
            a, rad = r.random() * 6.28, r.random() ** .6 * .095
            fx, fd, fh = x + math.cos(a) * rad, d + math.sin(a) * rad, h + .03 + r.random() * .09 - rad * .35
            rod(m, (x, d, h - .05), (fx, fd, fh - .03), .004, 'soft_flower_stall', 4, rr=(0, .5, .25, 1))
            ball(m, (fx, fd, fh), (.034, .034, .028), 'soft_flower_stall', (c * .125, 0, c * .125 + .125, .5), 8, 6, wobble=.3, seed=seed + i)
            if i % 3 == 0: ball(m, (fx + .035, fd, fh - .045), (.045, .016, .020), 'soft_flower_stall', (0, .5, .25, 1), 7, 5, wobble=.2, seed=seed + 40 + i)
    spots = [(-1.35,-.55,0),(-.95,-.68,1),(-.55,-.55,2),(-.15,-.68,3),(.25,-.55,4),(.65,-.68,5),(-1.15,-.18,4),(-.35,-.18,0),(.45,-.18,2)]
    for k, (x, d, c) in enumerate(spots):
        # galvanized bucket, water in it, a crate under the back row so they step up
        h0 = .30 if d > -.3 else 0
        if h0: m.box(x - .19, x + .19, d - .15, d + .15, 0, .30, 'flat_flower_stall', r=(0, .5, .5, 1))
        tube(m, (x, d, h0), 'h', .135, .36, 'steel_flower_stall', 18, rr=(0, 0, 1, 1), r2=.175)
        tube(m, (x, d, h0 + .35), 'h', .178, .025, 'steel_flower_stall', 18, rr=(0, 0, 1, 1))
        disc(m, (x, d, h0 + .31), .165, 'shiny_flower_stall', (0, 0, 1, 1), 18)
        rod(m, (x - .17, d, h0 + .34), (x - .20, d - .10, h0 + .18), .006, 'brushed', 5)
        for i in range(2): bouquet(x + (i % 2 - .5) * .13, d + (i // 2 - .5) * .13, h0 + .62 + (i % 3) * .045, (c + i) % 6, 100 + k * 20 + i)
        slab(m, V3((x - .07, d - .20, h0 + .38)), (.14, 0, 0), (0, -.015, .10), (0, -.004, 0), 'flat_flower_stall', r=(k % 3 * .166, 0, k % 3 * .166 + .166, .5), faces={'f': (k % 3 * .166, 0, k % 3 * .166 + .166, .5)})
        rod(m, (x, d - .19, h0 + .38), (x, d - .12, h0 + .20), .003, 'wood', 4)
    # fallen petals and a watering can
    tube(m, (.86, .18, 0), 'h', .10, .20, 'flat_flower_stall', 14, rr=(.5, .5, 1, 1), r2=.085)
    rod(m, (.86, .18, .16), (.72, .10, .26), .013, 'flat_flower_stall', 7, rr=(.5, .5, 1, 1))
    rod(m, (.94, .18, .18), (1.02, .18, .30), .009, 'flat_flower_stall', 6, rr=(.5, .5, 1, 1))
def petals(m): m.top(.006, -1.7, 1.0, -.95, 0, 'decal_flower_stall', (0, 0, 1, 1)); return []
PIECES = {'flower_stall_petals': petals}
def paint():
    rng = np.random.default_rng(47)
    s = np.zeros((256, 512, 3), 'f4'); cols = [(.78,.16,.20),(.92,.55,.12),(.94,.80,.18),(.88,.42,.58),(.55,.36,.72),(.94,.92,.88)]
    for i, c in enumerate(cols): s[:128, i*64:(i+1)*64] = c
    s[128:, :128] = (.16, .34, .18); s[:, 256:] = (.86, .80, .70)
    s *= (.68 + .32 * noise(256, 512, [(9, 1), (4, .6)], 5))[..., None]
    galv = np.full((256, 256, 3), .62, 'f4'); galv *= (.72 + .28 * noise(256, 256, [(22, 1), (7, .6)], 9))[..., None]
    galv[:36] *= 1.08; galv[220:] *= .72
    pic = Image.new('RGB', (512, 256), (244, 242, 236)); q = ImageDraw.Draw(pic)
    for i, t in enumerate(('$12', '$15', '$8')):
        q.rectangle((i*85, 0, i*85+85, 128), fill=(248, 246, 240)); q.text((i*85+42, 30), t, font=font(44), fill=(30, 30, 34), anchor='ma')
        q.text((i*85+42, 86), 'bunch', font=font(18, False), fill=(90, 90, 96), anchor='ma')
    q.rectangle((0, 128, 256, 256), fill=(40, 44, 50))
    for y in range(140, 250, 30): q.rectangle((8, y, 248, y + 13), fill=(66, 72, 80))
    for x in range(30, 250, 38): q.rectangle((x, 134, x + 12, 250), fill=(66, 72, 80))
    q.rectangle((256, 128, 512, 256), fill=(36, 92, 74))
    p = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); q = ImageDraw.Draw(p)
    for i in range(150):
        x, y = rng.random() * 256, rng.random() * 256; c = cols[i % 6]
        q.ellipse((x, y, x + 9, y + 5), fill=tuple(int(v * 255) for v in c) + (220,))
    for i in range(30): x, y = rng.random() * 256, rng.random() * 256; q.ellipse((x, y, x + 22, y + 9), fill=(30, 34, 36, 70))
    shop=Image.new('RGB',(1024,512),(230,220,198)); g=ImageDraw.Draw(shop)
    g.rectangle((0,0,1024,113),fill=(34,80,58)); g.text((512,18),'SQUARE  FLOWERS',font=font(66),fill=(250,240,210),anchor='ma')
    g.rectangle((0,113,1024,512),fill=(96,102,84))
    for r,yy in enumerate((170,290)):
        g.rectangle((30,yy+76,994,yy+84),fill=(90,72,52))
        for i in range(18):
            x=50+i*54
            for k in range(9):
                import math as _m
                a=k*2.4; g.ellipse((x+18*_m.cos(a),yy+26+14*_m.sin(a),x+18*_m.cos(a)+20,yy+26+14*_m.sin(a)+20),fill=[(210,70,80),(240,170,60),(230,130,170),(250,240,230),(160,120,210)][(i+r)%5])
            g.polygon([(x,yy+76),(x+34,yy+76),(x+24,yy+34),(x+10,yy+34)],fill=(70,110,70))
    g.rectangle((0,420,1024,512),fill=(120,100,78))
    gl=np.asarray(shop,'f4')/255; gl[113:]*=.92
    return {'glow_flower_stall':gl,'soft_flower_stall': s, 'steel_flower_stall': galv, 'flat_flower_stall': np.asarray(pic, 'f4') / 255, 'shiny_flower_stall': np.full((128,128,3), (.10,.13,.12), 'f4'), 'decal_flower_stall': p}

# A big double-faced clock from when the L was new, stopped a long time ago.
FLOOR = False
def build(m):
    C, R = 2.34, .48
    tube(m, (0, -.075, C), 'd', R, .15, 'iron', 28)
    for s in (-1, 1):
        tube(m, (0, s * .075, C), 'd', R + .018, s * .025, 'brushed', 28)
        # face, as a disc that looks the right way from its own side
        n = 28; ring = [(R * math.cos(2*math.pi*i/n) * (1 if s < 0 else -1), s * .102, C + R * math.sin(2*math.pi*i/n)) for i in range(n)]
        for i in range(n):
            a, b = ring[i], ring[(i+1) % n]
            def uv(p): return ((p[0] / R * (1 if s < 0 else -1) + 1) / 2, 1 - ((p[2]-C) / R + 1) / 2)
            pts = [(0, s*.102, C), a, b] if s < 0 else [(0, s*.102, C), b, a]
            m.poly(pts, 'flat_stopped_clock', [uv(p) for p in pts]); m.poly(pts[::-1], 'flat_stopped_clock', [uv(p) for p in pts[::-1]])
        ball(m, (0, s * .115, C), (.035, .018, .035), 'iron', (0,0,1,1), 10, 6)
    m.box(-.07, .07, -.05, .05, C + R - .02, C + R + .10, 'iron', scale=.3)
    for x in (-.28, .28):
        rod(m, (x, 0, C + .36), (x * .55, 0, 3.34), .016, 'iron', 8)
    rod(m, (0, 0, C + R + .06), (0, 0, 3.34), .020, 'iron', 8)
    m.box(-.16, .16, -.08, .08, 3.30, 3.36, 'iron', scale=.35)
    for i in range(12):
        a = 2 * math.pi * i / 12
        ball(m, ((R+.01)*math.cos(a), 0, C + (R+.01)*math.sin(a)), (.016,.09,.016), 'brushed', (0,0,1,1), 7, 5)
def paint():
    import math
    h = w = 512; a = np.tile(np.array((.94, .93, .89), 'f4'), (h, w, 1))
    a *= (.74 + .26 * noise(h, w, [(120, 1), (24, .5), (5, .25)], 11))[..., None]
    y, x = np.mgrid[:h, :w]; r = np.hypot(x-w/2, y-h/2) / (w/2)
    a *= (1 - .38 * np.clip(r - .72, 0, 1))[..., None]
    a[..., 0] += np.clip(r-.8,0,1)*.10; a[..., 2] -= np.clip(r-.8,0,1)*.08  # rust creeping in
    pic = Image.fromarray((np.clip(a,0,1)*255).astype('u1')); d = ImageDraw.Draw(pic); c = w/2
    d.ellipse((10,10,w-11,h-11), outline=(42,40,36), width=17)
    d.ellipse((34,34,w-35,h-35), outline=(90,84,70), width=3)
    for i in range(60):
        ang = 2*math.pi*i/60; big = i % 5 == 0; r0, r1 = (196, 228) if big else (214, 228)
        d.line((c+r0*math.sin(ang), c-r0*math.cos(ang), c+r1*math.sin(ang), c-r1*math.cos(ang)), fill=(35,34,30), width=9 if big else 3)
    for i, word in enumerate(('12','1','2','3','4','5','6','7','8','9','10','11')):
        ang = 2*math.pi*i/12; f = font(62); box = d.textbbox((0,0), word, font=f)
        d.text((c+164*math.sin(ang)-(box[2]+box[0])/2, c-164*math.cos(ang)-(box[3]+box[1])/2), word, font=f, fill=(35,34,30))
    d.text((c-58, c+62), '14 STREET', font=font(21), fill=(80,74,62))
    # stopped at 7:05, the hour hand a little past seven
    for ang, ln, wide in ((2*math.pi*(7+5/60)/12, 118, 16), (2*math.pi*5/60, 178, 10)):
        d.line((c-22*math.sin(ang), c+22*math.cos(ang), c+ln*math.sin(ang), c-ln*math.cos(ang)), fill=(28,27,24), width=wide)
    rng = np.random.default_rng(4)
    for i in range(46):
        x0 = rng.integers(30, w-30); y0 = rng.integers(0, 170)
        d.line((x0,y0,x0+rng.integers(-6,7),y0+rng.integers(20,120)), fill=(112,92,64), width=3)
    return {'flat_stopped_clock': pic}

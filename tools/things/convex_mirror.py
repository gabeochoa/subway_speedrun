# A convex mirror at a blind corner. The picture in it is this corridor, painted small and bent.
FLOOR = False
def build(m):
    m.box(-.07, .07, -.05, 0, 2.28, 2.58, 'steel', scale=.2)
    rod(m, (0, -.04, 2.52), (0, -.40, 2.58), .015, 'steel', 8)
    rod(m, (0, -.04, 2.34), (0, -.36, 2.44), .011, 'steel', 8)
    c = np.array((0, -.44, 2.34)); n, rings = 28, 8
    def at(a, t):
        r = .35 * t
        dent = .030 * math.exp(-(((math.cos(a)*r - .17)/.10)**2 + ((math.sin(a)*r + .09)/.10)**2))
        return tuple(c + np.array((math.cos(a)*r, -.10*(1-t*t) + dent, math.sin(a)*r)))
    def uv(a, t): return (.5 + math.cos(a)*t*.5, .5 - math.sin(a)*t*.5)
    for k in range(rings):
        for j in range(n):
            a, b, t0, t1 = j/n*6.283, (j+1)/n*6.283, k/rings, (k+1)/rings
            pts = [at(a,t0), at(b,t0), at(b,t1), at(a,t1)] if k else [at(0,0), at(b,t1), at(a,t1)]
            u = [uv(a,t0), uv(b,t0), uv(b,t1), uv(a,t1)] if k else [(.5,.5), uv(b,t1), uv(a,t1)]
            m.poly(pts[::-1], 'shiny_convex_mirror', u[::-1])
    for j in range(n):
        a, b = j/n*6.283, (j+1)/n*6.283
        p = lambda q, d: tuple(c + np.array((math.cos(q)*.355, d, math.sin(q)*.355)))
        rod(m, p(a, .004), p(b, .004), .013, 'flat_convex_mirror', 6)
        m.poly([tuple(c + np.array((0, .075, 0))), p(a, .01), p(b, .01)], 'flat_convex_mirror', [(.5,.5),(0,0),(.1,0)])
def paint():
    # the corridor from this corner, squeezed into a circle: ceiling and lights above, tile walls
    # falling away both sides, the dark cut in the middle, floor and people below
    S = 512; pic = Image.new('RGB', (S, S), (210, 212, 210)); q = ImageDraw.Draw(pic)
    vx, vy = 268, 252
    q.polygon([(0,0),(S,0),(vx+70,vy-60),(vx-70,vy-60)], fill=(196, 188, 172))          # ceiling
    q.polygon([(0,S),(S,S),(vx+80,vy+54),(vx-80,vy+54)], fill=(206, 198, 184))          # floor
    q.polygon([(0,0),(vx-70,vy-60),(vx-80,vy+54),(0,S)], fill=(232, 234, 232))          # walls
    q.polygon([(S,0),(vx+70,vy-60),(vx+80,vy+54),(S,S)], fill=(224, 226, 224))
    q.rectangle((vx-76, vy-62, vx+76, vy+56), fill=(58, 64, 72))                        # the cut beyond
    for i in range(5): q.rectangle((vx-66+i*28, vy-40, vx-48+i*28, vy+30), fill=(38, 44, 52))
    for side in (-1, 1):
        for i in range(9):      # tile courses bending away
            y = 44 + i * 52; q.line((vx + side*76, vy-58 + i*13, vx + side*300, y), fill=(188, 190, 188), width=3)
        for i, t in enumerate((.18, .38, .62, .88)):   # columns, nearer ones bigger
            x = vx + side * (76 + t * 190); w = 8 + t * 34; top, bot = vy-58-t*150, vy+54+t*180
            q.rectangle((x-w/2, top, x+w/2, bot), fill=(34, 74, 62))
            q.rectangle((x-w/2, bot-26-t*20, x+w/2, bot), fill=(26, 28, 30))
        q.line((vx+side*76, vy+50, vx+side*300, 470), fill=(120, 112, 100), width=8)   # skirting
    for i, t in enumerate((.08, .26, .48, .74, 1.0)):       # ceiling lights, stretched by the bend
        y = vy - 66 - t * 190; w = 46 + t * 210
        q.polygon([(vx-w*.42, y), (vx+w*.42, y), (vx+w*.52, y+10+t*22), (vx-w*.52, y+10+t*22)], fill=(252, 252, 248))
    for i in range(8): q.line((vx-80+i*23, vy+54, 20+i*68, S), fill=(178, 170, 154), width=3)
    q.rectangle((vx-58, vy-104, vx+58, vy-76), fill=(22, 24, 30))                       # hanging sign
    for i, c in enumerate(((240,180,40),(240,180,40),(60,180,100),(60,120,220))):
        q.ellipse((vx-42+i*24, vy-100, vx-22+i*24, vy-80), fill=c)
    for x, y, s, c in ((196,300,1.15,(52,50,66)),(330,286,.9,(140,58,50)),(262,272,.62,(60,76,70)),(392,330,1.3,(44,48,58)),(120,340,1.4,(96,72,60))):
        q.ellipse((x, y, x+20*s, y+20*s), fill=(214,180,150))
        q.polygon([(x-6*s,y+20*s),(x+26*s,y+20*s),(x+20*s,y+92*s),(x+12*s,y+92*s),(x+10*s,y+58*s),(x+2*s,y+92*s),(x-4*s,y+92*s)], fill=c)
    pic = pic.filter(ImageFilter.GaussianBlur(2.2))
    a = np.asarray(pic, 'f4') / 255
    y, x = np.mgrid[:S, :S]; r = np.hypot(x-S/2, y-S/2) / (S/2)
    a *= (1.06 - .22 * r**2)[..., None]          # darker at the bent edge, like real acrylic
    return {'shiny_convex_mirror': np.clip(a, 0, 1), 'flat_convex_mirror': np.full((128,128,3), (.15,.16,.18), 'f4')}

# A small table, crystal ball, cards, candles, and a sign.
def lathe(m, cx, cd, profile, mat, r, n=24, flip=False, rot=0.):
    secs = [[(cx + math.cos(2 * math.pi * j / n + rot) * rad, cd + math.sin(2 * math.pi * j / n + rot) * rad, h) for rad, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][1], profile[-1][1]
    def v(h): t = (h - lo) / max(hi - lo, 1e-6); return r[1] + (t if flip else 1 - t) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][1]), r[2], v(profile[k][1])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
def ribbon(m, pts, wide, mat, r, across=(1, 0, 0)):
    w = V3(across) * wide / 2
    for p, q in zip(pts, pts[1:]):
        p, q = V3(p), V3(q); a = [p - w, p + w, q + w, q - w]; u = [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]; m.poly(a, mat, u); m.poly(a[::-1], mat, u[::-1])
def soft(m, x0, x1, d0, d1, h0, h1, mat, front, back=None, side=None, r=.035, bulge=.014):
    back = back or front; side = side or front; n = 5; secs = []
    for i in range(n + 1):
        t = i / n; h = h0 + (h1 - h0) * t; q = min(1, math.sin(math.pi * min(max(t, .04), .96)) * 1.9); c = r * (1.25 - .25 * q); b = bulge * q - .010 * (1 - q)
        secs.append([(x0 - b + c, d0 - b, h), (x1 + b - c, d0 - b, h), (x1 + b, d0 - b + c, h), (x1 + b, d1 + b - c, h), (x1 + b - c, d1 + b, h), (x0 - b + c, d1 + b, h), (x0 - b, d1 + b - c, h), (x0 - b, d0 - b + c, h)])
    P = [[s[j] for s in secs] for j in range(8)]; faces = (front, side, side, side, back, side, side, side)
    for j in range(8):
        a, b = P[j], P[(j + 1) % 8]; R = faces[j]
        for i in range(n):
            v0, v1 = R[3] + (R[1] - R[3]) * i / n, R[3] + (R[1] - R[3]) * (i + 1) / n
            m.poly([a[i], b[i], b[i + 1], a[i + 1]], mat, [(R[0], v0), (R[2], v0), (R[2], v1), (R[0], v1)])
    for sec, rev in ((secs[-1], False), (secs[0][::-1], True)):
        m.poly(sec[:4], mat, corners_uv(side)); m.poly([sec[3], sec[4], sec[7], sec[0]], mat, corners_uv(side)); m.poly(sec[4:], mat, corners_uv(side))
def tilt(m, first, cd, ch, a):
    # rotate everything added since first around the x axis through (cd, ch); positive tips the top toward -d
    for i in range(first, len(m.p)):
        pts, mat, uv, ns = m.p[i]
        def q(p): d, h = p[1] - cd, p[2] - ch; return V3((p[0], cd + d * math.cos(a) - h * math.sin(a), ch + d * math.sin(a) + h * math.cos(a)))
        m.p[i] = ([q(p) for p in pts], mat, uv, None)
def sway(m, first, cx, cd, a):
    for i in range(first, len(m.p)):
        pts, mat, uv, ns = m.p[i]
        def q(p): x, d = p[0] - cx, p[1] - cd; return V3((cx + x * math.cos(a) - d * math.sin(a), cd + x * math.sin(a) + d * math.cos(a), p[2]))
        m.p[i] = ([q(p) for p in pts], mat, uv, None)
def dome(m, cx, cd, profile, mat, r, n=22):
    # profile: (radius x, radius d, height), bottom to top
    secs = [[(cx + math.cos(2 * math.pi * j / n) * a, cd + math.sin(2 * math.pi * j / n) * b, h) for a, b, h in profile] for j in range(n + 1)]
    lo, hi = profile[0][2], profile[-1][2]
    def v(h): return r[1] + (1 - (h - lo) / max(hi - lo, 1e-6)) * (r[3] - r[1])
    loft(m, secs, [(mat, (r[0], v(profile[k + 1][2]), r[2], v(profile[k][2])), None) for k in range(len(profile) - 1)], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)

def build(m):
    lathe(m,0,0,[(.48,.72),(.50,.76)],'soft_fortune_cloth',(0,0,1,1),24)
    dome(m,0,0,[(.48,.48,.08),(.44,.44,.45),(.50,.50,.74)],'soft_fortune_cloth',(0,0,1,1),24)
    lathe(m,0,0,[(.10,.76),(.07,.82),(.10,.86)],'car_dark',(0,0,1,1),16)
    ball(m,(0,0,1.02),(.16,.16,.16),'shiny_crystal_ball',(0,0,1,1),22,16)
    for i in range(7):
        a=(i-3)*.35; slab(m,(-.05+math.sin(a)*.28,-.28+abs(i-3)*.025,.775),(.10,.02,0),(0,.15,.004),(0,0,.005),'flat_tarot_cards',r=((i%3)/3,0,(i%3+1)/3,1))
    for x in (-.38,.38):
        lathe(m,x,.18,[(.035,.76),(.04,.92)],'soft_candle',(0,0,1,1),12); ball(m,(x,.18,.98),(.018,.018,.045),'glow_candle_flame',(0,0,1,1),10,8)
    for sd in (-1,1):
        slab(m,(-.20,sd*.72-.18,.46),(.40,0,0),(0,.36,0),(0,0,-.04),'soft_fortune_chair',r=(0,0,1,1))
        slab(m,(-.20,sd*.90,.48),(.40,0,0),(0,sd*.04,.48),(0,sd*.035,0),'soft_fortune_chair',r=(0,0,1,1))
        for sx in (-1,1):
            for q in (-1,1): rod(m,(sx*.17,sd*.72+q*.14,.46),(sx*.19,sd*.72+q*.16,0),.011,'wood',7)
    slab(m,(-1.05,-.25,0),(.62,0,0),(0,.05,.72),(0,.018,0),'flat_fortune_sign',r=(0,0,1,1))
def paint():
    cloth=np.full((256,256,3),(.22,.10,.35),'f4'); cloth[::28]=(.75,.62,.25); cloth[:,::28]=(.75,.62,.25); cloth*=(.86+.2*noise(256,256,[(14,1)],4))[...,None]
    pic=Image.new('RGB',(512,256),(35,25,70)); d=ImageDraw.Draw(pic)
    for i in range(3):
        x=i*171; d.rounded_rectangle((x+10,10,x+161,246),16,fill=(240,230,205),outline=(190,160,80),width=6)
        if i==0: d.ellipse((x+45,35,x+126,116),fill=(240,190,60))
        elif i==1: d.pieslice((x+40,30,x+130,130),80,300,fill=(70,80,150))
        else:
            for j in range(12): d.ellipse((x+25+(j*37)%120,30+(j*29)%130,x+35+(j*37)%120,40+(j*29)%130),fill=(70,60,130))
        d.text((x+42,205),('THE SUN','THE MOON','THE STARS')[i],font=font(22),fill=(50,40,80))
    sign=Image.new('RGB',(256,256),(35,20,60)); e=ImageDraw.Draw(sign)
    e.text((28,28),'FORTUNES',font=font(42),fill=(240,205,120)); e.text((48,92),'PALMS',font=font(38),fill=(240,205,120)); e.text((48,150),'CARDS',font=font(38),fill=(240,205,120)); e.ellipse((98,200,158,240),fill=(180,190,235))
    return {'soft_fortune_cloth':cloth,'flat_tarot_cards':pic,'flat_fortune_sign':sign,'shiny_crystal_ball':np.full((128,128,3),(.62,.70,.92),'f4'),'soft_candle':np.full((128,128,3),(.90,.86,.78),'f4'),'glow_candle_flame':np.full((128,128,3),(.98,.72,.25),'f4'),'soft_fortune_chair':np.full((128,128,3),(.35,.12,.22),'f4')}

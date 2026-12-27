# A steel pan on a stand, with a case open beside it.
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
    for a in (0,2.1,4.2): rod(m,(0,0,.62),(.38*math.cos(a),.38*math.sin(a),0),.011,'brushed',8)
    rod(m,(0,0,.50),(0,0,.82),.015,'brushed',8)
    lathe(m,0,0,[(.05,.76),(.28,.82),(.40,.90),(.42,.96),(.40,.99)],'shiny_steel_pan',(0,0,1,1),28)
    lathe(m,0,0,[(.40,.99),(.25,.94),(.05,.92)],'shiny_steel_notes',(0,0,1,1),28)
    for s in (-1,1): rod(m,(s*.12,-.08,1.01),(s*.30,-.30,1.05),.006,'wood',7); ball(m,(s*.12,-.08,1.01),(.022,.022,.018),'car_dark',(0,0,1,1),10,8)
    soft(m,.55,.95,-.35,-.02,.02,.14,'soft_pan_case',(0,0,1,1),(0,0,1,1),(0,0,1,1),.06,.01)
    for i in range(6):
        a=i*2.2; slab(m,(.75+.07*math.cos(a)-.07,-.18+.06*math.sin(a),.14+.006*i),(.14,.02,0),(0,.06,0),(0,0,.004),'soft_pan_bills',r=(0,0,1,1))
def paint():
    pic=Image.new('RGB',(256,256),(180,188,196)); d=ImageDraw.Draw(pic)
    for i in range(12):
        a=i*30; d.ellipse((128+82*np.cos(np.radians(a))-28,128+82*np.sin(np.radians(a))-20,128+82*np.cos(np.radians(a))+28,128+82*np.sin(np.radians(a))+20),fill=(205,212,220),outline=(110,118,128),width=3)
    d.ellipse((88,88,168,168),fill=(195,202,210),outline=(110,118,128),width=3)
    pan=np.full((128,128,3),(.62,.66,.70),'f4')*(.84+.24*noise(128,128,[(12,1),(2,.6)],4))[...,None]
    return {'shiny_steel_notes':pic,'shiny_steel_pan':pan,'soft_pan_case':np.full((128,128,3),(.14,.12,.18),'f4'),'soft_pan_bills':np.full((128,128,3),(.58,.66,.54),'f4')}
def hear():
    sr=48000; total=int(20*sr); x=np.zeros(total+2*sr,'f8')
    melody=[659.3,587.3,523.3,587.3,659.3,784,659.3,587.3,523.3,440,523.3,587.3,659.3,587.3,523.3,392,440,523.3,587.3,659.3,880,784,659.3,587.3,523.3,587.3,659.3,523.3]
    t=0.
    for i,f in enumerate(melody):
        dur=.62 if i%4 else .92; tt=np.arange(int(1.4*sr))/sr; y=np.zeros(len(tt))
        for k,a,dec in ((1,1,3.2),(2,.55,5),(3.01,.28,7),(4.2,.16,10),(5.4,.08,14)): y+=a*np.sin(2*np.pi*f*k*tt)*np.exp(-tt*dec)
        y*=np.minimum(1,tt*500)
        for delay,g in ((0,1),(.11,.25),(.24,.12)):
            j=int((t+delay)*sr); x[j:j+len(y)]+=y*g*.30
        if i%4==0:
            tt=np.arange(int(1.2*sr))/sr; y=np.sin(2*np.pi*f/2*tt)*np.exp(-tt*3)
            j=int(t*sr); x[j:j+len(y)]+=y*.16
        t+=dur
    x=x[:total]; x/=max(np.abs(x).max(),1e-6); x*=.84
    return {'steel_drum.ogg':np.stack([x,np.roll(x,67)*.97],1).astype('f4')}

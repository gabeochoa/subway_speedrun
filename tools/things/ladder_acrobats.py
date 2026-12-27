# A ladder, mats, clubs, and a speaker.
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
    P = [[s[j] for s in secs] for j in range(6)]; faces = (front, side, side, side, back, side, side, side)
    for j in range(6):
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
    for s in (-1,1):
        rod(m,(s*.28,.18,0),(s*.24,.05,1.85),.018,'brushed',10)
        rod(m,(s*.28,-.45,0),(s*.24,.05,1.85),.018,'brushed',10)
    for i in range(6): rod(m,(-.28+i*.006,.16-i*.016,.28+i*.30),(.28-i*.006,.16-i*.016,.28+i*.30),.013,'brushed',8)
    slab(m,(-1.1,-.75,.035),(2.2,0,0),(0,1.5,0),(0,0,-.035),'soft_acrobat_mat',r=(0,0,1,1))
    for i in range(5):
        a=i*.8; rod(m,(-.85+i*.12,-.65,.06),(-.75+i*.14,-.38,.08),.018,'flat_juggling_clubs',10,r2=.045,rr=(i/5,0,(i+1)/5,1))
    soft(m,.75,1.15,.35,.62,.02,.48,'flat_acrobat_speaker',(0,0,1,1),(0,0,1,1),(0,0,1,1),.025,.004)
    lathe(m,.55,-.75,[(.16,.02),(.18,.26)],'flat_acrobat_speaker',(.7,.7,1,1),16)
def paint():
    mat=np.full((256,256,3),(.10,.22,.55),'f4'); mat[::64]=(.85,.82,.75); mat[:,::64]=(.85,.82,.75); mat*=(.86+.2*noise(256,256,[(16,1)],3))[...,None]
    clubs=np.zeros((128,256,3),'f4')
    for i,c in enumerate(((.8,.12,.16),(.95,.75,.12),(.12,.6,.3),(.15,.35,.85),(.9,.45,.65))): clubs[:,i*51:(i+1)*51+5]=c
    sp=Image.new('RGB',(128,128),(28,28,34)); d=ImageDraw.Draw(sp); d.ellipse((18,35,110,120),fill=(14,14,18),outline=(130,132,140),width=5)
    return {'soft_acrobat_mat':mat,'flat_juggling_clubs':clubs,'flat_acrobat_speaker':sp}

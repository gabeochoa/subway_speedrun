# A clear box of candy strapped on, and a backpack of refills.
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

FLOOR=False
def build(m):
    # a clear tub about 36 by 24 cm, held against the stomach, candy in rows under a lid, school backpack behind
    soft(m,-.175,.175,-.36,-.15,-.54,-.38,'flat_candy_box',(0,0,1,1),(0,0,1,1),(.6,0,1,1),.012,.002)
    m.box(-.18,.18,-.365,-.145,-.385,-.365,'flat_candy_rows',r=(0,0,1,1))
    for i in range(4):
        for j in range(2): m.box(-.155+i*.085,-.095+i*.085,-.33+j*.09,-.27+j*.09,-.37,-.33,'flat_candy_rows',scale=.07)
    soft(m,-.13,.13,.04,.15,-.42,-.08,'soft_candy_pack',(0,0,1,1),(0,0,1,1),(0,0,1,1),.06,.018)
    for s in (-1,1): ribbon(m,[(s*.04,-.06,.18),(s*.12,-.16,-.08),(s*.165,-.18,-.36)],.025,'car_dark',(0,0,1,1))
def paint():
    pic=Image.new('RGB',(256,256),(196,214,220)); d=ImageDraw.Draw(pic)
    cols=[(198,42,52),(42,86,178),(232,178,36),(48,150,78),(146,62,160),(226,104,34)]
    for i in range(6):
        for j in range(4):
            d.rounded_rectangle((10+i*41,14+j*60,46+i*41,68+j*60),5,fill=cols[(i+j)%6])
            d.rectangle((14+i*41,22+j*60,42+i*41,34+j*60),fill=(246,242,230)); d.text((19+i*41,42+j*60),'$2',font=font(17),fill=(255,250,240))
    pic=pic.filter(ImageFilter.GaussianBlur(1.2))   # through scuffed clear plastic
    rows=Image.new('RGB',(128,128),(198,42,52)); f=ImageDraw.Draw(rows)
    for i,c in enumerate(cols): f.rectangle((i*22,0,i*22+22,128),fill=c)
    pack=np.full((128,128,3),(.13,.16,.34),'f4')*(.85+.25*noise(128,128,[(16,1),(3,.5)],9))[...,None]
    return {'flat_candy_box':pic,'flat_candy_rows':rows,'soft_candy_pack':pack}

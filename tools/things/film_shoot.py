# Lights, C-stands, an apple box, cones, and cases.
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

def light(m,x,d,a):
    for q in (0,2.1,4.2): rod(m,(x,d,1.0),(x+.45*math.cos(q),d+.45*math.sin(q),0),.012,'brushed',8)
    rod(m,(x,d,.8),(x,d,2.05),.016,'brushed',8)
    soft(m,x-.28,x+.28,d-.08,d+.08,1.92,2.32,'glow_film_light',(0,0,1,1),(0,0,1,1),(0,0,1,1),.02,.004)
    for s in (-1,1): slab(m,(x+s*.28,d-.08,1.92),(.02*s,-.22,0),(0,0,.40),(.01,0,0),'car_dark',r=(0,0,1,1))
def build(m):
    light(m,-1.4,.4,0); light(m,1.5,.6,0)
    for x in (-2.2,-1.1,1.1,2.2):
        lathe(m,x,-.9,[(.18,.02),(.19,.05),(.06,.18),(.035,.52)],'flat_film_cone',(0,0,1,1),16)
    soft(m,-.8,-.2,.55,.90,.02,.32,'soft_film_case',(0,0,1,1),(0,0,1,1),(0,0,1,1),.025,.004)
    soft(m,.35,.85,.60,.92,.02,.24,'wood',(0,0,1,1),(0,0,1,1),(0,0,1,1),.015,.003)
    ribbon(m,[(-1.4,.4,1.9),(-.6,.7,.05),(.3,.8,.02),(1.5,.6,1.9)],.025,'car_dark',(0,0,1,1))
    slab(m,(-.45,-1.05,0),(.9,0,0),(0,.05,.55),(0,.02,0),'flat_film_sign',r=(0,0,1,1))
def paint():
    sign=Image.new('RGB',(256,128),(245,243,238)); d=ImageDraw.Draw(sign); d.text((38,18),'FILMING',font=font(48),fill=(25,25,40)); d.text((30,78),'PLEASE KEEP MOVING',font=font(20),fill=(190,40,40))
    cone=np.full((128,128,3),(.85,.32,.08),'f4'); cone[45:75]=(.92,.90,.86)
    return {'flat_film_sign':sign,'flat_film_cone':cone,'glow_film_light':np.full((128,128,3),(1.,.97,.88),'f4'),'soft_film_case':np.full((128,128,3),(.15,.15,.18),'f4')}

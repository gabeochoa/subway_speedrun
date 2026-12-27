# A camera on a tripod, a light, and a microphone.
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
    for a in (0,2.1,4.2): rod(m,(0,0,1.05),(.42*math.cos(a),.42*math.sin(a),0),.012,'car_dark',8)
    rod(m,(0,0,.85),(0,0,1.28),.018,'car_dark',8)
    soft(m,-.14,.14,-.10,.28,1.28,1.52,'flat_tv_camera',(0,0,1,1),(0,0,1,1),(0,0,1,1),.02,.004)
    lathe(m,0,-.18,[(.075,1.31),(.085,1.40),(.075,1.49)],'car_dark',(0,0,1,1),16)
    # lens pointing -d
    rod(m,(0,-.10,1.40),(0,-.30,1.40),.075,'car_dark',16,r2=.085); ball(m,(0,-.31,1.40),(.07,.015,.07),'shiny_lens',(0,0,1,1),16,12)
    m.box(-.05,.05,.02,.18,1.56,1.66,'glow_camera_light',scale=.1)
    ribbon(m,[(0,.20,1.30),(.35,.45,.60),(.20,.70,.03),(-.25,.55,.02)],.018,'car_dark',(0,0,1,1))
    soft(m,.45,.78,.35,.62,.02,.30,'soft_camera_case',(0,0,1,1),(0,0,1,1),(0,0,1,1),.025,.004)
def mic(m):
    rod(m,(.25,-.20,-.15),(.10,-.42,.12),.011,'car_dark',8); ball(m,(.08,-.45,.16),(.055,.07,.055),'soft_mic_foam',(0,0,1,1),12,10)
    m.box(.03,.13,-.48,-.42,.02,.10,'flat_mic_flag',scale=.08)
PIECES={'interview_mic':mic}
def paint():
    pic=Image.new('RGB',(128,128),(35,35,42)); d=ImageDraw.Draw(pic); d.rectangle((10,45,118,85),fill=(18,18,24)); d.text((28,52),'NEWS',font=font(28),fill=(240,240,240))
    flag=Image.new('RGB',(128,128),(190,30,40)); e=ImageDraw.Draw(flag); e.text((18,42),'42',font=font(56),fill=(255,250,240))
    return {'flat_tv_camera':pic,'flat_mic_flag':flag,'glow_camera_light':np.full((128,128,3),(.95,.92,.82),'f4'),'shiny_lens':np.full((128,128,3),(.08,.14,.28),'f4'),'soft_camera_case':np.full((128,128,3),(.14,.14,.17),'f4'),'soft_mic_foam':np.full((128,128,3),(.10,.10,.12),'f4')}

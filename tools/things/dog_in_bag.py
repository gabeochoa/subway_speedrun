# A small dog in a tote bag, head out and looking around, because the rule is that dogs ride in bags.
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

import json, struct
def cartographer(m, name, mat, scale=1.0, lift=0.):
    import os
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'cartographer')
    g = json.load(open(os.path.join(here, name + '.gltf'))); raw = open(os.path.join(here, g['buffers'][0]['uri']), 'rb').read()
    def read(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        kind = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[a['componentType']]; at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        vals = struct.unpack_from(f"<{a['count'] * n}{kind}", raw, at)
        return [vals[k:k + n] for k in range(0, len(vals), n)] if n > 1 else list(vals)
    for mesh in g['meshes']:
        for prim in mesh['primitives']:
            pos, uv, idx = read(prim['attributes']['POSITION']), read(prim['attributes']['TEXCOORD_0']), read(prim['indices'])
            for k in range(0, len(idx), 3):
                tri = idx[k:k + 3][::-1]      # z to -d turns the model inside out, so turn each triangle back
                m.poly([(pos[i][0] * scale, -pos[i][2] * scale, pos[i][1] * scale + lift) for i in tri], mat, [uv[i] for i in tri])
FLOOR = False
def build(m):
    # Gabe's Boston terrier from Cartographer, standing in a market tote with its head out
    soft(m, -.14, .14, -.27, .27, -.62, -.28, 'soft_dog_bag', (0, 0, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1), .035, .02)
    for s in (-1, 1):
        for d in (-.16, .16): rod(m, (s * .145, d, -.29), (s * .025, d * .5, -.05), .008, 'car_dark', 7)
        rod(m, (s * .025, -.08, -.05), (s * .010, 0, -.005), .008, 'car_dark', 7); rod(m, (s * .025, .08, -.05), (s * .010, 0, -.005), .008, 'car_dark', 7)
    cartographer(m, 'boston_terrier', 'soft_dog', .92, -.46)
def paint():
    import os
    here = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models', 'cartographer')
    bag = np.full((256, 256, 3), (.72, .68, .60), 'f4') * (.88 + .18 * noise(256, 256, [(12, 1), (3, .6)], 5))[..., None]
    pic = Image.fromarray((np.clip(bag, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(pic)
    d.rectangle((0, 210, 256, 256), fill=(52, 58, 74)); d.text((58, 120), 'MARKET', font=font(34), fill=(52, 58, 74))
    return {'soft_dog_bag': pic, 'soft_dog': Image.open(os.path.join(here, 'valley_palette.png')).convert('RGB').resize((512, 512), Image.NEAREST)}

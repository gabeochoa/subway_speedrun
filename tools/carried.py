# What people carry, and what they drop on the tracks.  The front of whatever they carry looks toward -d, like whoever has it.
#   blender -b --python tools/carried.py -- OUT_DIR
# Things on the back hang from a point between the shoulder blades, and things in the hand from the hand.  src/carried.h hands them out.
import math, os, sys; import numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = sys.argv[sys.argv.index('--') + 1]; sys.argv = [*sys.argv[:sys.argv.index('--') + 1], OUT_DIR, 'none of them']
from props import *
S = (512, 512); CLOTH = {'panel': reg(0, 0, 256, 300, S), 'side': reg(256, 0, 120, 300, S), 'pocket': reg(0, 300, 256, 180, S), 'strap': reg(400, 0, 40, 400, S), 'plain': reg(260, 320, 100, 100, S)}
PICTURE = {'thanks': reg(0, 0, 256, 300, S), 'plastic': reg(260, 4, 60, 60, S), 'paper': reg(0, 304, 200, 200, S), 'kraft': reg(210, 310, 80, 80, S), 'leather': reg(330, 4, 150, 150, S), 'tote': reg(300, 200, 200, 230, S)}
def soft(m, x0, x1, d0, d1, h0, h1, mat, front, back, side, r=.045, bulge=.02):
    """A bag: a box with its corners rounded off, a little fuller in the middle."""
    n = 5; secs = []
    for i in range(n + 1):
        t = i / n; h = h0 + (h1 - h0) * t; q = min(1, math.sin(math.pi * min(max(t, .04), .96)) * 1.9); c = r * (1.25 - .25 * q); b = bulge * q - .014 * (1 - q)
        secs.append([(x0 - b + c, d0 - b, h), (x1 + b - c, d0 - b, h), (x1 + b, d0 - b + c, h), (x1 + b, d1 + b - c, h), (x1 + b - c, d1 + b, h), (x0 - b + c, d1 + b, h), (x0 - b, d1 + b - c, h), (x0 - b, d0 - b + c, h)])
    # sweep round the bag, so that each picture stands upright
    P = [[s[j] for s in secs] for j in range(8)]; faces = (front, side, side, side, back, side, side, side)
    for j in range(8):
        a, b = P[j], P[(j + 1) % 8]; R = faces[j]; along = (R[2] - R[0]) if j in (0, 4) else (R[2] - R[0]) * (.2 if j % 2 else .9)
        for i in range(n):
            q = [a[i], b[i], b[i + 1], a[i + 1]]; v0, v1 = R[3] + (R[1] - R[3]) * i / n, R[3] + (R[1] - R[3]) * (i + 1) / n
            m.poly(q, mat, [(R[0], v0), (R[0] + along, v0), (R[0] + along, v1), (R[0], v1)])
    m.poly(secs[-1][:4] , mat, corners_uv(side)); m.poly([secs[-1][3], secs[-1][4], secs[-1][7], secs[-1][0]], mat, corners_uv(side)); m.poly(secs[-1][4:], mat, corners_uv(side)); lo = secs[0][::-1]; m.poly(lo[:4], mat, corners_uv(side)); m.poly([lo[3], lo[4], lo[7], lo[0]], mat, corners_uv(side)); m.poly(lo[4:], mat, corners_uv(side))
def ribbon(m, pts, wide, mat, r, across=(1, 0, 0)):
    """A strap through these points, seen from both sides."""
    w = V3(across) * wide / 2
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        p, q = V3(p), V3(q); a = [p - w, p + w, q + w, q - w]; u = [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]; m.poly(a, mat, u); m.poly(a[::-1], mat, u[::-1])
def backpack():
    m = Mesh(); C = CLOTH; soft(m, -.155, .155, .005, .165, -.31, .165, 'cloth', C['plain'], C['panel'], C['side']); soft(m, -.125, .125, .175, .225, -.29, -.06, 'cloth', C['plain'], C['pocket'], C['side'], .03, .012)
    for s in (-1, 1): ribbon(m, [(s * .085, .02, .12), (s * .095, -.03, .215), (s * .105, -.11, .225), (s * .115, -.165, .165)], .055, 'cloth', C['strap']); ribbon(m, [(s * .12, .02, -.24), (s * .165, -.05, -.17)], .03, 'cloth', C['strap'], (0, .3, 1))
    ribbon(m, [(-.035, .06, .165), (-.03, .06, .205), (.03, .06, .205), (.035, .06, .165)], .02, 'cloth', C['strap'], (0, 1, 0)); return m
def messenger():
    m = Mesh(); C = CLOTH; soft(m, -.33, .03, .03, .125, -.56, -.27, 'cloth', C['plain'], C['pocket'], C['side'], .03, .012); ribbon(m, [(-.27, .05, -.28), (-.10, .022, -.06), (.06, .018, .12), (.125, -.03, .215), (.14, -.12, .20)], .045, 'cloth', C['strap'], (.75, 0, -.66)); return m
def handles(m, half, drop, mat, r, d=.05):
    for s in (-1, 1): ribbon(m, [(0, s * half, -drop), (0, s * half * .35, -.012), (0, -s * half * .35, -.012)][:2] + [(0, 0, 0)], .022, mat, r)
def tote():
    m = Mesh(); P = PICTURE; soft(m, -.045, .045, -.17, .17, -.55, -.20, 'carried', P['tote'], P['tote'], P['tote'], .03, .012); [ribbon(m, [(x, -.11, -.205), (x * .4, -.035, -.01), (x * .4, .035, -.01), (x, .11, -.205)], .024, 'carried', P['leather']) for x in (-.03, .03)]; return m
def thank_you():
    m = Mesh(); P = PICTURE; soft(m, -.075, .075, -.14, .14, -.47, -.15, 'carried', P['plastic'], P['plastic'], P['thanks'], .05, .025); [ribbon(m, [(x, d, -.155), (x * .3, d * .3, -.008)], .05, 'carried', P['plastic'], (0, 1, 0)) for x in (-.03, .03) for d in (-.09, .09)]; return m
def paper_bag():
    m = Mesh(); P = PICTURE; m.box(-.065, .065, -.13, .13, -.46, -.12, 'carried', r=P['kraft'], faces={'x+': P['paper'], 'x-': P['paper']}); [ribbon(m, [(x, -.06, -.12), (x * .4, -.03, -.01), (x * .4, .03, -.01), (x, .06, -.12)], .012, 'carried', P['kraft']) for x in (-.05, .05)]; return m
def phone():
    m = Mesh(); P = {'screen': reg(4, 4, 112, 240, (128, 256)), 'case': reg(118, 100, 8, 60, (128, 256))}; t = math.radians(38); up, out = V3((0, -math.cos(t), math.sin(t))), V3((0, math.sin(t), math.cos(t)))   # its top is further away and higher, and it looks back at the face
    face = [V3((x, 0, 0)) + up * u + out * .022 for x, u in ((.036, -.045), (-.036, -.045), (-.036, .105), (.036, .105))]; back = [p - out * .009 for p in face]
    m.poly(face, 'phone', corners_uv(P['screen'])); m.poly(back[::-1], 'phone', corners_uv(P['case'])); [m.poly([face[i], back[i], back[(i + 1) % 4], face[(i + 1) % 4]], 'phone', corners_uv(P['case'])) for i in range(4)]; return m
def crumpled(wide, long, tall, n, seed):
    """Paper that somebody was done with."""
    m = Mesh(); r = np.random.default_rng(seed); u = corners_uv(CLOTH['plain']); g = [[V3(((i / n - .5 + r.uniform(-.08, .08)) * wide, (j / n - .5 + r.uniform(-.08, .08)) * long, .006 + tall * r.random() ** 1.5)) for i in range(n + 1)] for j in range(n + 1)]
    for j in range(n):
        for i in range(n): q = [g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]]; m.poly(q, 'cloth', u); m.poly(q[::-1], 'cloth', u[::-1])
    return m
def cup():
    m = Mesh(); u = corners_uv(CLOTH['plain']); at = lambda k, d, rad: V3((rad * math.cos(k * math.pi / 4), d, .043 + rad * math.sin(k * math.pi / 4)))   # on its side
    for k in range(8): q = [at(k, -.055, .030), at(k + 1, -.055, .030), at(k + 1, .055, .042), at(k, .055, .042)]; m.poly(q, 'cloth', u); m.poly(q[::-1], 'cloth', u[::-1])
    for a in (0, 2, 4): q = [at(0, -.055, .030), at(a + 1, -.055, .030), at(a + 2, -.055, .030), at(min(a + 3, 7), -.055, .030)]; m.poly(q, 'cloth', u); m.poly(q[::-1], 'cloth', u[::-1])
    return m
for name, make in (('scrap', lambda: crumpled(.13, .11, .05, 3, 3)), ('sheet', lambda: crumpled(.30, .21, .035, 3, 8)), ('cup', cup), ('phone', phone), ('backpack', backpack), ('messenger', messenger), ('tote', tote), ('thank_you', thank_you), ('paper_bag', paper_bag)): write_prop(name, make(), [(-1, 1, -1, 1, -9)])

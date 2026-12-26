# Stands on every bit of floor, looks every way, and says where somebody would see out through a hole in the station, or at a
# wall that no light gets to.  Run by union_sq_light.py once the light is in, or by union_sq.py on its own with --look.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def look_about(lit=None, apart=9, ways=40):
    pts, faces, who = [], [], []
    for n, (r, _) in PIECES.items():
        for k, q in enumerate(r.q): b = len(pts); P, U, W = q[:3]; pts += [P, P + U, P + W] if q[3].endswith('*') else [P, P + U, P + U + W, P + W]; faces.append(tuple(range(b, len(pts)))); who.append((n, k))
    tree = BVHTree.FromPolygons([tuple(p) for p in pts], faces); out, black = {}, {}; eyes = 0; plain = {'dark', 'iron', 'bed', 'sky', 'street_front', 'lamp', 'train', 'screens', 'glass', 'road', 'gap'}
    for (i, j), (s, a, b) in PLAN.where.items():
        if a % apart or b % apart: continue
        zone, h, *_ = PLAN.on[s][a, b]; x, d = (a + .5) * .25, (b + .5) * .25
        if zone.startswith(('train', 'up_')) or not all((a + u, b + v) in PLAN.on[s] for u in (-1, 0, 1) for v in (-1, 0, 1)): continue   # nobody gets their eyes that close to a wall
        eyes += 1
        for t in range(ways):
            for up in (-.7, -.25, .05, .4, .9):
                yaw = (t + (a * 7 + b * 3) % 10 / 10) / ways * 2 * math.pi; v = Vector((math.sin(yaw) * math.cos(up), math.cos(yaw) * math.cos(up), math.sin(up))); o = Vector((x, d, h + 1.5))
                for _ in range(16):   # the backs of things are not drawn, so look on past them
                    at_, normal, f, far = tree.ray_cast(o, v, 260)
                    if at_ is None or normal.dot(v) < 0 or any(q[1].dot(v) < -.05 for q in tree.find_nearest_range(at_, .004)): break
                    o = at_ + v * .002
                here = (zone, round(x / 3), round(d / 3)); eye = (tuple(round(c, 1) for c in uv(x, d)), round(math.degrees(yaw)), up)
                if at_ is None: out.setdefault((zone, round(x / 4), round(d / 4)), []).append(eye); continue
                n, k = who[f]; r = PIECES[n][0]; P, U, W, m = r.q[k][:4]
                if lit is None or n not in lit or m.rstrip('*') in plain: continue
                e = np.array(at_) - P; g = np.array(((U @ U, U @ W), (U @ W, W @ W))); s_, t_ = np.linalg.solve(g, (e @ U, e @ W)); X, Y, w, hh = r.rect[k]; L = lit[n][min(Y + hh - 2, max(Y + 1, int(Y + 1 + t_ * (hh - 2)))), min(X + w - 2, max(X + 1, int(X + 1 + s_ * (w - 2))))].mean()
                if L < .008: q = uv(at_[0], at_[1]); black.setdefault((zone, m.rstrip('*'), round(q[0] / 8) * 8, round(q[1] / 8) * 8), []).append(eye)
    print('looked from', eyes, 'spots'); print('SEES OUT:', sum(map(len, out.values())), 'times'); [print('   ', z[0], len(v), 'from', *v[len(v) // 2]) for z, v in sorted(out.items(), key=lambda t: -len(t[1]))[:40]]
    if lit is not None: print('SEES BLACK:', sum(map(len, black.values())), 'times'); [print('   ', *z, 'x', len(v), 'from', *v[len(v) // 2]) for z, v in sorted(black.items(), key=lambda t: -len(t[1]))[:40]]

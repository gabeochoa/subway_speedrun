# Loose props for the stations, one .room file each.
#   blender -b --python tools/props.py -- OUT_DIR [name ...]
# Coordinates follow tools/rooms.py: x right, d forward, h up, metres, with the origin on the
# floor under the middle of the prop (the escalator says where its own origin is).
#
# These pieces can stand anywhere, so they carry no baked light picture: the picture is 0 by 0
# and there is no light grid, which makes the game light them from the room's grid, the way it
# lights people. What they do carry is a soft shade in the first light-picture slot of every
# corner, baked here in Blender as ambient occlusion with a floor under the prop, and the
# shader multiplies the grid light by it. That is what puts the contact shadow under a trash
# can and the gloom inside a newsstand without nailing either one to a spot.
import os, sys, math, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; ONLY = A[1:]
os.makedirs(OUT, exist_ok=True)
V3 = lambda p: np.array(p, 'f8')

class Mesh:
    """Polygons with a material and a picture on them. Most of a prop is boxes, tubes and lofts."""
    def __init__(self): self.p = []
    def poly(self, pts, m, uv, normals=None):
        pts = [V3(q) for q in pts]
        if len(pts) < 3 or np.linalg.norm(np.cross(pts[1] - pts[0], pts[2] - pts[0])) < 1e-9 and (len(pts) < 4 or np.linalg.norm(np.cross(pts[2] - pts[0], pts[3] - pts[0])) < 1e-9): return
        self.p.append((pts, m, [tuple(q) for q in uv], normals))
    def quad(self, P, U, W, m, uv):
        P, U, W = V3(P), V3(U), V3(W); a, b, c = [np.array(q, 'f8') for q in uv]
        self.poly([P, P + U, P + U + W, P + W], m, [a, a + b, a + b + c, a + c])
    # The three ways a flat face can look. A region is (left, top, right, bottom) of a picture,
    # and the picture reads the right way round from the side the face looks toward.
    def front(self, d, x0, x1, h0, h1, m, r, face=-1):
        xs = (x0, x1) if face < 0 else (x1, x0)
        self.poly([(xs[0], d, h0), (xs[1], d, h0), (xs[1], d, h1), (xs[0], d, h1)], m, corners_uv(r))
    def side(self, x, d0, d1, h0, h1, m, r, face=1):
        ds = (d0, d1) if face > 0 else (d1, d0)
        self.poly([(x, ds[0], h0), (x, ds[1], h0), (x, ds[1], h1), (x, ds[0], h1)], m, corners_uv(r))
    def top(self, h, x0, x1, d0, d1, m, r, face=1):
        pts = [(x0, d0, h), (x1, d0, h), (x1, d1, h), (x0, d1, h)]
        self.poly(pts if face > 0 else pts[::-1], m, corners_uv(r) if face > 0 else corners_uv(r)[::-1])
    def box(self, x0, x1, d0, d1, h0, h1, m, r=None, skip='', faces=None, scale=1.0):
        faces = faces or {}
        dims = {'x+': (d1 - d0, h1 - h0), 'x-': (d1 - d0, h1 - h0), 'd+': (x1 - x0, h1 - h0), 'd-': (x1 - x0, h1 - h0), 'h+': (x1 - x0, d1 - d0), 'h-': (x1 - x0, d1 - d0)}
        def reg(k):
            if k in faces: return faces[k]
            if r is not None: return r
            w, h = dims[k]; o = (x0 * .37 + d0 * .23 + h0 * .11) % 1
            return (o, 0, o + w / scale, h / scale)
        if 'd-' not in skip: self.front(d0, x0, x1, h0, h1, m, reg('d-'), -1)
        if 'd+' not in skip: self.front(d1, x0, x1, h0, h1, m, reg('d+'), 1)
        if 'x-' not in skip: self.side(x0, d0, d1, h0, h1, m, reg('x-'), -1)
        if 'x+' not in skip: self.side(x1, d0, d1, h0, h1, m, reg('x+'), 1)
        if 'h+' not in skip: self.top(h1, x0, x1, d0, d1, m, reg('h+'), 1)
        if 'h-' not in skip: self.top(h0, x0, x1, d0, d1, m, reg('h-'), -1)
    def capped(self, ring, m, r, up=True, centre=None):
        ring = [V3(q) for q in ring]; c = V3(centre) if centre is not None else sum(ring) / len(ring)
        lo, hi = np.min(ring, 0), np.max(ring, 0)
        def uv(q):
            ax = [i for i in range(3) if hi[i] - lo[i] > 1e-6][:2]
            return (r[0] + (q[ax[0]] - lo[ax[0]]) / max(hi[ax[0]] - lo[ax[0]], 1e-6) * (r[2] - r[0]),
                    r[1] + (1 - (q[ax[1]] - lo[ax[1]]) / max(hi[ax[1]] - lo[ax[1]], 1e-6)) * (r[3] - r[1])) if len(ax) > 1 else (r[0], r[1])
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            self.poly([c, a, b] if up else [c, b, a], m, [uv(c), uv(a), uv(b)] if up else [uv(c), uv(b), uv(a)])

def corners_uv(r): return [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]
def reg(x, y, w, h, sheet=(1024, 1024)): return (x / sheet[0], y / sheet[1], (x + w) / sheet[0], (y + h) / sheet[1])
def rows(sheet_h=1024, **kw): return {k: (0, a / sheet_h, 1, b / sheet_h) for k, (a, b) in kw.items()}
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def normal_of(pts):
    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    if np.linalg.norm(n) < 1e-12 and len(pts) > 3: n = np.cross(pts[2] - pts[0], pts[3] - pts[0])
    return n / max(np.linalg.norm(n), 1e-12)

def loft(m, sections, edges, us, caps=None, closed=True, away=True, smooth=False):
    """A shape swept through a list of cross-sections. Edges name a material, a row of its
    picture and how many metres that row covers, so panel seams stay the same size all along.
    Shading is smooth along the sweep and hard across it, which is how the real metalwork is."""
    S = [[V3(q) for q in s] for s in sections]; n = len(S[0]); E = len(edges) if closed else n - 1
    quads = {}
    for i in range(len(S) - 1):
        for j in range(E):
            k = (j + 1) % n; pts = [S[i][j], S[i + 1][j], S[i + 1][k], S[i][k]]
            mat, r, tile = edges[j]
            u0, u1 = (r[0] + us[i] / tile * (r[2] - r[0]), r[0] + us[i + 1] / tile * (r[2] - r[0])) if tile else (r[0] + us[i] * (r[2] - r[0]), r[0] + us[i + 1] * (r[2] - r[0]))
            uv = [(u0, r[3]), (u1, r[3]), (u1, r[1]), (u0, r[1])]
            if away:
                c = (sum(S[i]) + sum(S[i + 1])) / (2 * n)
                if np.dot(normal_of(pts), sum(pts) / 4 - c) < 0: pts, uv = pts[::-1], uv[::-1]
            quads[i, j] = (pts, mat, uv, normal_of(pts))
    for (i, j), (pts, mat, uv, fn) in quads.items():
        normals = []
        for q in pts:
            ns = [quads[a, b][3] for a in (i - 1, i, i + 1) for b in ((j - 1, j, j + 1) if smooth else (j,)) if (a, b) in quads and any(np.linalg.norm(q - x) < 1e-9 for x in quads[a, b][0])]
            v = sum(ns) if ns else fn; normals.append(v / max(np.linalg.norm(v), 1e-12))
        m.poly(pts, mat, uv, normals)
    if caps:
        for s, up in ((S[0], False), (S[-1], True)):
            mat, r = caps
            # a fan round the middle, turned so it looks out of the end
            c = sum(s) / len(s); other = S[1] if up is False else S[-2]; out = c - sum(other) / len(other)
            lo, hi = np.min(s, 0), np.max(s, 0)
            for j in range(n if closed else n - 1):
                a, b = s[j], s[(j + 1) % n]; pts = [c, a, b]
                if np.dot(normal_of(pts), out) < 0: pts = [c, b, a]
                def uv(q):
                    ax = sorted(range(3), key=lambda i: -(hi[i] - lo[i]))[:2]
                    return (r[0] + (q[ax[0]] - lo[ax[0]]) / max(hi[ax[0]] - lo[ax[0]], 1e-6) * (r[2] - r[0]), r[1] + (1 - (q[ax[1]] - lo[ax[1]]) / max(hi[ax[1]] - lo[ax[1]], 1e-6)) * (r[3] - r[1]))
                m.poly(pts, mat, [uv(q) for q in pts])

def ring(c, r, n, axis='h', phase=0., squash=1.0):
    c = V3(c); out = []
    for i in range(n):
        a = phase + 2 * math.pi * i / n; u, v = math.cos(a) * r, math.sin(a) * r * squash
        out.append(c + V3((u, v, 0) if axis == 'h' else (u, 0, v) if axis == 'd' else (0, u, v)))
    return out
def tube(m, c, axis, r, ln, mat, n=12, rr=None, r2=None, cap=None, tile=None, phase=0.):
    rr = rr or (0, 0, 1, 1); e = V3((1, 0, 0) if axis == 'x' else (0, 1, 0) if axis == 'd' else (0, 0, 1))
    secs = [ring(c, r, n, axis, phase), ring(V3(c) + e * ln, r if r2 is None else r2, n, axis, phase)]
    # the picture wraps once round the tube unless a tile length says otherwise
    edges = [(mat, (rr[0] + j / n * (rr[2] - rr[0]), rr[1], rr[0] + (j + 1) / n * (rr[2] - rr[0]), rr[3]), None) for j in range(n)]
    # loft() reads u along the sweep, so turn the job round: sweep the ring, not the length
    S = [[secs[0][j], secs[1][j]] for j in range(n)] + [[secs[0][0], secs[1][0]]]
    loft(m, S, [(mat, rr, tile)], [j / n for j in range(n + 1)] if not tile else [j / n * tile for j in range(n + 1)], closed=False)
    if cap:
        m.capped(secs[1], cap[0], cap[1], True); m.capped(secs[0], cap[0], cap[1], False)
def rod(m, p, q, r, mat, n=8, rr=None, r2=None):
    p, q = V3(p), V3(q); a = (q - p) / np.linalg.norm(q - p)
    e = np.cross(a, V3((0, 0, 1)) if abs(a[2]) < .9 else V3((1, 0, 0))); e /= np.linalg.norm(e); f = np.cross(a, e)
    rings = []
    for c, rad in ((p, r), (q, r if r2 is None else r2)):
        rings.append([c + e * math.cos(2 * math.pi * i / n) * rad + f * math.sin(2 * math.pi * i / n) * rad for i in range(n)])
    S = [[rings[0][j], rings[1][j]] for j in range(n)] + [[rings[0][0], rings[1][0]]]
    loft(m, S, [(mat, rr or (0, 0, 1, 1), None)], [j / n for j in range(n + 1)], closed=False)
    return rings
def ball(m, c, radii, mat, rr=(0, 0, 1, 1), n=14, k=9, squash_top=1.0, wobble=0., seed=0, flat=0.):
    """A squashed ball with a little wobble in it: trash bags, a rat's body, anything soft."""
    rng = np.random.default_rng(seed); ph = rng.random(4) * 6.28; c = V3(c); secs = []; us = []
    for i in range(k + 1):
        t = i / k; a = -math.pi / 2 + math.pi * t
        rad = max(math.cos(a), .001); h = math.sin(a) * radii[2]
        if flat and h < -flat * radii[2]: h = -flat * radii[2] + (h + flat * radii[2]) * .18
        sec = []
        for j in range(n):
            b = 2 * math.pi * j / n
            w = 1 + wobble * (math.sin(3 * b + ph[0] + 2 * t) * .6 + math.sin(5 * b - ph[1]) * .3 + math.sin(2 * b + 5 * t + ph[2]) * .5) * math.sin(math.pi * t)
            sec.append(c + V3((math.cos(b) * radii[0] * rad * w, math.sin(b) * radii[1] * rad * w, h * (squash_top if h > 0 else 1))))
        secs.append(sec); us.append(t)
    # sweep round the ball so the picture wraps it once
    S = [[secs[i][j] for i in range(k + 1)] for j in range(n)] + [[secs[i][0] for i in range(k + 1)]]
    edges = [(mat, (rr[0], rr[1] + (1 - (i + 1) / k) * (rr[3] - rr[1]), rr[2], rr[1] + (1 - i / k) * (rr[3] - rr[1])), None) for i in range(k)]
    loft(m, S, edges, [j / n for j in range(n + 1)], closed=False, smooth=True)

def slab(m, P, U, W, T, mat, r=None, faces=None, skip=''):
    """A box that is not square to the room: P is a corner, U across, W up it, T through it."""
    P, U, W, T = [V3(q) for q in (P, U, W, T)]; faces = faces or {}; r = r or (0, 0, 1, 1)
    quads = {'f': [P, P + U, P + U + W, P + W], 'b': [P + T + U, P + T, P + T + W, P + T + U + W],
             'l': [P, P + W, P + W + T, P + T], 'r': [P + U, P + U + T, P + U + W + T, P + U + W],
             't': [P + W, P + U + W, P + U + W + T, P + W + T], 'u': [P, P + T, P + U + T, P + U]}
    for k, pts in quads.items():
        if k not in skip:
            mat_k, r_k = faces[k] if k in faces and isinstance(faces[k], tuple) and isinstance(faces[k][0], str) else (mat, faces.get(k, r))
            m.poly(pts, mat_k, corners_uv(r_k))
def disc(m, c, r, mat, rr, n=16, up=True):
    m.capped(ring(c, r, n), mat, rr, up)

# ---- baking the shade, and writing the file the game reads
def shade_of(ao): return float(np.clip(.44 + .62 * max(ao, 0) ** .65, .44, 1.0))   # the grid already knows which way a face looks
def bake_ao(name, mesh, floors):
    sc = start(96); sc.cycles.samples = 96; sc.world.light_settings.use_ambient_occlusion = True; sc.world.light_settings.distance = .95
    sc.render.bake.margin = 2
    cols, cell = 64, 16; W = cols * cell; H = max(cell, math.ceil(len(mesh.p) / cols) * cell)
    img = bpy.data.images.new(name, W, H, float_buffer=True, alpha=False)
    mat = bpy.data.materials.new('ao'); mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img; mat.node_tree.nodes.active = node; node.select = True
    verts, faces, uvs = [], [], []
    for i, (pts, *_ ) in enumerate(mesh.p):
        b = len(verts); verts += [tuple(q) for q in pts]; faces.append(tuple(b + j for j in range(len(pts))))
        x, y = (i % cols) * cell, (i // cols) * cell; lo, hi = 2, cell - 2
        shape = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)] if len(pts) == 4 else [(lo, lo), (hi, lo), (lo, hi), (hi, hi), (cell / 2, cell / 2)]
        uvs += [((x + a) / W, (y + c) / H) for a, c in shape[:len(pts)]]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat)
    layer = me.uv_layers.new(name='ao'); layer.data.foreach_set('uv', np.array([uvs[i] for f in faces for i in f], 'f4').ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for j, (x0, x1, d0, d1, h) in enumerate(floors):
        fm = bpy.data.meshes.new('floor'); fm.from_pydata([(x0, d0, h), (x1, d0, h), (x1, d1, h), (x0, d1, h)], [], [(0, 1, 2, 3)])
        fo = bpy.data.objects.new(f'floor{j}', fm); sc.collection.objects.link(fo)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', uv_layer='ao')
    px = np.array(img.pixels[:], 'f4').reshape(H, W, -1)[..., 0]
    out = []
    for i, (pts, *_ ) in enumerate(mesh.p):
        x, y = (i % cols) * cell, (i // cols) * cell; lo, hi = 2, cell - 2
        shape = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)] if len(pts) == 4 else [(lo, lo), (hi, lo), (lo, hi), (hi, hi), (cell / 2, cell / 2)]
        c = np.mean(shape[:len(pts)], 0); vals = []
        for q in shape[:len(pts)]:
            a, b = np.array(q) * .78 + c * .22                      # just inside the corner, off the bake margin
            vals.append(float(px[max(0, int(y + b) - 1):int(y + b) + 2, max(0, int(x + a) - 1):int(x + a) + 2].mean()))
        out.append(vals)
    return out

def write_prop(name, mesh, floors=None, floor_h=0.):
    pts = np.array([q for p, *_ in mesh.p for q in p])
    if floors is None: floors = [(pts[:, 0].min() - 2.5, pts[:, 0].max() + 2.5, pts[:, 1].min() - 2.5, pts[:, 1].max() + 2.5, floor_h)]
    mats = sorted({p[1] for p in mesh.p})
    if any(len(m.encode()) > 32 for m in mats): raise SystemExit(f"a material name does not fit in 32 bytes: {[m for m in mats if len(m.encode()) > 32]}")
    ao = bake_ao(name, mesh, floors); tris = 0
    with open(f'{OUT}/{name}.room', 'wb') as f:
        f.write(struct.pack('<4I6f3I', 0x324D4F52, len(mats), 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0))   # no light picture, no grid
        for m in mats:
            ids = [i for i, p in enumerate(mesh.p) if p[1] == m]; verts = []; order = []
            for i in ids:
                q, _, uv, normals = mesh.p[i]; b = len(verts)
                fn = normal_of(q)
                for j, p in enumerate(q): verts.append((p, normals[j] if normals else fn, uv[j], shade_of(ao[i][j])))
                for j in range(1, len(q) - 1): order += [b, b + j, b + j + 1]; tris += 1
            v = np.zeros(len(verts), dtype=[('p', '<f4', 3), ('n', 'i1', 4), ('u', '<f4', 2), ('l', '<u2', 2)])
            v['p'] = ENG(np.array([q[0] for q in verts])); v['n'][..., :3] = np.round(ENG(np.array([q[1] for q in verts], 'f8')) * 127)
            v['u'] = [q[2] for q in verts]; v['l'][:, 0] = np.round([q[3] * 65535 for q in verts])
            f.write(m.encode().ljust(32, b'\0')); f.write(struct.pack('<2I', len(verts), len(order))); f.write(v.tobytes()); f.write(np.array(order, '<u4').tobytes())
    raw = np.array([x for a in ao for x in a])
    print(f"{name}: {tris} triangles, {os.path.getsize(f'{OUT}/{name}.room')} bytes, {', '.join(mats)}, occlusion {raw.min():.2f} to {raw.max():.2f}, "
          f"x {pts[:,0].min():.2f}..{pts[:,0].max():.2f} d {pts[:,1].min():.2f}..{pts[:,1].max():.2f} h {pts[:,2].min():.2f}..{pts[:,2].max():.2f}", flush=True)

ESC = rows(1024, panel=(0, 360), deck=(360, 480), skirt=(480, 600), landing=(600, 856))

def escalator(rise=4.20):
    """Climbs 4.20 m toward +d at 30 degrees from d 0, with a .9 m flat landing past each end
    of the climb and 1.0 m between the skirts. The steps are their own piece, and
    src/escalator.h has the loop they follow, which uses the same bends as this shape."""
    m = Mesh(); RISE, RUN, BEND, T = rise, rise / math.tan(math.pi / 6), 1.20, 1.20 * math.tan(math.pi / 12)
    def step(d):
        if d < -T: return 0.
        if d < -T + BEND / 2: return BEND - math.sqrt(max(BEND ** 2 - (d + T) ** 2, 0))
        if d > RUN + T: return RISE
        if d > RUN + T - BEND / 2: return RISE - BEND + math.sqrt(max(BEND ** 2 - (RUN + T - d) ** 2, 0))
        return d * math.tan(math.pi / 6)
    ds = [-1.07, -1.062, -1.045, -1.02, -.98, -.92, -.84, -.74, -.60, -T] + [-T + BEND * math.sin(math.radians(a)) for a in (7.5, 15, 22.5, 30)]
    ds += [1.39, 2.6, RUN / 2]   # 1.39 is where the truss lifts off the lower floor
    ds = sorted(set([round(x, 5) for x in ds] + [round(RUN - x, 5) for x in ds]))
    us, at, last = [], 0., None
    for d in ds:
        if last is not None: at += math.hypot(d - last[0], step(d) - last[1])
        us.append(at); last = (d, step(d))
    def section(d, s):
        h = step(d); base = max(0., h - .80); end = min(d + 1.07, RUN + 1.07 - d) + .004; k = math.sqrt(1 - (1 - min(1., end / .42)) ** 2)   # the ends are round
        top = h + .43 + .41 * k; base = max(base, h + .43 * (1 - k)) if end < .42 else base; w = .74 + .26 * k
        pts = [(.50, base), (.50, max(base + .002, h - .30)), (.50, min(top - .06, max(base + .004, h + .13))), (.520, top - .055), (.575, top),
               (.690, top), (.765, top - .045), (.780, max(base + .004, h - .12)), (.780, base)]
        return [(s * (.64 + (x - .64) * w), d, z) for x, z in pts]
    edges = [('esc_steel', ESC['skirt'], 2.4), ('esc_steel', ESC['skirt'], 2.4), ('esc_steel', ESC['panel'], 2.4),
             ('esc_steel', ESC['deck'], 2.4), ('esc_steel', ESC['deck'], 2.4), ('esc_steel', ESC['deck'], 2.4),
             ('esc_steel', ESC['panel'], 2.4), ('esc_steel', ESC['panel'], 2.4), ('car_dark', (0, 0, 1, 1), 1.2)]
    for s in (1, -1):
        loft(m, [section(d, s) for d in ds], edges, us, caps=('esc_steel', ESC['panel']))
        # the handrail, fat and round on top, diving into the newel at each end
        secs = []
        for d in ds:
            sec = section(d, s); top = sec[4][2]; cx = s * .628; pts = []
            for x, z in ((-.038, .004), (-.042, .036), (-.034, .072), (-.016, .094), (.016, .094), (.034, .072), (.042, .036), (.038, .004)):
                pts.append((cx + s * x, d, top + z))
            secs.append(pts)
        loft(m, secs, [('prop_rubber', (0, 0, 1, 1), .7)] * 8, us, caps=('prop_rubber', (0, 0, 1, 1)))
        for d, h, sign in ((-1.055, 0, -1), (RUN + 1.055, RISE, 1)):       # entry guard and the brush round it
            m.box(min(s * .575, s * .685), max(s * .575, s * .685), d - .012, d + .012, h + .24, h + .36, 'prop_rubber', scale=.3)
    # the dark well under the steps and the soffit under the truss, so you never see through it
    for drop, mat, r, flip in ((-.37, 'car_dark', (0, 0, 1, 1), 1), (None, 'esc_steel', ESC['skirt'], -1)):
        secs = []
        for d in ds:
            h = step(d) + drop if drop else (max(0., step(d) - .80) + .015 if step(d) > .85 else -.06)
            secs.append([(-.505, d, h), (.505, d, h)] if flip > 0 else [(.505, d, h), (-.505, d, h)])
        loft(m, secs, [(mat, r, 1.2)], us, closed=False, away=False)
    for j, (d0, d1, h) in enumerate(((-1.03, -.64, 0.), (RUN + .64, RUN + 1.03, RISE))):
        # comb plate at the steps, access cover in front of it. The picture has the comb at its top.
        m.box(-.50, .50, d0, d1, h - .035, h + .014, 'esc_steel', r=ESC['skirt'], faces={'h+': ESC['landing'] if j == 0 else (0, ESC['landing'][3], 1, ESC['landing'][1])})
        m.box(-.56, .56, (d0 - .035 if j == 0 else d1), (d0 if j == 0 else d1 + .035), h - .02, h + .010, 'esc_steel', r=ESC['deck'])
    for d, s, h in ((-.55, 1, 0.), (RUN + .55, -1, RISE)):
        top = section(d, s)[4][2]
        tube(m, (s * .735, d, top - .01), 'h', .042, .022, 'car_dark', 12)
        tube(m, (s * .735, d, top + .008), 'h', .030, .020, 'esc_steel', 12, rr=reg(790, 878, 24, 6))
        m.box(s * .735 - .055, s * .735 + .055, d - .075, d + .075, top - .018, top - .006, 'esc_steel', r=reg(776, 856, 240, 168))
    floors = [(-3, 3, -3.5, 3.0, 0.), (-3, 3, 5.0, RUN + 3.5, 0.), (-3, 3, RUN + .4, RUN + 3.5, RISE)]
    return m, floors

def escalator_step():
    """One tread and its riser. The origin is the middle of the tread, on top, because that is
    the point src/escalator.h hands back. The tread is .40 deep and the riser .21 high."""
    m = Mesh(); T, Rv, DK = reg(0, 0, 512, 208, (512, 512)), reg(0, 208, 512, 160, (512, 512)), reg(0, 368, 512, 144, (512, 512))
    x = .485
    m.poly([(-x, -.20, 0), (x, -.20, 0), (x, .20, 0), (-x, .20, 0)], 'esc_step',
           [(0, T[1]), (1, T[1]), (1, T[3]), (0, T[3])])                        # yellow nose at -d
    m.front(.20, -x, x, -.032, 0, 'esc_step', DK, 1)
    # the riser curves back at the bottom the way a real one does, so it clears the step below
    profile = [(0., -.20), (-.075, -.205), (-.150, -.198), (-.210, -.172)]
    for i in range(3):
        (h0, d0), (h1, d1) = profile[i], profile[i + 1]
        v0 = Rv[1] + (Rv[3] - Rv[1]) * i / 3; v1 = Rv[1] + (Rv[3] - Rv[1]) * (i + 1) / 3
        m.poly([(-x, d1, h1), (x, d1, h1), (x, d0, h0), (-x, d0, h0)], 'esc_step', [(0, v1), (1, v1), (1, v0), (0, v0)])
    for s in (1, -1):                                                            # side cheeks
        pts = [(s * x, -.20, 0), (s * x, .20, 0), (s * x, .20, -.032), (s * x, .10, -.075), (s * x, -.10, -.075), (s * x, -.172, -.210)]
        for i in range(1, 5):
            tri = [pts[0], pts[i], pts[i + 1]]
            if np.dot(normal_of([V3(q) for q in tri]), V3((s, 0, 0))) < 0: tri = tri[::-1]
            m.poly(tri, 'esc_step', [(DK[0] + .2, DK[1] + .1)] * 3)
    m.top(-.075, -x, x, -.10, .10, 'esc_step', DK, -1)
    m.box(-.34, .34, -.08, .08, -.115, -.070, 'esc_step', r=DK, skip='h+')        # the frame under the tread
    for s in (1, -1): tube(m, (s * .40, .02, -.115), 'x', .045, .028 * s, 'car_dark', 10)
    return m, [(-1.5, 1.5, -1.5, 1.5, -.23)]


PAINT = {'zebra': reg(0, 0, 1024, 256), 'wet': reg(0, 256, 384, 512), 'wet_es': reg(384, 256, 384, 512),
         'tape': reg(768, 256, 256, 74), 'mesh': reg(790, 350, 24, 24), 'galv': reg(768, 430, 256, 338), 'clock': reg(0, 768, 1024, 256)}
GLOWS = {'screen': reg(0, 0, 512, 128, (512, 512)), 'blue': reg(0, 128, 256, 128, (512, 512)),
         'fare': reg(256, 128, 256, 192, (512, 512)), 'tube': reg(0, 320, 512, 110, (512, 512)), 'fridge': reg(0, 430, 512, 82, (512, 512))}
MET = {'bin': reg(0, 0, 1024, 360), 'machine': reg(0, 360, 420, 664), 'help': reg(420, 360, 180, 664),
       'booth_sign': reg(600, 360, 424, 110), 'booth_side': reg(600, 470, 424, 554)}
def hang(m, xs, h0, h1, d=0.):
    for x in xs:
        tube(m, (x, d, h0), 'h', .013, h1 - h0, 'steel', 8)
        m.box(x - .055, x + .055, d - .055, d + .055, h1 - .018, h1, 'steel', scale=.4)   # ceiling plate

def clock():
    """The hanging countdown board. The black face is the same on both sides and the game
    writes the trains on it: x -0.88 to 0.88, h 2.24 to 2.54, at d -0.078 looking toward -d
    and d 0.078 looking toward +d. Rods reach h 3.49, the platform ceiling."""
    m = Mesh()
    m.box(-1.0, 1.0, -.072, .072, 2.16, 2.62, 'prop_paint', r=PAINT['clock'])
    for s in (-1, 1):
        m.front(s * .078, -.88, .88, 2.24, 2.54, 'prop_glow', GLOWS['screen'], s)
        for x0, x1, h0, h1 in ((-.94, .94, 2.54, 2.585), (-.94, .94, 2.195, 2.24), (-.94, -.88, 2.24, 2.54), (.88, .94, 2.24, 2.54)):
            m.box(x0, x1, min(s * .070, s * .082), max(s * .070, s * .082), h0, h1, 'car_dark', scale=.5)
    m.box(-1.02, 1.02, -.078, .078, 2.62, 2.655, 'brushed', scale=.6)      # top channel
    m.box(-1.02, 1.02, -.06, .06, 2.125, 2.16, 'car_dark', scale=.5)
    for s in (-1, 1): m.box(s * 1.0 - .012, s * 1.0 + .012, -.078, .078, 2.16, 2.62, 'brushed', scale=.4)
    hang(m, (-.66, .66), 2.64, 2.68)  # never through a low floor above
    for x in (-.66, .66): m.box(x - .05, x + .05, -.045, .045, 2.62, 2.70, 'steel', scale=.3)
    rod(m, (.80, 0, 2.65), (.83, .01, 2.68), .009, 'car_dark', 6)          # power and network
    return m

def zebra():
    """The conductor's board over the middle of the platform, striped on both faces so it
    reads from a cab window either way. Rods reach h 3.49."""
    m = Mesh()
    m.box(-.48, .48, -.026, .026, 2.28, 2.62, 'prop_paint', r=PAINT['galv'], faces={'d-': PAINT['zebra'], 'd+': PAINT['zebra']})
    for h0, h1 in ((2.615, 2.65), (2.25, 2.285)): m.box(-.505, .505, -.034, .034, h0, h1, 'brushed', scale=.4)
    for s in (-1, 1): m.box(s * .49 - .015, s * .49 + .015, -.034, .034, 2.25, 2.65, 'brushed', scale=.4)
    hang(m, (-.32, .32), 2.64, 2.68)
    return m

def bin_():
    """The black steel can from the platform frames: a lidded drum, the liner showing round
    the opening, green decals and no lettering."""
    m = Mesh(); n = 24
    profile = [(0., .255), (.03, .285), (.08, .295), (.72, .302), (.86, .305), (.90, .298), (.925, .285), (.94, .250), (.935, .205), (.90, .195), (.82, .185)]
    secs = []
    for j in range(n + 1):
        a = 2 * math.pi * j / n
        secs.append([(math.cos(a) * r, math.sin(a) * r, h) for h, r in profile])
    edges = []
    for k in range(len(profile) - 1):
        h0, h1 = profile[k][0], profile[k + 1][0]
        edges.append(('prop_metal', (0, max(0., 1 - h1 / .94) * 360 / 1024, 1, max(0., 1 - min(h0, .94) / .94) * 360 / 1024), None) if k < 7 else ('prop_bags', reg(0, 0, 512, 256, (512, 512)), None))
    loft(m, secs, edges, [j / n for j in range(n + 1)], closed=False)
    disc(m, (0, 0, .815), .188, 'car_dark', (0, 0, 1, 1), 18)
    secs = []      # liner bunched round the opening
    for j in range(n + 1):
        a = 2 * math.pi * j / n; w = .018 * math.sin(9 * a + 1.2) + .010 * math.sin(15 * a)
        secs.append([(math.cos(a) * .218, math.sin(a) * .218, .918 + w), (math.cos(a) * .205, math.sin(a) * .205, .952 + w), (math.cos(a) * .182, math.sin(a) * .182, .905 + w * .5)])
    loft(m, secs, [('prop_bags', reg(0, 0, 512, 256, (512, 512)), None)] * 2, [j / n * 2 for j in range(n + 1)], closed=False)
    for a in (.6, .6 + math.pi):       # lid latches
        x, d = math.cos(a) * .307, math.sin(a) * .307
        m.box(x - .022, x + .022, d - .012, d + .012, .78, .90, 'brushed', scale=.2)
    tube(m, (0, 0, 0), 'h', .29, .032, 'car_dark', 24)
    return m

def sack(m, x, d, a, b, h, rr, seed, lean=0.):
    """A full bag: flat where it sits, bulging low, gathered to a knot at the top."""
    n = 14; rng = np.random.default_rng(seed); ph = rng.random(3) * 6.28
    profile = [(0., .78), (.05, .96), (.20, 1.03), (.45, 1.0), (.68, .88), (.85, .66), (.95, .38), (1., .16)]
    secs = []
    for j in range(n + 1):
        t = 2 * math.pi * j / n; sec = []
        for f, rad in profile:
            w = 1 + .10 * math.sin(3 * t + ph[0] + 3 * f) + .06 * math.sin(6 * t - ph[1]) + .05 * math.sin(2 * t + 7 * f + ph[2])
            sec.append((x + math.cos(t) * a * rad * w + lean * f, d + math.sin(t) * b * rad * w, h * f))
        secs.append(sec)
    edges = [('prop_bags', (rr[0], rr[1] + (1 - profile[k + 1][0]) * (rr[3] - rr[1]), rr[2], rr[1] + (1 - profile[k][0]) * (rr[3] - rr[1])), None) for k in range(len(profile) - 1)]
    loft(m, secs, edges, [j / n for j in range(n + 1)], closed=False, smooth=True)
    disc(m, (x + lean, d, h * .995), a * .15, 'prop_bags', rr, 10)

def bags():
    """The pile waiting for the trash train: black bags, clear ones with the cups showing
    through, each tied off at the neck and slumped into its neighbours."""
    m = Mesh()
    black, clear = reg(0, 0, 512, 256, (512, 512)), reg(0, 256, 512, 256, (512, 512))
    pile = [(-.40, .08, .33, .29, .62, black, 3, .04), (.04, -.12, .36, .31, .68, black, 5, -.03), (.46, .10, .30, .27, .56, clear, 7, .05),
            (-.10, .30, .29, .25, .52, clear, 9, -.05), (.28, -.28, .26, .23, .46, black, 11, .03), (-.56, -.24, .24, .21, .42, clear, 13, 0.),
            (.66, -.16, .21, .19, .38, black, 15, -.04)]
    for x, d, a, b, h, rr, seed, lean in pile:
        sack(m, x, d, a, b, h, rr, seed, lean)
        ball(m, (x + lean, d, h + .035), (.050, .038, .055), 'prop_bags', rr, 8, 5, wobble=.35, seed=seed + 1)
    return m

def barrier():
    """Two metres of orange mesh and yellow tape, enough to close a staircase. The mesh sags
    between the posts because it always does, and the posts have sandbags on their feet."""
    m = Mesh(); X = 1.0
    def top(x): return .98 - .075 * (1 - (x / X) ** 2)
    def bot(x): return .10 + .035 * (1 - (x / X) ** 2) + .012 * math.sin(x * 7)
    def wave(x, t): return .028 * math.sin(x * 5.2 + 1) * math.sin(math.pi * t) + .012 * math.sin(x * 13)
    def strand(pts, w=.0075):
        for a, b in zip(pts, pts[1:]):
            a, b = V3(a), V3(b); e = b - a; side = np.cross(e, V3((0, 1, 0)))
            if np.linalg.norm(side) < 1e-9: side = V3((1, 0, 0))
            side = side / np.linalg.norm(side) * w / 2
            q = [a - side, b - side, b + side, a + side]
            m.poly(q, 'prop_paint', corners_uv(PAINT['mesh'])); m.poly(q[::-1], 'prop_paint', corners_uv(PAINT['mesh'])[::-1])
    for j in range(27):
        x = -X + 2 * X * j / 26
        strand([(x, wave(x, t / 5), bot(x) + (top(x) - bot(x)) * t / 5) for t in range(6)])
    for k in range(12):
        t = k / 11
        strand([(-X + 2 * X * j / 16, wave(-X + 2 * X * j / 16, t), bot(-X + 2 * X * j / 16) + (top(-X + 2 * X * j / 16) - bot(-X + 2 * X * j / 16)) * t) for j in range(17)], .009)
    for j in range(16):                       # yellow tape over the top, looser than the mesh
        x0, x1 = -X - .04 + 2.08 * j / 16, -X - .04 + 2.08 * (j + 1) / 16
        def h(x): return 1.075 - .115 * (1 - min(abs(x) / X, 1) ** 2)
        pts = [(x0, wave(x0, 1) - .015, h(x0) - .075), (x1, wave(x1, 1) - .015, h(x1) - .075), (x1, wave(x1, 1) - .015, h(x1)), (x0, wave(x0, 1) - .015, h(x0))]
        r = PAINT['tape']; u0 = r[0] + j / 16 * (r[2] - r[0]); u1 = r[0] + (j + 1) / 16 * (r[2] - r[0])
        m.poly(pts, 'prop_paint', [(u0, r[3]), (u1, r[3]), (u1, r[1]), (u0, r[1])])
        m.poly(pts[::-1], 'prop_paint', [(u0, r[3]), (u1, r[3]), (u1, r[1]), (u0, r[1])][::-1])
    for s in (-1, 1):
        tube(m, (s * X, 0, 0), 'h', .021, 1.10, 'prop_paint', 10, rr=PAINT['galv'])
        m.box(s * X - .19, s * X + .19, -.15, .15, 0, .028, 'prop_paint', r=PAINT['galv'])
        tube(m, (s * X, 0, 1.08), 'h', .027, .045, 'car_dark', 10)
        ball(m, (s * X + .03 * s, .05, .065), (.20, .13, .070), 'prop_bags', reg(0, 0, 512, 256, (512, 512)), 12, 6, wobble=.08, seed=20 + s, flat=.6)
        for h in (.16, .52, .94): m.box(s * X - .032, s * X + .032, -.032, .032, h, h + .022, 'car_dark', scale=.2)
        tube(m,(s*X,0,.72),'h',.026,.12,'cream',10)  # reflective collar
        for d in (-.13,.13): rod(m,(s*X,0,.28),(s*X,d,.02),.010,'steel',6)
    for x in (-.6,0,.6): m.box(x-.09,x+.09,-.035,-.018,.86-.075*(1-x*x),.98-.075*(1-x*x),'cream',scale=.2)  # reflective tabs on the mesh
    return m

def wet_floor():
    """A yellow A-frame, English one way and Spanish the other, scuffed where the mop bucket hits it."""
    m = Mesh(); yellow = reg(30, 290, 40, 40)
    for s, rr in ((-1, PAINT['wet']), (1, PAINT['wet_es'])):
        up = V3((0, s * -.135, .62)); foot = V3((-.16, s * .165, .012))
        thick = V3((0, s * .018, .004))
        slab(m, foot if s < 0 else foot + V3((.32, 0, 0)), (0.32 if s < 0 else -.32, 0, 0), up, -thick, 'prop_paint', r=yellow, faces={'f': rr})
        for x in (-.13, .13): m.box(x - .035, x + .035, s * .165 - .035, s * .165 + .035, 0, .018, 'car_dark', scale=.2)
    m.box(-.16, .16, -.055, -.018, .628, .662, 'prop_paint', r=yellow)     # the handle, with a gap to get fingers in
    m.box(-.16, .16, .018, .055, .628, .662, 'prop_paint', r=yellow)
    for s in (-1, 1): m.box(s * .145 - .015, s * .145 + .015, -.055, .055, .620, .662, 'prop_paint', r=yellow)
    rod(m, (-.10, -.10, .30), (-.10, .10, .30), .006, 'car_dark', 6); rod(m, (.10, -.10, .30), (.10, .10, .30), .006, 'car_dark', 6)
    return m


def machine():
    """The fare machine from the mezzanine, with plain words and no logo: big blue and yellow
    panels, a touchscreen, bill, card and coin slots, a tap target and a tray. It faces -d."""
    m = Mesh()
    m.box(-.45, .45, -.24, .27, .06, 1.74, 'prop_metal', r=MET['booth_side'])
    m.box(-.41, .41, -.20, .24, 0, .08, 'car_dark', scale=.5)
    m.front(-.248, -.45, .45, 0, 1.78, 'prop_metal', MET['machine'], -1)
    def at(x, y): return -.45 + x / 420 * .90, 1.78 * (1 - y / 664)
    x0, h1 = at(26, 126); x1, h0 = at(250, 282)
    m.front(-.256, x0, x1, h0, h1, 'prop_glow', GLOWS['fare'], -1)
    m.box(.16, .40, -.275, -.248, .48, .66, 'car_dark', scale=.3)       # tap target stands proud, low on the right
    m.front(-.277, .175, .385, .495, .645, 'prop_screens', SCR['reader'], -1)
    x0, h1 = at(22, 506); x1, h0 = at(276, 590)
    m.box(x0 + .02, x1 - .02, -.30, -.25, h0, h0 + .025, 'brushed', scale=.3)    # tray lip
    m.box(-.47, .47, -.28, .29, 1.74, 1.80, 'brushed', scale=.6)
    for s in (-1, 1): tube(m, (s * .38, .20, 0), 'h', .035, .06, 'car_dark', 10)
    return m

def help_point():
    """The blue-lit help point. The light runs down both edges of the head so you can find it
    from down the platform, and the two buttons are real geometry. It faces -d."""
    m = Mesh()
    m.box(-.17, .17, -.09, .10, .05, 2.24, 'prop_metal', r=MET['booth_side'])
    m.box(-.22, .22, -.14, .15, 0, .055, 'car_dark', scale=.4)
    m.front(-.098, -.17, .17, 0, 2.28, 'prop_metal', MET['help'], -1)
    for s in (-1, 1): m.box(s * .17 - .016, s * .17 + .016, -.105, .02, 1.72, 2.30, 'prop_glow', r=GLOWS['blue'])
    m.box(-.19, .19, -.11, .12, 2.28, 2.34, 'brushed', scale=.4)
    m.front(-.104, -.15, .15, 1.78, 2.26, 'prop_metal', reg(420, 360, 180, 160), -1)
    tube(m, (0, -.10, 1.245), 'd', .038, -.032, 'esc_steel', 14, rr=reg(790, 878, 24, 6), cap=('esc_steel', reg(790, 878, 24, 6)))
    tube(m, (0, -.10, .895), 'd', .038, -.032, 'green', 14, cap=('green', (0,0,1,1)))
    for h in (1.245, .895): tube(m, (0, -.098, h), 'd', .047, -.014, 'brushed', 14)
    rod(m, (.10, .10, 2.2), (.10, .10, 2.85), .011, 'steel', 6)      # conduit to the ceiling
    return m

def booth():
    """A station agent booth with thick glass, a speaking grille you have to lean into, and a
    tray under the counter. The glass is painted rather than see-through, because the shader
    has no see-through: the desk and the monitor are in the picture. It faces -d."""
    m = Mesh(); X, D = 1.20, .73
    m.box(-X, X, -D, D, 0, .10, 'car_dark', scale=.7)
    m.box(-X, X, -D, D, .08, .96, 'prop_metal', r=MET['booth_side'])
    m.box(-X + .04, X - .04, -D + .10, D, .96, 2.28, 'car_dark', scale=1)     # the room inside
    m.front(-D - .006, -X, X, .10, .96, 'esc_steel', (0, 0, 1, 360 / 1024), -1)
    m.front(-D - .004, -X + .05, X - .05, 1.03, 2.24, 'booth_glass', (0, 0, 1, 1), -1)
    for s in (-1, 1): m.side(s * (X - .02), -D + .06, .10, 1.03, 2.24, 'booth_glass', reg(0, 0, 180, 256, (512, 256)), s)
    for x in (-X + .02, -.62, -.06, .50, X - .02): m.box(x - .035, x + .035, -D - .025, -D + .03, .96, 2.28, 'brushed', scale=.4)
    m.box(-X, X, -D - .025, -D + .03, 2.20, 2.28, 'brushed', scale=.5)
    m.box(-X - .03, X + .03, -D - .13, -D + .05, .96, 1.015, 'brushed', scale=.6)   # counter ledge, worn where elbows go
    m.box(-X, X, -D - .012, -D + .02, 2.28, 2.58, 'car_dark', scale=.6); m.front(-D - .016, -X, X, 2.28, 2.58, 'prop_metal', MET['booth_sign'], -1)  # 1.16 by .30, the picture's own proportions
    m.box(-X - .05, X + .05, -D - .07, D + .05, 2.58, 2.64, 'car_dark', scale=.8)
    m.box(-X, X, -D, D, 2.28, 2.58, 'prop_metal', r=MET['booth_side'], skip='d-')
    # speaking grille, and the tray it speaks over
    tube(m, (-.34, -D, 1.52), 'd', .105, -.030, 'brushed', 20)
    tube(m, (-.34, -D - .028, 1.52), 'd', .088, -.010, 'prop_metal', 20, rr=reg(458, 600, 108, 100), cap=('prop_metal', reg(458, 600, 108, 100)))
    m.box(-.58, -.10, -D - .14, -D + .02, .90, .965, 'car_dark', scale=.3)
    m.box(-.55, -.13, -D - .12, -D - .02, .965, .985, 'brushed', scale=.3)
    # door on the right side, service panels at the back
    m.side(X + .004, .16, .66, .08, 2.10, 'prop_metal', MET['booth_side'], 1)
    m.side(X + .012, .30, .54, 1.35, 1.85, 'booth_glass', reg(300, 0, 120, 256, (512, 256)), 1)
    tube(m, (X + .03, .22, 1.02), 'h', .012, .28, 'brushed', 8)
    return m


def plywood():
    """2.4 m of painted construction wall, posters and all. Studs and a sill behind it, so it
    still looks built when you walk round the back. The painted face looks toward -d."""
    m = Mesh()
    m.box(-1.2, 1.2, -.018, .018, .04, 2.44, 'plywood', r=(0, 0, 1, 1), faces={'d+': reg(0, 700, 300, 300)})
    m.front(-.022, -1.2, 1.2, .04, 2.44, 'plywood', (0, 0, 1, 1), -1)
    for x in (-1.14, -.60, 0., .60, 1.14): m.box(x - .024, x + .024, .018, .11, 0, 2.44, 'wood', scale=.5)
    m.box(-1.2, 1.2, .018, .11, 2.36, 2.44, 'wood', scale=.5); m.box(-1.2, 1.2, -.05, .16, 0, .05, 'wood', scale=.5)
    for x in (-.9, .9): rod(m, (x, .10, 1.9), (x, .72, .02), .026, 'wood', 6)      # braces with sandbags
    for x in (-.9, .9): ball(m, (x, .66, .06), (.22, .14, .075), 'prop_bags', reg(0, 0, 512, 256, (512, 512)), 12, 6, wobble=.08, seed=30 + int(x * 10), flat=.6)
    return m

def newsstand():
    """A lit kiosk packed to the roof. The stock is painted, but the shelves, the counter, the
    fridge and the magazine racks are geometry, so it has depth when you walk past it.
    It faces -d, and the tubes under the canopy are the reason it glows."""
    m = Mesh(); X, D = 1.35, .75
    NS = {'shelves': reg(0, 0, 1024, 440), 'mags': reg(0, 440, 512, 360), 'fridge': reg(512, 440, 256, 360),
          'candy': reg(768, 440, 256, 360), 'counter': reg(0, 800, 1024, 120), 'sign': reg(0, 920, 1024, 104)}
    m.box(-X, X, D - .06, D, 0, 2.55, 'car_dark', scale=1)                  # back and sides
    for s in (-1, 1): m.box(s * X - .04, s * X + .04, -D, D, 0, 2.55, 'prop_metal', r=MET['booth_side'])
    m.front(D - .07, -X + .05, X - .05, .92, 2.22, 'newsstand', NS['shelves'], -1)
    for k in range(5):                                                       # shelf boards in front of the stock
        h = .92 + k * .325; m.box(-X + .05, X - .05, D - .34, D - .07, h - .018, h, 'brushed', scale=.6)
    rng = np.random.default_rng(42)
    for k, h in enumerate((.92, 1.245, 1.57, 1.895)):
        x = -X + .10
        while x < .58:
            w = rng.uniform(.06, .13); tall = rng.uniform(.16, .26) if k else rng.uniform(.20, .29)
            if rng.random() > .12:
                crop = reg(int(rng.uniform(770, 950)), int(452 + rng.integers(0, 6) * 58), 46, 46)
                m.box(x, x + w, D - .30 + rng.uniform(-.02, .03), D - .14, h, h + tall, 'newsstand', r=crop)
            x += w + .012
    m.box(-X, X, -D - .04, D + .04, 2.50, 2.58, 'car_dark', scale=.8)       # roof
    m.box(-X, X, -D - .10, -D + .16, 2.18, 2.52, 'car_dark', scale=.8)      # canopy
    m.front(-D - .104, -X, X, 2.20, 2.50, 'newsstand', NS['sign'], -1)
    for d in (-.35, .25): m.box(-X + .15, X - .15, d - .035, d + .035, 2.38, 2.43, 'prop_glow', r=GLOWS['tube'])
    # counter, with the till and candy on it
    m.box(-X + .04, .62, -D + .02, -D + .52, 0, .98, 'newsstand', r=NS['counter'])
    m.box(-X + .02, .66, -D - .02, -D + .58, .98, 1.03, 'brushed', scale=.6)
    m.box(-.18, .22, -D + .18, -D + .48, 1.03, 1.22, 'car_dark', scale=.3)
    slab(m, V3((-.14, -D + .42, 1.20)), (.32, 0, 0), (0, .07, .20), (0, -.018, .006), 'prop_glow', r=GLOWS['screen'])
    m.box(.30, .62, -D + .30, -D + .50, 1.03, 1.42, 'newsstand', r=NS['candy'])
    for x, d in ((-.95, -.42), (-.72, -.38), (-.5, -.45)):                   # stacks of papers
        m.box(x - .17, x + .17, d - .13, d + .13, 1.03, 1.10, 'newsstand', r=reg(10, 452, 76, 30))
    # drinks fridge on the right, magazine racks on the left where people browse
    m.box(.70, X - .05, -D + .02, -D + .58, 0, 2.16, 'brushed', scale=.6)
    m.front(-D + .012, .75, X - .10, .18, 2.02, 'newsstand', NS['fridge'], -1)
    m.box(.70, X - .05, -D, -D + .06, 2.02, 2.16, 'prop_glow', r=GLOWS['fridge'])
    tube(m, (.78, -D - .02, .75), 'h', .012, .75, 'brushed', 8)
    slab(m, V3((-X + .06, -D - .16, .12)), (-.02, .62, 0), (0, .10, 1.28), (-.035, 0, 0), 'newsstand', r=NS['mags'], faces={'f': NS['mags']})
    slab(m, V3((-1.08, -D - .20, .06)), (.86, 0, 0), (0, .14, .92), (0, -.04, .008), 'newsstand', r=NS['counter'], faces={'f': NS['mags']})
    for x, d, h in ((1.02, .35, .42), (1.05, .32, .84), (-1.08, .42, .38)):   # deliveries that never got put away
        m.box(x - .24, x + .24, d - .18, d + .18, h - .38, h, 'wood', scale=.5)
    tube(m, (-1.24, .58, 0), 'h', .05, .9, 'car_dark', 10)
    return m

def rat():
    """A brown rat, nose to -d, about 40 cm with the tail. Under 300 triangles, because nobody
    is going to get close enough to count more."""
    m = Mesh(); fur, pink = reg(0, 0, 256, 196, (256, 256)), reg(0, 196, 256, 60, (256, 256))
    # body and head in one sweep, so there is no seam at the neck
    profile = [(.17, .010, .052), (.13, .042, .058), (.05, .058, .062), (-.03, .056, .060), (-.09, .044, .058),
               (-.13, .032, .056), (-.17, .020, .052), (-.20, .009, .047)]
    n = 8; secs = []
    for j in range(n + 1):
        a = 2 * math.pi * j / n
        secs.append([(math.cos(a) * rad, d, h + math.sin(a) * rad * .88) for d, rad, h in profile])
    edges = [('rat', (fur[0], fur[1] + k / 7 * (fur[3] - fur[1]), fur[2], fur[1] + (k + 1) / 7 * (fur[3] - fur[1])), None) for k in range(7)]
    loft(m, secs, edges, [j / n for j in range(n + 1)], closed=False, smooth=True)
    for s in (-1, 1):
        ball(m, (s * .026, -.125, .088), (.017, .006, .019), 'rat', pink, 6, 2)          # ears
        for d, h in ((-.08, .028), (.09, .032)):                                          # legs and feet
            rod(m, (s * .038, d, h + .02), (s * .046, d + .01, .006), .011, 'rat', 5, rr=fur)
            m.box(s * .046 - .008, s * .046 + .008, d - .030, d + .012, 0, .007, 'rat', r=pink)
    pts = [(0, .16, .052), (.015, .24, .034), (.055, .31, .016), (.12, .35, .008), (.19, .34, .006)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .0075, 'rat', 4, rr=pink, r2=.0045)
    return m


SCR = {'ad_0': reg(0, 0, 256, 512), 'ad_1': reg(256, 0, 256, 512), 'ad_2': reg(512, 0, 256, 512),
       'kiosk': reg(768, 0, 256, 512), 'map': reg(0, 512, 256, 512), 'spine': reg(256, 512, 96, 512),
       'reader': reg(352, 512, 160, 256), 'entry': reg(512, 512, 128, 384)}

GATE = {'steel': reg(0, 0, 1024, 420), 'bar': reg(300, 200, 90, 3), 'entry': reg(0, 430, 256, 370), 'exit': reg(270, 430, 256, 520), 'beak': reg(540, 430, 180, 580), 'black': reg(744, 434, 52, 52)}
def turnstile_cabinet(reader=True):
    """A New York turnstile, from the walk through this station.  You come from -d with the passage on your left, so the
    reader, the arms and the green arrow are on your right.  The dull pipe over the passage lands on the next cabinet, 1.0 away."""
    m = Mesh(); S = GATE['steel']; a, b, wide = -.14, .14, .21; steel = ('gate', S, 1.7); tw = .110
    def strip(x0, x1, p, q, r, x2=None, x3=None): x2, x3 = (x0, x1) if x2 is None else (x2, x3); m.poly([(x0, *p), (x1, *p), (x3, *q), (x2, *q)], 'gate', corners_uv(r))
    def flat(x, pts):   # a piece of one side, corners as (d, h)
        P = [(x, *p) for p in pts]; uv = [((p[0] + .8) / 1.7, p[1] / 1.6 * S[3]) for p in pts]
        if normal_of([V3(q) for q in P])[0] * x < 0: P, uv = P[::-1], uv[::-1]
        m.poly(P, 'gate', uv)
    m.box(-.14,.14,-.50,.72,.035,.98,'steel_turnstile',r=(0,.5,.5,1))  # straight cabinet, brushed one way
    m.box(-.14,.21,-.50,.72,0,.10,'brushed',scale=.6)
    for s_ in (-1,1):
        x=s_*.143
        for d in (-.42,.28,.66): m.box(min(x,x+s_*.006),max(x,x+s_*.006),d-.004,d+.004,.08,.94,'car_dark',scale=.2)
        m.box(min(x,x+s_*.006),max(x,x+s_*.006),-.42,.66,.90,.912,'car_dark',scale=.2)
        rod(m,(x+s_*.01,.58,.72),(x+s_*.03,.58,.72),.018,'steel',10)  # door lock
    m.box(-.02,.13,-.48,-.10,.98,1.015,'brushed',scale=.3)  # raised card strip
    for x in (-tw, tw): flat(x, [(.30, .98), (.72, .98), (.72, 1.42), (.35, 1.42)]); flat(x, [(.35, 1.42), (.72, 1.42), (.72, 1.56), (.56, 1.56)])
    strip(-tw, tw, (.30, 1.04), (.35, 1.42), GATE['entry'] if reader else S); strip(-tw, tw, (.22, .98), (.30, 1.04), S); strip(-tw, tw, (.35, 1.42), (.56, 1.56), S); strip(-tw, tw, (.56, 1.56), (.72, 1.56), S)
    m.front(.722, -tw, tw, 1.0, 1.56, 'gate', GATE['exit'] if reader else S, 1)
    m.box(a - .012, wide + .012, -.512, .732, 0, .035, 'gate', r=GATE['black'], skip='h-')
    # the tall anti-jump fin: stainless sheet from the tower to the front, serrated along the top
    for x in (.098,.128):
        pts=[]
        for i in range(25):
            d=-.36+i*(.71/24); h=1.08+.48*((d+.36)/.71)+(.008*math.sin(i*2.2)); pts.append((x,d,h))
        for a,b in zip(pts,pts[1:]):
            q=[(a[0],a[1],.96),(b[0],b[1],.96),b,a]; u0,u1=(a[1]+.36)/.71*.5,(b[1]+.36)/.71*.5; uv=[(u0,.5),(u1,.5),(u1,0),(u0,0)]; m.poly(q if x<.11 else q[::-1],'steel_turnstile',uv if x<.11 else uv[::-1])
    if not reader: return m
    strip(-.05, .05, (.243, 1.001), (.284, 1.031), GATE['black'])                       # the little window that says go
    m.box(-.01, .12, -.46, -.13, .98, .990, 'gate', r=S, skip='h-')                    # where a MetroCard goes
    strip(-.075, .075, (-.535, .05), (-.715, .785), GATE['beak'], -.105, .105)
    for x in (-1, 1): P = [(x * .075, -.50, .05), (x * .105, -.50, .80), (x * .105, -.715, .785), (x * .075, -.535, .05)]; m.poly(P if x < 0 else P[::-1], 'gate', corners_uv(S))
    slab(m, (-.118, -.750, .800), (.236, 0, 0), (0, .252, .192), (0, .030, -.050), 'gate', r=GATE['black'], faces={'f': ('gate_screen', (0, 0, 1, 1))})
    hub = V3((-.165, .03, .87)); tube(m, (-.05, .03, .87), 'x', .050, -.115, 'gate', 10, rr=GATE['black']); ball(m, hub, (.052, .052, .052), 'gate', GATE['black'], 10, 6)
    for q in ((-1, 0, .02), (-.25, .612, -.75), (-.25, -.612, -.75)): e = hub + V3(q) * .515; rod(m, hub, e, .015, 'brushed', 10); ball(m, e, (.016,) * 3, 'brushed', (0,0,1,1), 9, 4)
    arch = [(-.055, 1.55), (-.055, 1.80), (-.070, 1.875), (-.115, 1.935), (-.190, 1.96)]; arch += [(-1 - x, h) for x, h in arch[::-1]]
    for p, q in zip(arch, arch[1:]): rod(m, (p[0], .64, p[1]), (q[0], .64, q[1]), .020, 'steel', 9)
    return m
def turnstile(): return turnstile_cabinet()
def turnstile_end():
    """The one that closes the row, with no lane of its own."""
    return turnstile_cabinet(False)

IRON = {k: reg(*v, (1024, 1536)) for k, v in {'green': (0, 0, 1024, 240), 'black': (0, 1230, 1024, 280), 'subway': (256, 256, 500, 62)}.items()}
def cage():
    """The black bar gate beside the turnstiles, 1.2 wide, 2.5 tall and .1 deep, with a lock
    plate, heavy hinges and a caster that has worn a groove in the floor."""
    m = Mesh()
    for s in (-1, 1): m.box(s * .575 - .025, s * .575 + .025, -.045, .045, 0, 2.50, 'car_dark', scale=.5)
    for h0, h1 in ((2.42, 2.50), (1.18, 1.26), (.10, .19)): m.box(-.60, .60, -.035, .035, h0, h1, 'car_dark', scale=.5)
    for k in range(13):
        x = -.54 + k * .09; tube(m, (x, 0, .10), 'h', .013, 2.36, 'car_dark', 7)
    for k in range(25):       # the finer mesh up top, where hands would climb
        x = -.57 + k * .0475; tube(m, (x, .028, 1.90), 'h', .004, .56, 'car_dark', 4)
    for h in (1.90, 2.08, 2.26): m.box(-.58, .58, .024, .032, h, h + .008, 'car_dark', scale=.4)
    m.box(.40, .58, -.055, -.035, .92, 1.22, 'prop_metal', r=MET['booth_side'])   # lock plate
    tube(m, (.49, -.075, 1.06), 'd', .032, -.025, 'brushed', 12, cap=('brushed', (0,0,1,1)))
    for h in (.35, 1.25, 2.15): tube(m, (-.57, 0, h), 'h', .028, .16, 'car_dark', 10)
    tube(m, (.50, -.035, .055), 'd', .055, .07, 'prop_rubber', 12)
    m.box(.46, .54, -.02, .02, .07, .16, 'car_dark', scale=.2)
    return m


def ad_panel(name):
    m = Mesh(); m.box(-.55, .55, -.085, 0, .35, 2.30, 'car_dark', scale=.7)
    m.front(-.092, -.49, .49, .42, 2.23, 'prop_screens', SCR[name], -1)
    m.front(-.100, -.49, .49, .42, 2.23, 'glass', (0,0,1,1), -1)
    for inset,d0,w in ((0,-.118,.028),(.028,-.106,.020),(.048,-.114,.010)):
        a,b,h0,h1=-.55+inset,.55-inset,.35+inset,2.30-inset
        m.box(a,a+w,d0,-.085,h0,h1,'brushed',scale=.2);m.box(b-w,b,d0,-.085,h0,h1,'brushed',scale=.2);m.box(a,b,d0,-.085,h0,h0+w,'brushed',scale=.2);m.box(a,b,d0,-.085,h1-w,h1,'brushed',scale=.2)
    for x in (-.52,.52):
        for h in (.40,2.25): rod(m,(x,-.122,h),(x,-.108,h),.008,'steel',8)
    for k in range(12): m.box(-.36+k*.065,-.33+k*.065,-.09,-.06,2.30,2.325,'car_dark',scale=.1)
    m.box(.48,.54,-.12,-.09,1.25,1.38,'steel',scale=.1)
    return m

def kiosk():
    """The slim platform screen on two stainless legs, vents above and below the picture,
    showing the same trains from either side."""
    m = Mesh()
    m.box(-.38, .38, -.055, .055, .58, 2.08, 'brushed', scale=.6)
    for s in (-1, 1):
        m.front(s * .060, -.325, .325, .76, 1.92, 'prop_screens', SCR['kiosk'], s)
        for h in (.64, 1.97):
            for k in range(18): m.box(-.32 + k * .038, -.30 + k * .038, s * .052, s * .062, h, h + .07, 'car_dark', scale=.15)
    for s in (-1, 1):
        m.box(s * .335 - .025, s * .335 + .025, -.075, .075, 0, 2.12, 'brushed', scale=.5)
        m.box(s * .335 - .055, s * .335 + .055, -.13, .13, 0, .025, 'brushed', scale=.3)
    m.box(-.38, .38, -.065, .065, 2.08, 2.13, 'car_dark', scale=.4)
    return m

def pillar():
    """The black Information post: a dark spine with the word up it and coloured slashes at
    the foot, and a map screen beside it, from the Lexington frame."""
    m = Mesh()
    m.box(-.40, -.22, -.07, .07, 0, 2.24, 'car_dark', scale=.5)
    for s in (-1, 1):
        m.front(s * .074, -.40, -.22, 0, 2.24, 'prop_screens', SCR['spine'], s)
    m.box(-.21, .42, -.055, .055, .48, 2.15, 'brushed', scale=.6)
    for s in (-1, 1): m.front(s * .060, -.18, .40, .52, 2.10, 'prop_screens', SCR['map'], s)
    m.box(.06, .16, -.065, .065, 0, .50, 'brushed', scale=.4)
    m.box(-.42, .30, -.14, .14, 0, .028, 'brushed', scale=.4)
    m.box(-.42, .44, -.08, .08, 2.20, 2.26, 'car_dark', scale=.4)
    return m

def bench():
    """The wooden platform bench, 2.4 long along d: a thick seat with no back, apron boards
    and a lower rail, dark pedestals, and steel dividers so nobody can lie down."""
    m = Mesh(); wood = (0, 0, 1, 1)
    for x0, x1 in ((-.31, -.04), (.04, .31)):       # two seat slabs with a shadow gap
        m.box(x0, x1, -1.20, 1.20, .43, .50, 'bench_wood', r=wood)
    m.box(-.035, .035, -1.20, 1.20, .47, .505, 'bench_wood', r=wood)
    for s in (-1, 1):
        m.box(s * .29 - .018, s * .29 + .018, -1.20, 1.20, .24, .44, 'bench_wood', r=wood)
        m.box(s * .27 - .015, s * .27 + .015, -1.16, 1.16, .10, .17, 'bench_wood', r=wood)
    for d in (-1.20, 1.20): m.box(-.31, .31, d - .018, d + .018, .24, .44, 'bench_wood', r=wood)
    for d in (-.92, 0., .92):
        m.box(-.24, .24, d - .07, d + .07, 0, .43, 'car_dark', scale=.5)
        m.box(-.28, .28, d - .10, d + .10, 0, .035, 'car_dark', scale=.4)
    for d in (-.60, 0., .60):       # divider loops
        pts = [(-.30, d, .50), (-.30, d, .66), (-.18, d, .72), (.18, d, .72), (.30, d, .66), (.30, d, .50)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .013, 'brushed', 8)
    return m

def fan():
    """The big platform fan: a cage just under a metre across, low enough for the Lexington ceiling."""
    m = Mesh(); c, R0 = 2.32, .44
    ring = lambda r, d, w, n=20: [rod(m, (r * math.cos(2 * math.pi * i / n), d, c + r * math.sin(2 * math.pi * i / n)), (r * math.cos(2 * math.pi * (i + 1) / n), d, c + r * math.sin(2 * math.pi * (i + 1) / n)), w, 'car_dark', 5) for i in range(n)]
    for d in (-.11, .11): ring(R0, d, .012); ring(R0 * .66, d * 1.25, .006, 16); ring(R0 * .33, d * 1.4, .006, 12)
    for i in range(20):
        a = 2 * math.pi * i / 20; x, h = math.cos(a), math.sin(a)
        for s in (-1, 1): rod(m, (R0 * x, s * .11, c + R0 * h), (.10 * x, s * .155, c + .10 * h), .005, 'car_dark', 4)
        if i % 5 == 0: rod(m, (R0 * x, -.11, c + R0 * h), (R0 * x, .11, c + R0 * h), .010, 'car_dark', 5)
    for i in range(4):
        a = 2 * math.pi * i / 4 + .4; u, v = V3((math.cos(a), 0, math.sin(a))), V3((-math.sin(a), 0, math.cos(a)))
        P = V3((0, 0, c)) + u * .09 - v * .085 + V3((0, .045, 0)); w = v * .19 + V3((0, -.09, 0)); q = [P, P + u * .34, P + u * .34 + w * 1.15, P + w]
        for k in (q, q[::-1]): m.poly(k, 'esc_steel', corners_uv((0, 0, .3, .2)))
    m.box(-.10, .10, -.10, .16, c - .10, c + .10, 'car_dark', scale=.4)
    for x in (-.46, .46): rod(m, (x, 0, c + .16), (x * .5, 0, 2.80), .014, 'steel', 6)
    return m

HARD = {'glass': reg(0, 0, 256, 384), 'mesh': reg(256, 0, 256, 384), 'shutter': reg(512, 0, 512, 384),
        'header': reg(0, 384, 512, 80), 'hoarding': reg(0, 464, 512, 280), 'door_a': reg(512, 384, 128, 320),
        'door_b': reg(640, 384, 128, 320), 'shop': reg(768, 384, 256, 320), 'tracks': reg(0, 744, 180, 280),
        'boarding': reg(180, 744, 332, 132), 'emergency': reg(180, 876, 150, 148), 'drain': reg(330, 876, 182, 148),
        'cabinet': reg(512, 704, 256, 320), 'cover': reg(768, 704, 256, 320)}

def elevator(top=3.49):
    """A glass and perforated-metal elevator shaft, 3.0 m across and 2.4 m deep. The doors
    face -d, with the big sidelight on the left and the call panel on the right, the way the
    L and Broadway elevators are built. The shaft runs past the header past the header, so a low
    mezzanine ceiling simply cuts it off where it should."""
    m = Mesh(); X, D = 1.50, 1.20
    m.box(-X - .03, X + .03, -D - .03, D + .03, 0, .07, 'car_dark', scale=.7)
    # sides and back: framed perforated panels, split by a mid rail
    for s in (-1, 1):
        for d0, d1 in ((-D, -.03), (.03, D)):
            for h0, h1 in ((.10, 1.04), (1.12, 2.28), (2.70, top)):
                m.side(s * X, d0 + .04, d1 - .04, h0, h1, 'prop_hardware', HARD['mesh'], s)
                m.side(s * (X - .035), d0 + .04, d1 - .04, h0, h1, 'car_dark', (0, 0, 1, 1), -s)
        for d in (-D, 0, D): m.box(s * X - .045, s * X + .045, d - .045, d + .045, 0, top, 'brushed', scale=.5)
        for h in (.07, 1.05, 2.28, 2.64): m.box(s * X - .035, s * X + .035, -D, D, h, h + .075, 'brushed', scale=.5)
    for x0, x1 in ((-X, -.52), (-.48, .48), (.52, X)):
        for h0, h1 in ((.10, 1.04), (1.12, 2.28), (2.70, top)): m.front(D, x0 + .04, x1 - .04, h0, h1, 'prop_hardware', HARD['mesh'], 1)
    for x in (-.50, .50): m.box(x - .045, x + .045, D - .045, D + .045, 0, top, 'brushed', scale=.5)
    for h in (.07, 1.05, 2.28, 2.64): m.box(-X, X, D - .035, D + .035, h, h + .075, 'brushed', scale=.5)
    m.box(-X, X, -D, D, top - .05, top, 'car_dark', scale=1)
    # the front
    m.box(-X - .04, X + .04, -D - .06, -D + .04, 2.32, 2.68, 'car_dark', scale=.6)
    m.front(-D - .066, -X, X, 2.34, 2.66, 'prop_hardware', HARD['header'], -1)
    m.front(-D, -X + .05, X - .05, 2.70, top, 'prop_hardware', HARD['mesh'], -1)
    for x in (-X + .02, -.52, .82, X - .02): m.box(x - .04, x + .04, -D - .04, -D + .05, 0, 2.34, 'brushed', scale=.5)
    m.box(-X, X, -D - .04, -D + .05, 2.26, 2.34, 'brushed', scale=.5); m.box(-X, X, -D - .04, -D + .05, 0, .08, 'brushed', scale=.5)
    for h0, h1 in ((.10, .66), (.76, 2.24)): m.front(-D + .01, -X + .08, -.58, h0, h1, 'prop_hardware', HARD['glass'], -1)
    m.box(-X, -.52, -D - .035, -D + .04, .66, .76, 'brushed', scale=.4)       # sidelight rail
    m.front(-D - .006, -.96, -.72, 1.38, 1.72, 'prop_hardware', reg(24, 524, 118, 132), -1)   # notice taped inside
    # doors, recessed a little, each with its narrow window and a kicked foot
    for x0, x1 in ((-.44, .135), (.165, .74)):
        m.box(x0, x1, -D + .055, -D + .10, .04, 2.26, 'brushed', scale=.7)
        c = (x0 + x1) / 2; m.front(-D + .048, c - .075, c + .075, .72, 1.86, 'prop_hardware', HARD['glass'], -1)
        m.box(x0 + .015, x1 - .015, -D + .040, -D + .058, .04, .24, 'car_dark', scale=.4)
    m.box(-.44, .74, -D + .02, -D + .10, 2.18, 2.28, 'car_dark', scale=.4)     # door track
    m.box(.03, .27, -D - .015, -D + .03, 2.02, 2.16, 'car_dark', scale=.3)
    m.front(-D - .020, .10, .20, 2.05, 2.13, 'prop_glow', GLOWS['blue'], -1)   # floor indicator
    # call panel, with the small window low down that both real ones have
    m.box(.88, 1.44, -D - .015, -D + .07, .08, 2.26, 'brushed', scale=.7)
    m.front(-D - .008, .96, 1.36, .14, .62, 'prop_hardware', HARD['glass'], -1)
    m.box(1.055, 1.265, -D - .055, -D - .01, .92, 1.42, 'brushed', scale=.3)
    for h, mat in ((1.28, 'car_dark'), (1.08, 'car_dark')): tube(m, (1.16, -D - .055, h), 'd', .032, -.022, mat, 12, cap=(mat, (0, 0, 1, 1)))
    m.front(-D - .058, 1.08, 1.24, 1.34, 1.40, 'prop_glow', GLOWS['blue'], -1)
    m.front(-D - .020, .96, 1.36, 1.58, 1.92, 'prop_hardware', reg(286, 518, 104, 118), -1)
    tube(m, (1.38, D - .12, 2.66), 'h', .018, top - 2.66, 'steel', 7)                 # conduit up the back corner
    return m


def ad_wide(which):
    m = Mesh(); r = reg(640, 512, 384, 208) if which == 0 else reg(640, 768, 384, 208)
    m.box(-1.38, 1.38, -.075, 0, .62, 2.18, 'car_dark', scale=.8)
    m.front(-.082, -1.29, 1.29, .71, 2.09, 'prop_screens', r, -1); m.front(-.090, -1.29, 1.29, .71, 2.09, 'glass', (0,0,1,1), -1)
    for inset,d0,w in ((0,-.108,.035),(.035,-.096,.024),(.059,-.104,.012)):
        a,b,h0,h1=-1.38+inset,1.38-inset,.62+inset,2.18-inset
        m.box(a,a+w,d0,-.075,h0,h1,'brushed',scale=.2);m.box(b-w,b,d0,-.075,h0,h1,'brushed',scale=.2);m.box(a,b,d0,-.075,h0,h0+w,'brushed',scale=.2);m.box(a,b,d0,-.075,h1-w,h1,'brushed',scale=.2)
    m.box(-.18, .18, -.06, -.02, .56, .63, 'car_dark', scale=.3)
    rod(m,(.12,-.04,.58),(.12,-.02,.30),.009,'car_dark',6)
    return m

def column_wrap():
    """A teal advertising sleeve over a mezzanine column, floor to the 3.0 m ceiling."""
    m = Mesh(); m.box(-.215, .215, -.175, .175, 0, 3.0, 'prop_screens', r=reg(352, 768, 160, 256), skip='h+h-')
    m.box(-.225, .225, -.185, .185, 0, .035, 'car_dark', scale=.4); return m

def high_turnstile():
    """A full-height turnstile: curved stainless cages either side of a three-wing rotor.
    People go through along d, and the whole thing is 1.55 m across and 2.28 m tall."""
    m = Mesh()
    for s in (-1, 1):
        # the cage curves round the rotor in plan, in horizontal bars
        pts = [(s * (.34 + .43 * math.sin(a)), -.72 * math.cos(a)) for a in [math.radians(v) for v in range(-82, 83, 13)]]
        for h in np.arange(.12, 2.26, .178):
            for a, b in zip(pts, pts[1:]): rod(m, (*a, h), (*b, h), .011, 'brushed', 6)
        for x, d in pts: tube(m, (x, d, .06), 'h', .014, 2.16, 'brushed', 7)
        for d in (-.76, .76):
            tube(m, (s * .38, d, 0), 'h', .035, 2.28, 'brushed', 10); m.box(s * .38 - .09, s * .38 + .09, d - .09, d + .09, 0, .025, 'car_dark', scale=.3)
        rod(m, (s * .38, -.76, 2.28), (s * .38, .76, 2.28), .020, 'brushed', 7)
    tube(m, (0, 0, 0), 'h', .045, 2.30, 'brushed', 12)
    m.box(-.34, .34, -.16, .16, 2.24, 2.34, 'brushed', scale=.4)               # head over the rotor
    m.box(-.20, .20, -.13, .13, 0, .06, 'car_dark', scale=.3)
    for k in range(3):
        a = math.radians(18 + k * 120); x, d = .58 * math.sin(a), -.58 * math.cos(a)
        for h in np.arange(.16, 2.20, .19): rod(m, (0, 0, h), (x, d, h), .0105, 'brushed', 6)
        tube(m, (x, d, .10), 'h', .013, 2.10, 'brushed', 7)
    m.box(.30, .52, -.86, -.70, .86, 1.18, 'car_dark', scale=.3)               # reader on the entry side
    m.front(-.866, .335, .485, .90, 1.14, 'prop_screens', SCR['reader'], -1)
    return m


def shutter():
    m=Mesh(); m.box(-1.60,1.60,-.07,0,2.24,2.62,'car_dark',scale=.8)
    tube(m,(0,-.09,2.22),'x',.11,1.58,'brushed',14); tube(m,(0,-.09,2.22),'x',.11,-1.58,'brushed',14)
    for h in np.arange(.14,2.16,.08): m.box(-1.50,1.50,-.062,-.030,h,h+.018,'steel',scale=.5)  # interlocked slat lips over a closed sheet
    m.front(-.030,-1.50,1.50,.04,2.18,'prop_hardware',HARD['shutter'],-1)
    for x in (-1.56,-.52,.52,1.56): m.box(x-.045,x+.045,-.10,0,0,2.24,'car_dark',scale=.5)
    m.box(-1.58,1.58,-.11,-.02,.02,.13,'steel',scale=.4)
    m.box(-.10,.10,-.14,-.10,.08,.20,'car_dark',scale=.2); m.box(-.035,.035,-.17,-.13,.0,.09,'steel',scale=.1)
    for x in (-1.3,1.3): m.box(x-.16,x+.16,-.09,-.07,.45,.75,'cream',scale=.2)
    return m

def storefront():
    """The same shop with its glass showing: dark shelves, a door at one end, no lettering."""
    m = Mesh()
    m.box(-1.60, 1.60, -.07, 0, 2.24, 2.62, 'prop_paint', r=PAINT['galv'])
    m.box(-1.60, 1.60, -.10, -.02, 2.16, 2.26, 'brushed', scale=.6)
    for x0, x1 in ((-1.50, -.56), (-.48, .48), (.56, 1.02)): m.front(-.030, x0, x1, .10, 2.16, 'prop_hardware', HARD['shop'], -1)
    m.front(-.045, 1.08, 1.50, .06, 2.16, 'prop_hardware', HARD['shop'], -1)   # glazed door
    for x in (-1.56, -.52, .52, 1.05, 1.56): m.box(x - .04, x + .04, -.085, 0, 0, 2.24, 'car_dark', scale=.5)
    m.box(-1.60, 1.05, -.085, 0, 0, .10, 'car_dark', scale=.6); tube(m, (1.14, -.10, .78), 'h', .013, .62, 'brushed', 8)
    return m

def hoarding():
    """3.6 m of blue construction hoarding with the hazard strip and notices, braced behind.
    The painted face looks toward -d."""
    m = Mesh()
    m.box(-1.80, 1.80, -.025, .025, .02, 2.26, 'car_dark', scale=.8)
    m.front(-.030, -1.80, 1.80, .02, 2.26, 'prop_hardware', HARD['hoarding'], -1)
    for x in (-1.72, -.90, 0, .90, 1.72): m.box(x - .035, x + .035, .025, .10, 0, 2.26, 'steel', scale=.5)
    m.box(-1.80, 1.80, -.06, .16, 0, .05, 'wood', scale=.6)
    for x in (-1.2, 1.2):
        rod(m, (x, .09, 1.85), (x, .78, .03), .024, 'steel', 7)
        ball(m, (x, .72, .06), (.24, .15, .075), 'prop_bags', reg(0, 0, 512, 256, (512, 512)), 12, 6, wobble=.08, seed=61 + int(x * 10), flat=.6)
    return m

def fence_circle():
    """2.7 m of the old fare-control fence: black bars, big circles in the upper half."""
    m = Mesh(); X = 1.35
    for h, w in ((.08, .05), (1.02, .035), (2.16, .05)): m.box(-X, X, -.025, .025, h, h + w, 'car_dark', scale=.6)
    for s in (-1, 1): m.box(s * X - .035, s * X + .035, -.045, .045, 0, 2.28, 'car_dark', scale=.5); ball(m, (s * X, 0, 2.31), (.05, .05, .05), 'car_dark', (0, 0, 1, 1), 10, 6)
    for k in range(25):
        x = -1.26 + k * .105; tube(m, (x, 0, .10), 'h', .010, 2.08, 'car_dark', 6)
    for c in (-1.005, -.335, .335, 1.005):
        pts = [(c + .295 * math.cos(2 * math.pi * j / 20), 0, 1.58 + .295 * math.sin(2 * math.pi * j / 20)) for j in range(21)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .014, 'car_dark', 6)
        pts = [(c + .13 * math.cos(2 * math.pi * j / 14), 0, 1.58 + .13 * math.sin(2 * math.pi * j / 14)) for j in range(15)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .009, 'car_dark', 5)
    for c in (-.67, 0, .67):       # half circles where the panels meet
        pts = [(c + .17 * math.cos(math.pi * j / 12), 0, 1.08 + .17 * math.sin(math.pi * j / 12)) for j in range(13)]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .011, 'car_dark', 5)
    return m

def service_door(which):
    """A grey service door in its frame, vents and stencilled label and all. Back at d 0."""
    m = Mesh()
    m.box(-.55, .55, -.06, 0, 0, 2.24, 'car_dark', scale=.5)
    m.front(-.066, -.47, .47, .02, 2.16, 'prop_hardware', HARD[which], -1)
    tube(m, (.38, -.09, .96), 'h', .011, .24, 'brushed', 8); m.box(-.55, .55, -.10, .02, 0, .025, 'steel', scale=.5)
    return m


def cabinet():
    m=Mesh(); m.box(-.42,.42,-.16,0,.38,1.92,'steel',scale=.7)
    m.box(-.40,.40,-.190,-.165,.42,1.88,'steel',scale=.5); m.front(-.194,-.36,.36,.48,1.82,'prop_hardware',HARD['cabinet'],-1)
    for a,b,h0,h1 in ((-.42,-.395,.38,1.92),(.395,.42,.38,1.92),(-.42,.42,1.885,1.92),(-.42,.42,.38,.415)): m.box(a,b,-.20,-.16,h0,h1,'brushed',scale=.2)
    for h in (.60,1.15,1.70): tube(m,(-.425,-.18,h),'h',.014,.12,'steel',8)
    m.box(.31,.39,-.22,-.19,1.08,1.22,'steel',scale=.1); rod(m,(.35,-.23,1.08),(.35,-.23,.94),.010,'brushed',7)
    m.box(-.45,.45,-.20,.01,1.92,1.97,'steel',scale=.5)
    for x,r in ((-.28,.022),(-.16,.017),(.22,.014)):
        tube(m,(x,-.07,1.94),'h',r+.012,.05,'brushed',6)
        pts=[(x,-.07,1.95),(x,-.07,2.65)]+[(x,-.07+.18*math.sin(a),2.65+.18*(1-math.cos(a))) for a in (.3,.7,1.1,1.57)]+[(x,.14,2.83)]
        for a,b in zip(pts,pts[1:]): rod(m,a,b,r,'steel',9)
    for k in range(10): m.box(-.30+k*.065,-.27+k*.065,-.195,-.18,.46,.52,'car_dark',scale=.1)
    return m

def cctv():
    """A camera dome on a short drop rod. The origin is at the dome, so h says where it hangs."""
    m = Mesh(); tube(m, (0, 0, .10), 'h', .014, .44, 'steel', 8); m.box(-.10, .10, -.10, .10, .52, .56, 'steel', scale=.3)
    tube(m, (0, 0, .045), 'h', .115, .065, 'brushed', 16)
    ball(m, (0, 0, .045), (.105, .105, .095), 'car_dark', (0, 0, 1, 1), 16, 8, squash_top=.25)
    ball(m, (.035, -.075, -.005), (.035, .020, .035), 'prop_hardware', HARD['glass'], 10, 6)
    return m, [(-1.5, 1.5, -1.5, 1.5, -2.6)]


def emergency():
    m=Mesh(); m.box(-.18,.18,-.09,0,1.18,1.64,'prop_paint',r=reg(30,290,40,40))
    m.box(-.165,.165,-.122,-.095,1.20,1.62,'prop_paint',r=reg(30,290,40,40)); m.front(-.126,-.14,.14,1.34,1.60,'prop_hardware',HARD['emergency'],-1)
    for h in (1.24,1.52): tube(m,(-.175,-.11,h),'h',.011,.09,'steel',8)
    m.box(.11,.16,-.145,-.12,1.36,1.46,'steel',scale=.1)
    tube(m,(0,-.13,1.27),'d',.035,-.025,'car_dark',12)
    for k in range(5): m.box(-.08+k*.04,-.06+k*.04,-.128,-.12,1.21,1.25,'car_dark',scale=.1)
    rod(m,(.12,-.04,1.64),(.12,-.04,2.65),.011,'steel',7); tube(m,(.12,-.04,1.64),'h',.020,.04,'brushed',6)
    m.box(-.10,.10,-.08,-.02,1.72,1.82,'prop_glow',r=GLOWS['blue'])
    return m

def boarding():
    """The blue Boarding Area sign, both faces, rods to a platform ceiling at h 3.49."""
    m = Mesh(); m.box(-.76, .76, -.035, .035, 2.20, 2.62, 'car_dark', scale=.5)
    for s in (-1, 1): m.front(s * .041, -.73, .73, 2.23, 2.59, 'prop_hardware', HARD['boarding'], s)
    hang(m, (-.52, .52), 2.62, 2.68); return m

def do_not_enter():
    """The red platform-end sign on its post, readable from either side."""
    m = Mesh(); tube(m, (0, 0, 0), 'h', .026, 1.44, 'car_dark', 10); m.box(-.14, .14, -.14, .14, 0, .03, 'car_dark', scale=.3)
    m.box(-.29, .29, -.018, .018, .66, 1.42, 'car_dark', scale=.4)
    for s in (-1, 1): m.front(s * .024, -.27, .27, .68, 1.40, 'prop_hardware', HARD['tracks'], s)
    return m

def drain():
    m = Mesh(); m.box(-.34, .34, -.17, .17, 0, .012, 'prop_hardware', r=reg(330, 876, 20, 20), faces={'h+': HARD['drain']})
    return m

def cover():
    m = Mesh(); m.box(-.38, .38, -.38, .38, 0, .012, 'prop_hardware', r=reg(330, 876, 20, 20), faces={'h+': HARD['cover']})
    return m

def red_recess():
    """The tall red frame with a dark slot in it that keeps turning up in the white walls."""
    m = Mesh(); m.box(-.08, .08, -.02, 0, .80, 2.12, 'dark', scale=.4)
    for x in (-.19, .07): m.box(x, x + .12, -.07, 0, .70, 2.22, 'red_steel', scale=.5)
    for h in (.70, 2.12): m.box(-.19, .19, -.07, 0, h, h + .10, 'red_steel', scale=.5)
    return m

def eagle():
    """A 1904 eagle plaque, proud of the wall on its gold back plate. Back at d 0."""
    m = Mesh(); m.box(-.40, .40, -.07, 0, 1.18, 2.26, 'car_dark', scale=.5)
    m.front(-.076, -.38, .38, 1.20, 2.24, 'prop_art', (0, 0, 1, 1), -1); return m

def tree():
    """A park tree in a square pit, trunk and a winter canopy of dark branches."""
    m = Mesh(); m.box(-.75, .75, -.75, .75, 0, .08, 'dark', scale=.6)
    tube(m, (0, 0, 0), 'h', .16, 2.6, 'wood', 10)
    for k in range(9):
        a = k * 2.4; rod(m, (0, 0, 2.2 + (k % 3) * .35), (1.5 * math.cos(a), 1.5 * math.sin(a), 3.6 + (k % 4) * .3), .045, 'wood', 6)
        rod(m, (1.5 * math.cos(a), 1.5 * math.sin(a), 3.6 + (k % 4) * .3), (2.3 * math.cos(a + .4), 2.3 * math.sin(a + .4), 4.6), .02, 'wood', 5)
    for k in range(42):   # leaf sprays on crossed quads, with sky through the gaps
        a = k * 2.4; c = (1.45 * math.cos(a) * (1 + .25 * math.sin(k * 3)), 1.45 * math.sin(a), 4.1 + (k % 7) * .24)
        for t in (0, 1.57, .78):
            u = (math.cos(a + t), math.sin(a + t), .25); m.quad((c[0]-u[0]*.75,c[1]-u[1]*.75,c[2]-.6),(u[0]*1.5,u[1]*1.5,.3),(0,0,1.2),'frame_leaves',((0,1),(1,0),(0,-1)))
    return m
def canopy():
    """The polygonal park kiosk: a dark green octagon on columns, sign bands, and a low dome."""
    m = Mesh(); G = IRON['green']
    pts = [(5.35 * math.cos(math.radians(15 + k * 30)), -2 + 5.35 * math.sin(math.radians(15 + k * 30))) for k in range(12)]
    for x, d in pts: tube(m, (x * .82, d, 0), 'h', .07, 3.1, 'entrance', 10, rr=G)
    for (x0, d0), (x1, d1) in zip(pts, pts[1:] + pts[:1]):
        rod(m, (x0, d0, 3.55), (x1, d1, 3.55), .07, 'entrance', 6, rr=G)
        rod(m, (x0, d0, 2.75), (x1, d1, 2.75), .045, 'entrance', 6, rr=G)
        rod(m, (0, -2, 3.9), (x0, d0, 3.55), .04, 'entrance', 6, rr=G)
        # sign band and roof panel as thin boxes along each side
        cx, cd = (x0 + x1) / 2, (d0 + d1) / 2; ln = math.hypot(x1 - x0, d1 - d0)
        for t in np.arange(-.45, .5, .16): rod(m, (cx + (x1 - x0) * t, cd + (d1 - d0) * t, 2.78), (cx + (x1 - x0) * t, cd + (d1 - d0) * t, 3.5), .025, 'entrance', 5, rr=G)
        m.poly([(x0, d0, 3.52), (x1, d1, 3.52), (0, -2, 4.15)], 'entrance', [(0, 0), (1, 0), (.5, .14)])
        m.poly([(x0, d0, 2.78), (x1, d1, 2.78), (x1, d1, 3.52), (x0, d0, 3.52)], 'entrance', [(0, 0), (1, 0), (1, .14), (0, .14)])
    m.box(-2.4, 2.4, .95, 1.08, 2.78, 3.42, 'entrance', r=IRON['black'], faces={'d+': IRON['subway']})
    m.box(-2.4, 2.4, -5.08, -4.95, 2.78, 3.42, 'entrance', r=IRON['black'])
    ball(m, (0, -2, 3.72), (2.6, 1.9, .55), 'entrance', G, 16, 8, squash_top=.5)
    tube(m, (0, -2, 4.2), 'h', .035, .45, 'entrance', 8, rr=G); ball(m, (0, -2, 4.7), (.12, .12, .12), 'entrance', G, 10, 7)
    return m

def bench_park():
    m = Mesh()
    for d in (-.28, -.08, .12, .32): m.box(-1.1, 1.1, d, d + .13, .45, .50, 'bench_wood', scale=.7)
    for h in (.68, .88): m.box(-1.1, 1.1, .42, .48, h, h + .13, 'bench_wood', scale=.7)
    for x in (-1.0, 1.0): m.box(x - .05, x + .05, -.35, .48, 0, .45, 'grass', scale=.5); m.box(x - .05, x + .05, .40, .48, .45, 1.02, 'grass', scale=.5)
    return m

def building_front():
    """A brick in-building entrance: teal band, triangular glass, retail glass and an elevator bay.
    Made-up lettering only, and the front faces -d."""
    m = Mesh()
    m.box(-7, 7, -.25, .25, 0, 7.5, 'street_front', scale=6)
    m.box(-5.2, 5.2, -.42, -.18, 3.15, 3.95, 'grass', scale=.8)
    for h in (3.32, 3.55, 3.78): m.box(-5.2, 5.2, -.46, -.40, h, h + .07, 'cream', scale=.5)
    m.box(-3.4, 3.4, -.34, -.20, 4.05, 5.7, 'booth_glass', scale=1.2)
    rod(m, (-3.4, -.38, 4.05), (0, -.38, 5.85), .07, 'grass', 6); rod(m, (0, -.38, 5.85), (3.4, -.38, 4.05), .07, 'grass', 6); rod(m, (-3.4, -.38, 4.05), (3.4, -.38, 4.05), .07, 'grass', 6)
    ball(m, (0, -.42, 6.25), (.22, .10, .22), 'prop_glow', GLOWS['tube'], 12, 8)
    for x0, x1 in ((-6.4, -3.8), (3.8, 6.4)): m.front(-.28, x0, x1, .25, 2.9, 'booth_glass', (0, 0, 1, 1), -1)
    m.box(-1.7, 1.7, -.30, -.22, 0, 3.1, 'dark', scale=.8)
    return m
def street_lamp():
    m = Mesh(); tube(m, (0, 0, 0), 'h', .055, 4.4, 'grass', 10); rod(m, (0, 0, 4.4), (1.5, 0, 4.75), .035, 'grass', 7); m.box(1.25, 1.85, -.14, .14, 4.62, 4.78, 'dark', scale=.4); m.box(1.32, 1.78, -.10, .10, 4.56, 4.63, 'prop_glow', r=GLOWS['tube'])
    return m
def planter():
    m = Mesh(); m.box(-1.1, 1.1, -.4, .4, 0, .55, 'dark', scale=.6)
    for k in range(9): ball(m, (-.9 + k * .22, (k % 3 - 1) * .16, .72), (.26, .24, .22), 'grass', (0, 0, 1, 1), 8, 6)
    return m
def hydrant():
    m = Mesh(); tube(m, (0, 0, 0), 'h', .13, .55, 'red_steel', 12); ball(m, (0, 0, .58), (.13, .13, .12), 'red_steel', (0, 0, 1, 1), 12, 7)
    for s in (-1, 1): tube(m, (s * .10, 0, .38), 'x', .075, s * .12, 'red_steel', 10)
    return m
def bike_rack():
    m = Mesh()
    for x in np.arange(-1.2, 1.3, .6):
        rod(m, (x, -.35, 0), (x, -.35, .8), .022, 'steel', 7); rod(m, (x, -.35, .8), (x, .35, .8), .022, 'steel', 7); rod(m, (x, .35, .8), (x, .35, 0), .022, 'steel', 7)
    return m

def car(color='steel', tall=False, cab=False):
    # A New York sedan, SUV or cab at real size: 4.8 m long, 1.88 wide, wheels 2.84 apart.
    # The front is toward +d. Wheels are their own piece, so the moving ones can turn.
    m = Mesh(); L = 2.40; H = 1.74 if tall else 1.46
    # Lower body swept through rounded sections, narrower and lower at the nose.
    shape = [(-.80, .15), (-.94, .27), (-.97, .52), (-.94, .74), (-.82, .87), (-.45, .92), (0, .93),
             (.45, .92), (.82, .87), (.94, .74), (.97, .52), (.94, .27), (.80, .15), (0, .12)]
    secs = []
    for d, wide, top in ((-L, .84, .78), (-2.24, .93, .86), (-1.75, .97, .90), (-.9, .98, .92), (0, .98, .92),
                         (.9, .97, .90), (1.65, .95, .86), (2.12, .91, .78), (L, .82, .66)):
        secs.append([(x * wide, d, .12 + (h - .12) * (top - .12) / .81) for x, h in shape])
    loft(m, secs, [(color, (0, 0, 1, 1), 1.4)] * len(shape), [s[0][1] for s in secs], caps=(color, (0, 0, 1, 1)), smooth=True)
    for s in (-1, 1):
        m.box(s * .94 - .015, s * .94 + .015, -2.05, 2.05, .17, .30, 'dark', scale=.5)       # road dirt low down
        for d in (-1.02, -.08, .92): m.box(s * .962 - .006, s * .962 + .006, d, d + .018, .30, .86, 'dark', scale=.2)  # door seams
        for d in (-.72, .22): m.box(s * .97 - .012, s * .97 + .012, d, d + .17, .76, .80, 'dark', scale=.2)        # handles
        for d in (-1.42, 1.42):  # wheel wells, with a lip
            ring = [(s * .955, d + .43 * math.cos(a), .34 + .43 * math.sin(a)) for a in [i * math.pi / 12 for i in range(25)]]
            m.capped(ring, 'dark', (0, 0, 1, 1), up=s > 0)
            pts = [(s * .975, d + .44 * math.cos(a), .34 + .44 * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]]
            for a, b in zip(pts, pts[1:]): rod(m, a, b, .018, color, 6)
        rod(m, (s * .84, .98, .94), (s * 1.02, 1.04, 1.00), .018, 'dark', 6)                  # mirrors
        m.box(s * 1.04 - .035, s * 1.04 + .035, .94, 1.10, .94, 1.10, color, scale=.2)
        m.box(s * 1.04 - .038, s * 1.04 + .038, .925, .945, .96, 1.08, 'booth_glass', scale=.2)
        if cab:
            for k in range(12): m.box(s * .976 - .005, s * .976 + .005, -1.2 + k * .20, -1.02 + k * .20, .58, .68, 'dark' if k % 2 else 'cream', scale=.15)
    # Inside, because the glass is glass: floor, dash, wheel, seats and a rear shelf.
    m.box(-.80, .80, -1.25, 1.20, .40, .50, 'dark', scale=.6)
    m.box(-.78, .78, .88, 1.18, .72, .94, 'car_dark', scale=.5)
    m.box(-.30, .30, 1.00, 1.10, .86, 1.00, 'prop_glow', r=GLOWS['blue'])
    pts = [(-.38 + .19 * math.cos(a), .82, .92 + .19 * math.sin(a)) for a in [i * math.pi / 8 for i in range(17)]]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .018, 'dark', 6)
    rod(m, (-.38, .82, .92), (-.38, .98, .86), .025, 'dark', 6)
    for x in (-.40, .40):
        m.box(x - .27, x + .27, -.02, .48, .52, .66, 'car_dark', scale=.4)
        m.box(x - .27, x + .27, -.14, -.02, .62, 1.18, 'car_dark', scale=.4)
        m.box(x - .15, x + .15, -.16, -.06, 1.20, 1.34, 'car_dark', scale=.3)
    m.box(-.74, .74, -1.18, -.72, .52, .68, 'car_dark', scale=.4); m.box(-.74, .74, -1.30, -1.16, .64, 1.16, 'car_dark', scale=.4)
    if cab: m.box(-.76, .76, -.34, -.30, .55, 1.36, 'booth_glass', scale=.6)                  # the partition
    # Glasshouse. An SUV keeps its roof to the back; a sedan falls away.
    roof_back, roof_front = (-1.95, .55) if tall else (-.95, .45)
    base_back, base_front = (-2.08, 1.22) if tall else (-1.55, 1.22)
    for s in (-1, 1):
        w = .82
        m.poly([(s * w, base_back, .88), (s * w, base_front, .88), (s * .74, roof_front, H - .04), (s * .74, roof_back, H - .04)] if s > 0 else
               [(s * w, base_front, .88), (s * w, base_back, .88), (s * .74, roof_back, H - .04), (s * .74, roof_front, H - .04)], 'glass', [(0, 0), (1, 0), (1, 1), (0, 1)]); m.poly(m.p[-1][0], 'decal_car_glass', [(0, 0), (1, 0), (1, 1), (0, 1)])
        for d0, d1 in ((base_front, roof_front), (.05, .05), (base_back, roof_back)): rod(m, (s * .83, d0, .87), (s * .75, d1, H - .02), .035, color, 7)
        m.box(s * .83 - .02, s * .83 + .02, base_back, base_front, .86, .90, 'dark', scale=.3)
    m.poly([(-.80, base_front, .88), (.80, base_front, .88), (.72, roof_front, H - .04), (-.72, roof_front, H - .04)], 'glass', [(0, 0), (1, 0), (1, 1), (0, 1)]); m.poly(m.p[-1][0], 'decal_car_glass', [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.poly([(.80, base_back, .88), (-.80, base_back, .88), (-.72, roof_back, H - .04), (.72, roof_back, H - .04)], 'glass', [(0, 0), (1, 0), (1, 1), (0, 1)]); m.poly(m.p[-1][0], 'decal_car_glass', [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.box(-.74, .74, roof_back - .04, roof_front + .04, H - .055, H, color, scale=.8)
    if tall:
        for s in (-1, 1): rod(m, (s * .62, -1.85, H + .035), (s * .62, .45, H + .035), .018, 'dark', 6)
    # Faces: grille, lamps with lenses in them, plates, bumpers and an exhaust.
    m.box(-.84, .84, L - .03, L + .05, .20, .46, 'dark', scale=.4); m.box(-.84, .84, -L - .05, -L + .03, .22, .50, 'dark', scale=.4)
    m.box(-.46, .46, L + .015, L + .065, .46, .64, 'car_dark', scale=.3)
    for k in range(7): m.box(-.42 + k * .14, -.38 + k * .14, L + .06, L + .075, .48, .62, 'steel', scale=.15)
    for s in (-1, 1):
        m.box(s * .66 - .20, s * .66 + .20, L + .01, L + .07, .56, .72, 'booth_glass', scale=.25)
        for dx in (-.09, .08): tube(m, (s * .66 + dx, L + .075, .64), 'd', .055, .025, 'prop_glow', 12, rr=GLOWS['tube'], cap=('prop_glow', GLOWS['tube']))
        m.box(s * .66 - .21, s * .66 + .21, L + .065, L + .085, .70, .735, 'prop_glow', r=GLOWS['tube'])
        m.box(s * .64 - .22, s * .64 + .22, -L - .075, -L - .015, .66, .80, 'red_steel', scale=.25)
    for d, face in ((L + .06, 1), (-L - .06, -1)):
        m.front(d, -.17, .17, .30, .47, 'cream', (0, 0, 1, 1), face)
        m.front(d + face * .008, -.15, .15, .43, .465, 'navy', (0, 0, 1, 1), face)
        for k in range(5): m.front(d + face * .008, -.12 + k * .055, -.09 + k * .055, .34, .41, 'navy', (0, 0, 1, 1), face)
    tube(m, (.58, -L - .08, .18), 'd', .035, .12, 'steel', 10)
    m.quad((-.98, -L - .08, .012), (1.96, 0, 0), (0, 2 * L + .16, 0), 'dark', ((0, 0), (1, 0), (0, 1)))
    if cab:
        m.box(-.34, .34, -.10, .30, H, H + .17, 'taxi', r=(0, 0, 1, 1))
        m.box(-.10, .10, .02, .18, H + .17, H + .21, 'prop_glow', r=GLOWS['tube'])
    return m
def traffic_light():
    m = Mesh(); tube(m, (0, 0, 0), 'h', .055, 4.6, 'grass', 10); rod(m, (0, 0, 4.6), (2.6, 0, 4.9), .04, 'grass', 7)
    for x in (1.2, 2.4):
        m.box(x - .16, x + .16, -.12, .12, 3.75, 4.75, 'dark', scale=.4)
        for h, c in ((4.55, 'red_steel'), (4.25, 'ochre'), (3.95, 'grass')): ball(m, (x, -.14, h), (.10, .04, .10), c, (0, 0, 1, 1), 10, 7)
    m.box(-.28, .28, -.06, .06, 3.1, 3.45, 'grass', scale=.5)
    return m

def emergency_gate():
    m = Mesh(); m.box(-.75,-.68,-.05,.05,0,2.2,'car_dark',scale=.4); m.box(.68,.75,-.05,.05,0,2.2,'car_dark',scale=.4)
    for k in range(13): tube(m,(-.66+k*.11,0,.08),'h',.011,2.05,'car_dark',6)
    for h in (.08,1.05,2.12): m.box(-.7,.7,-.035,.035,h,h+.06,'car_dark',scale=.4)
    m.box(.42,.68,-.09,.09,.95,1.18,'red_steel',scale=.3)
    return m


def case_prop(w=1.2,h=1.8,m='map'):
    msh=Mesh(); msh.box(-w/2,w/2,-.045,.06,.1,h,'car_dark',scale=.5)
    msh.front(-.052,-w/2+.075,w/2-.075,.185,h-.085,m,(0,0,1,1),-1); msh.front(-.066,-w/2+.075,w/2-.075,.185,h-.085,'glass',(0,0,1,1),-1)
    for inset,d0,t in ((0,-.082,.035),(.035,-.070,.026),(.061,-.078,.012)):
        a,b,h0,h1=-w/2+inset,w/2-inset,.1+inset,h-inset
        msh.box(a,a+t,d0,-.045,h0,h1,'brushed',scale=.2);msh.box(b-t,b,d0,-.045,h0,h1,'brushed',scale=.2);msh.box(a,b,d0,-.045,h0,h0+t,'brushed',scale=.2);msh.box(a,b,d0,-.045,h1-t,h1,'brushed',scale=.2)
    for hh in (.35,h/2,h-.3): tube(msh,(-w/2-.005,-.06,hh),'h',.013,.12,'steel',8)
    msh.box(w/2-.07,w/2-.01,-.09,-.06,h/2-.07,h/2+.07,'steel',scale=.1)
    return msh

def rack():
    m=Mesh()
    for x in (-.55,.55): m.box(x-.03,x+.03,-.25,.25,0,1.1,'car_dark',scale=.4)
    for h in (.25,.6,.95): m.box(-.6,.6,-.28,.25,h,h+.05,'steel',scale=.4)
    return m
def plaque():
    m=Mesh(); m.box(-.18,.18,-.02,.02,1.2,1.55,'dark',scale=.3); m.front(-.03,-.14,.14,1.25,1.5,'prop_art',(0,0,.25,.25),-1); return m

def police_window():
    m=Mesh()
    for c in (-1.05,1.05):
        m.box(c-1,c+1,-.06,.04,.95,2.15,'slate',scale=.5); m.front(-.07,c-.92,c+.92,1.03,2.07,'police',(0,.5,1,1),-1)
        m.box(c-.035,c+.035,-.09,-.05,.95,2.15,'slate',scale=.3); m.box(c-1,c+1,-.09,-.05,1.52,1.59,'slate',scale=.3)
    return m
def police_barrier():
    m=Mesh()
    for x in (-1.05,1.05): tube(m,(x,0,0),'h',.025,1.1,'steel',8); m.box(x-.3,x+.3,-.25,.25,0,.04,'steel',scale=.4)
    rod(m,(-1.05,0,1.08),(1.05,0,1.08),.02,'steel',7); m.box(-1.0,1.0,-.035,.035,.30,1.02,'police',r=(0,0,1,.5))
    return m
def newspaper_box():
    m=Mesh(); m.box(-.32,.32,-.25,.25,0,1.05,'navy',scale=.5); m.front(-.27,-.24,.24,.62,.98,'booth_glass',(0,0,1,1),-1); m.box(-.24,.24,-.28,-.24,.45,.52,'dark',scale=.3); return m


def plain_door():
    # Inset 12 cm into a real opening the wall leaves for it: tile return round the
    # hole, dark threshold, steel frame at the back, nothing sticking out.
    m = Mesh(); o = .12
    for a, b in ((-.58, -.55), (.55, .58)): m.box(a, b, 0, o, 0, 2.27, 'cream', scale=.3)
    m.box(-.58, .58, 0, o, 2.24, 2.27, 'cream', scale=.3)
    m.box(-.58, .58, -.02, o, 0, .025, 'car_dark', scale=.3)
    m.box(-.55, .55, o - .035, o, 0, 2.24, 'car_dark', scale=.5)
    for a, b, h0, h1 in ((-.50, -.47, 0, 2.20), (.47, .50, 0, 2.20), (-.50, .50, 2.16, 2.20)): m.box(a, b, o - .040, o - .025, h0, h1, 'steel', scale=.2)
    m.box(-.47, .47, o - .068, o - .025, .025, 2.16, 'cream', scale=.9)
    for a, b, h0, h1 in ((-.40, -.36, .55, 1.95), (.36, .40, .55, 1.95), (-.40, .40, 1.91, 1.95), (-.40, .40, .55, .59)): m.box(a, b, o - .078, o - .066, h0, h1, 'steel', scale=.2)
    for h in np.arange(.16, .44, .032): m.box(-.27, .27, o - .082, o - .064, h, h + .013, 'car_dark', scale=.2)
    m.box(-.47, .47, o - .076, o - .064, .025, .14, 'brushed', scale=.3)
    for h in (.35, 1.1, 1.85): tube(m, (-.485, o - .07, h), 'h', .014, .13, 'steel', 8)
    m.box(.34, .45, o - .085, o - .065, .92, 1.10, 'brushed', scale=.2); rod(m, (.39, o - .12, 1.01), (.24, o - .12, 1.01), .011, 'brushed', 8)
    m.box(-.30, .05, o - .10, o - .06, 2.02, 2.13, 'steel', scale=.2); rod(m, (.0, o - .08, 2.08), (.34, o - .05, 2.18), .008, 'steel', 6)
    m.box(-.18, .18, o - .078, o - .068, 1.62, 1.78, 'car_dark', scale=.2)
    return m

def info_totem():
    m=Mesh(); m.box(-.10,.10,-.375,.375,0,2.2,'car_dark',scale=.5)
    for s in (-1,1): m.front(s*.38,-.10,.10,0,2.2,'info_totem',(0,0,1,1),s); m.side(s*.105,-.30,.30,.9,1.9,'prop_screens',SCR['map'],s)
    return m

def sign_prop(m,w=.42,h=.62,z=1.25):
    x=Mesh(); x.box(-w/2,w/2,-.025,0,z,z+h,'dark',scale=.3); x.front(-.03,-w/2+.02,w/2-.02,z+.02,z+h-.02,m,(0,0,1,1),-1); return x


def bench_lex():
    m=Mesh()
    for s in (-1,1):
        for i in range(4): m.box(min(s*(.045+i*.075)-.030,s*(.045+i*.075)+.030),max(s*(.045+i*.075)-.030,s*(.045+i*.075)+.030),-1.3,1.3,.445,.50,'bench_wood',r=(0,0,1,1))
    for h in (.68,.84): m.box(-.014,.014,-1.3,1.3,h,h+.10,'bench_wood',r=(0,0,1,1))  # central back both sides sit against
    for d in (-1.22,-.62,0,.62,1.22):
        rod(m,(0,d,.46),(0,d,.96),.018,'car_dark',8)
        for s in (-1,1): rod(m,(s*.30,d,0),(s*.30,d,.46),.022,'car_dark',8); rod(m,(s*.30,d,.46),(s*.04,d,.46),.018,'car_dark',7)
        m.box(-.32,.32,d-.05,d+.05,0,.035,'car_dark',scale=.3)
        if abs(d)<1: 
            for s in (-1,1): rod(m,(s*.30,d,.50),(s*.30,d,.68),.012,'brushed',7); rod(m,(s*.30,d,.68),(s*.06,d,.72),.012,'brushed',7)
    return m


def bench_bway():
    m=Mesh()
    for i in range(7): m.box(-.27+i*.09-.036,-.27+i*.09+.036,-1.2,1.2,.445,.50,'bench_wood',r=(0,0,1,1))
    for d in (-1.05,0,1.05):
        for s in (-1,1): rod(m,(s*.27,d,0),(s*.27,d,.46),.024,'car_dark',8)
        rod(m,(-.27,d,.42),(.27,d,.42),.018,'car_dark',7); m.box(-.30,.30,d-.06,d+.06,0,.035,'car_dark',scale=.3)
    for d in (-.6,.6):
        pts=[(-.29,d,.50),(-.29,d,.67),(-.15,d,.72),(.15,d,.72),(.29,d,.67),(.29,d,.50)]
        for a,b in zip(pts,pts[1:]): rod(m,a,b,.013,'brushed',8)
    return m

def low_door():
    m=Mesh(); m.box(-.5,.5,-.06,0,0,1.15,'steel',scale=.6)
    for h in (.2,.95): m.box(-.55,-.46,-.09,-.03,h,h+.12,'dark',scale=.3)
    m.box(-.18,.18,-.09,-.06,.72,.92,'dark',scale=.3); m.box(.34,.43,-.10,-.06,.55,.63,'dark',scale=.3); return m

def old_exit():
    m=Mesh(); m.box(-.95,.95,-.05,0,1.0,1.95,'red_steel',scale=.6); m.front(-.06,-.86,.86,1.08,1.87,'wall_old',(0,0,1,1),-1); m.front(-.09,-.86,-.05,1.62,1.87,'old_exit',(0,0,1,1),-1); return m
def folding_gate():
    """The yellow gate that gets pulled across an elevator that is out of service: two posts on feet and a lattice between them."""
    m = Mesh()
    for x in (-.78, .78): m.box(x - .035, x + .035, -.035, .035, .04, 1.05, 'ochre', scale=.5); m.box(x - .05, x + .05, -.26, .26, 0, .05, 'ochre', scale=.5)
    for k in range(6):
        x = -.75 + k * .25
        for a, b in ((.18, .96), (.96, .18)): rod(m, (x, -.012 if a < b else .012, a), (x + .25, -.012 if a < b else .012, b), .014, 'ochre', 6)
    return m

def glass_case():
    m=Mesh(); m.box(-.475,.475,-.055,0,.75,1.95,'car_dark',scale=.5)
    m.front(-.062,-.40,.40,.82,1.88,'cream',(0,0,1,1),-1); m.front(-.068,-.25,.25,.98,1.72,'notice',(0,0,.25,1),-1); m.front(-.082,-.40,.40,.82,1.88,'glass',(0,0,1,1),-1)
    for inset,d0,t in ((0,-.098,.035),(.035,-.086,.024),(.059,-.094,.012)):
        a,b,h0,h1=-.475+inset,.475-inset,.75+inset,1.95-inset
        m.box(a,a+t,d0,-.055,h0,h1,'brushed',scale=.2);m.box(b-t,b,d0,-.055,h0,h1,'brushed',scale=.2);m.box(a,b,d0,-.055,h0,h0+t,'brushed',scale=.2);m.box(a,b,d0,-.055,h1-t,h1,'brushed',scale=.2)
    for h in (.9,1.35,1.8): tube(m,(-.48,-.07,h),'h',.012,.10,'steel',8)
    m.box(.40,.46,-.105,-.08,1.28,1.42,'steel',scale=.1)
    return m

def sprinkler_case():
    """A coil of red hose in a glass-fronted cabinet, and the two valves under it."""
    m = Mesh(); m.box(-.55, .55, -.16, 0, 1.0, 1.8, 'steel', scale=.5); m.box(-.49, .49, -.168, -.14, 1.06, 1.74, 'dark', scale=.5)
    for r in (.14, .21, .28):
        pts = [(r * 1.5 * math.cos(a), -.185, 1.4 + r * math.sin(a)) for a in [i * math.pi / 8 for i in range(17)]]
        for a, b in zip(pts, pts[1:]): rod(m, a, b, .030, 'red_steel', 6)
    for x in (-.25, .25):
        m.box(x - .045, x + .045, -.12, 0, .62, .84, 'red_steel', scale=.4); ring = [(x + .10 * math.cos(a), -.17, .73 + .10 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]]
        for a, b in zip(ring, ring[1:]): rod(m, a, b, .014, 'red_steel', 5)
        rod(m, (x, -.17, .73), (x, -.10, .73), .018, 'steel', 6); [rod(m, (x, -.17, .73), (x + .10 * math.cos(a), -.17, .73 + .10 * math.sin(a)), .009, 'red_steel', 4) for a in (.5, 2.6, 4.7)]
    return m


def bar_gate():
    m=Mesh()
    for s in (-1,1): m.box(s*1.15-.04,s*1.15+.04,-.05,.05,0,2.16,'car_dark',scale=.4); ball(m,(s*1.15,0,2.19),(.05,.05,.05),'car_dark',(0,0,1,1),10,6)
    for k in range(19): x=-1.08+k*.12; tube(m,(x,0,.06),'h',.013,2.02,'car_dark',8); ball(m,(x,0,2.10),(.018,.018,.018),'car_dark',(0,0,1,1),7,5)
    for h in (.08,1.02,2.02): m.box(-1.15,1.15,-.032,.032,h,h+.065,'car_dark',scale=.4)
    for h in (.35,1.15,1.85): tube(m,(-1.16,0,h),'h',.028,.16,'steel',9)
    m.box(.92,1.13,-.07,-.035,.92,1.22,'steel',scale=.2); tube(m,(1.02,-.09,1.07),'d',.035,-.03,'brushed',12)
    tube(m,(.98,-.04,.055),'d',.055,.08,'prop_rubber',12); m.box(.94,1.02,-.02,.02,.07,.17,'car_dark',scale=.2)
    return m

def dome_cam():
    m=Mesh(); tube(m,(0,0,-.08),'h',.025,.08,'cream',8); tube(m,(0,0,-.14),'h',.11,.07,'cream',16); ball(m,(0,0,-.14),(.10,.10,.09),'car_dark',(0,0,1,1),16,8); return m

def lintel():
    m=Mesh(); m.front(-.03,-.5,.5,2.1,2.4,'lintel',(0,0,1,1),-1); return m
def column_help():
    m=Mesh(); m.box(-.175,.175,-.10,0,0,1.8,'steel',scale=.5); m.box(-.175,.175,-.11,0,1.8,2.2,'prop_glow',r=GLOWS['blue']); return m

def high_turnstile_2():
    m=Mesh()
    for dx in (-1.55,0):
        q=high_turnstile(); m.p += [([V3((a[0]+dx,a[1],a[2])) for a in pts],mat,uv,n) for pts,mat,uv,n in q.p]
    for k in range(9): x=.82+k*.11; m.box(x-.02,x+.02,-.03,.03,0,2.1,'car_dark',scale=.5)
    for h in (.05,1.0,2.03): m.box(.78,1.73,-.05,.05,h,h+.07,'car_dark',scale=.5)
    return m

def pier_face():
    m=Mesh(); m.front(-.03,-.75,.75,0,2.6,'pier_face',(0,0,1,1),-1); return m
def disc_unit():
    m=Mesh(); m.box(-.45,.45,-.18,.18,-.18,0,'cream',scale=.6)
    for x in (-.3,0,.3): tube(m,(x,0,-.22),'h',.09,.04,'cream',16)
    return m
def round_mirror():
    m=Mesh(); rod(m,(0,0,2.2),(0,-.35,2.2),.025,'steel',7); ring=[(.275*math.cos(a),-.36,2.2+.275*math.sin(a)) for a in [i*math.pi/10 for i in range(21)]]; m.capped(ring,'cream',(0,0,1,1),up=False); m.capped(ring[::-1],'cream',(0,0,1,1),up=True); return m
def kiosk_street():
    m=Mesh(); m.box(-.5,.5,-.15,.15,0,2.9,'steel',scale=.7)
    for s in (-1,1): m.front(s*.16,-.42,.42,.35,2.65,'ads',(0,0,.25,.5),s)
    return m
def bike():
    m=Mesh()
    for d in (-.62,.62):
        pts=[(0,d+.34*math.cos(a),.34+.34*math.sin(a)) for a in [i*math.pi/10 for i in range(21)]]
        for a,b in zip(pts,pts[1:]): rod(m,a,b,.018,'dark',5)
    for a,b in (((0,-.62,.34),(0,-.1,.38)),((0,-.1,.38),(0,.45,.92)),((0,.45,.92),(0,.62,.34)),((0,-.1,.38),(0,-.35,.95)),((0,-.35,.95),(0,.45,.92)),((0,-.62,.34),(0,-.35,.95))): rod(m,a,b,.02,'navy',6)
    m.box(-.09,.09,-.48,-.25,.95,1.02,'dark',scale=.3); rod(m,(-.28,.48,1.02),(.28,.48,1.02),.018,'dark',6); return m

BUILD = {'fan': fan, 'escalator': escalator, 'escalator_step': escalator_step, 'clock': clock, 'zebra': zebra, 'bin': bin_, 'bags': bags, 'barrier': barrier, 'wet_floor': wet_floor, 'machine': machine, 'help': help_point, 'booth': booth, 'plywood': plywood, 'newsstand': newsstand, 'rat': rat, 'turnstile': turnstile, 'turnstile_end': turnstile_end, 'cage': cage, 'ad_0': lambda: ad_panel('ad_0'), 'ad_1': lambda: ad_panel('ad_1'), 'ad_2': lambda: ad_panel('ad_2'), 'dark_case_0': lambda: ad_panel('ad_0'), 'dark_case_1': lambda: ad_panel('ad_1'), 'dark_case_2': lambda: ad_panel('ad_2'), 'dark_case_3': lambda: ad_panel('ad_0'), 'kiosk': kiosk, 'pillar': pillar, 'bench': bench, 'elevator': elevator, 'elevator_bway': lambda: elevator(3.08), 'ad_wide_0': lambda: ad_wide(0), 'ad_wide_1': lambda: ad_wide(1),
         'column_wrap': column_wrap, 'high_turnstile': high_turnstile, 'shutter': shutter, 'storefront': storefront,
         'hoarding': hoarding, 'fence_circle': fence_circle, 'door_a': lambda: service_door('door_a'),
         'door_b': lambda: service_door('door_b'), 'cabinet': cabinet, 'cctv': cctv, 'emergency': emergency,
         'boarding': boarding, 'do_not_enter': do_not_enter, 'drain': drain, 'cover': cover, 'red_recess': red_recess, 'eagle': eagle, 'tree': tree, 'canopy': canopy, 'bench_park': bench_park, 'building_front': building_front, 'street_lamp': street_lamp, 'planter': planter, 'hydrant': hydrant, 'bike_rack': bike_rack, 'car_dark2': lambda: car('steel'), 'car_red': lambda: car('red_steel'), 'car_taxi': lambda: car('ochre',cab=True), 'car_white': lambda: car('cream'), 'car_blue': lambda: car('navy'), 'car_suv': lambda: car('cream', True), 'traffic_light': traffic_light, 'emergency_gate': emergency_gate, 'escalator_long': lambda: escalator(8.03), 'map_case': case_prop, 'notice_case': lambda: case_prop(1.6,1.9,'notice'), 'newspaper_rack': rack, 'plaque': plaque, 'mirror': lambda: case_prop(.7,1.6,'booth_glass'), 'police_window': police_window, 'police_barrier': police_barrier, 'newspaper_box': newspaper_box, 'plain_door': plain_door, 'red_strip': red_recess, 'info_totem': info_totem, 'stand_clear': lambda: sign_prop('stand_clear', .32, .56, 1.03), 'glass_case': glass_case, 'tablet14': lambda: sign_prop('tablet14', .31, .27, 2.265), 'bench_lex': bench_lex, 'bench_bway': bench_bway, 'low_door': low_door, 'old_exit': old_exit, 'folding_gate': folding_gate, 'sprinkler_case': sprinkler_case, 'bar_gate': bar_gate, 'dome_cam': dome_cam, 'lintel': lintel, 'column_help': column_help, 'high_turnstile_2': high_turnstile_2, 'pier_face': pier_face, 'disc_unit': disc_unit, 'round_mirror': round_mirror, 'kiosk_street': kiosk_street, 'bike': bike}
missing = set(ONLY) - set(BUILD) - {'none of them'}   # which is how tools/things.py asks for the workshop without the props
if missing: sys.exit('nothing here is called ' + ' '.join(sorted(missing)))
for name, fn in BUILD.items():
    if ONLY and name not in ONLY: continue
    got = fn(); mesh, floors = got if isinstance(got, tuple) else (got, None)
    write_prop(name, mesh, floors)

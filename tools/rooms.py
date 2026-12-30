# Building and lighting rooms in Blender: rectangles in, one .room file out.
import bpy, math, os, struct, sys, time
import numpy as np
T0 = time.time(); V = lambda *a: np.array(a, 'f8')

class Room:
    """Rectangles with a material, plus where the light is measured for people."""
    def __init__(self, density=.72): self.q = []; self.density = density; self.other = {}   # which triangle each triangle was cut apart from
    def quad(self, P, U, W, m, uv, den=40): self.q.append((V(*P), V(*U), V(*W), m, [V(*x) for x in uv], den * self.density))
    def tri(self, A, B, C, m, uv, den=40): self.quad(A, V(*B) - V(*A), V(*C) - V(*A), m + '*', (uv[0], V(*uv[1]) - V(*uv[0]), V(*uv[2]) - V(*uv[0])), den)   # half a rectangle, with the picture given at each corner
    def face(self, A, B, C, D, m, uv, den=40):
        """Any four corners in order.  One rectangle if they make one, or two triangles."""
        A, B, C, D = (V(*p) for p in (A, B, C, D)); a, b, c, d = (V(*p) for p in uv)
        if np.abs(A + C - B - D).max() < .003: self.quad(A, B - A, D - A, m, (a, b - a, d - a), den)
        else: r = getattr(self, 'room', self); n = len(r.q); self.tri(A, B, D, m, (a, b, d), den); self.tri(C, D, B, m, (c, d, b), den); r.other[n], r.other[n + 1] = n + 1, n
    def box(self, x0, x1, d0, d1, h0, h1, m, s=1.0, skip='', den=30):
        a, b, c = x1 - x0, d1 - d0, h1 - h0
        f = {'x+': ((x1, d0, h0), (0, b, 0), (0, 0, c), b, c), 'x-': ((x0, d1, h0), (0, -b, 0), (0, 0, c), b, c), 'd+': ((x1, d1, h0), (-a, 0, 0), (0, 0, c), a, c), 'd-': ((x0, d0, h0), (a, 0, 0), (0, 0, c), a, c), 'h+': ((x0, d0, h1), (a, 0, 0), (0, b, 0), a, b), 'h-': ((x0, d1, h0), (a, 0, 0), (0, -b, 0), a, b)}
        for k, (P, U, W, u, w) in f.items():
            if k not in skip: o = (P[0] * .37 + P[1] * .23) % 1; self.quad(P, U, W, m, ((o, w / s), (u / s, 0), (0, -w / s)), den)
    def tube(self, c, ax, r, ln, m, n=8, den=24, s=.6):
        e = {'d': (V(1, 0, 0), V(0, 0, 1), V(0, 1, 0)), 'h': (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)), 'x': (V(0, 1, 0), V(0, 0, 1), V(1, 0, 0))}[ax]
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = e[0] * math.cos(a) * r + e[1] * math.sin(a) * r; q = e[0] * math.cos(b) * r + e[1] * math.sin(b) * r; W = e[2] * ln; U = q - p
            if np.dot(np.cross(U, W), p + q) > 0: self.quad(V(*c) + p, U, W, m, ((i / n, 0), (1 / n, 0), (0, ln / s)), den)
            else: self.quad(V(*c) + q, -U, W, m, ((i / n, 0), (1 / n, 0), (0, ln / s)), den)

    def rod(self, p, q, r, m, n=7, den=20):
        """A bar between any two points."""
        p, q = V(*p), V(*q); a = (q - p) / np.linalg.norm(q - p); e = np.cross(a, V(0, 0, 1) if abs(a[2]) < .9 else V(1, 0, 0)); e /= np.linalg.norm(e); f = np.cross(a, e)
        for i in range(n):
            g, k = (e * math.cos(t) * r + f * math.sin(t) * r for t in (2 * math.pi * i / n, 2 * math.pi * (i + 1) / n)); self.quad(p + g, k - g, q - p, m, ((i / n, 0), (1 / n, 0), (0, np.linalg.norm(q - p) / .6)), den)

    def pack(self, AW):
        up = lambda v: (max(2, math.ceil(v)) + 5) // 4 * 4  # whole blocks, with a border
        items = sorted(((up(np.linalg.norm(q[2]) * q[5]), min(AW, up(np.linalg.norm(q[1]) * q[5])), i) for i, q in enumerate(self.q)), reverse=True)
        self.rect = {}; x = y = sh = 0
        for h, w, i in items:
            if x + w > AW: y += sh; x = 0; sh = 0
            if sh == 0: sh = h
            self.rect[i] = (x, y, w, h); x += w
        self.size = (AW, (y + sh + 3) // 4 * 4); print('rectangles', len(self.q), 'light picture', self.size, flush=True)

class Part(Room):
    """The same tools, but standing somewhere else in the room and turned by quarter turns."""
    def __init__(self, room, x=0, d=0, h=0, turn=0): self.room = room; self.o = V(x, d, h); self.c, self.s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn % 4]; self.climb = 0.; self.density = room.density
    def spin(self, a): return V(a[0] * self.c - a[1] * self.s, a[0] * self.s + a[1] * self.c, a[2])
    def quad(self, P, U, W, m, uv, den=40): self.room.quad(self.o + self.spin(P), self.spin(U), self.spin(W), m, uv, den)
    def put(self, x, d, h=0.): return self.o + self.spin((x, d, h))                                   # where that is in the station
    def back(self, x, d): a, b = x - self.o[0], d - self.o[1]; return a * self.c + b * self.s, b * self.c - a * self.s   # and from the station to here
    def level(self, x, d): return self.o[2] + self.climb * self.back(x, d)[1]                            # how high its floor is at a spot in the station
    def heading(self, d=0.): return math.degrees(math.atan2(self.s, self.c))                            # and which way it is turned there
    def area(self, x0, x1, d0, d1): return [tuple(self.put(x, d)) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]

class Place(Part):
    """Turned by any angle, counterclockwise from uptown, and climbing that much for every metre it goes."""
    def __init__(self, room, x=0, d=0, h=0, angle=0., climb=0.): self.room = room.room if isinstance(room, Part) else room; self.o = V(x, d, h); self.c, self.s, self.climb = math.cos(angle), math.sin(angle), climb; self.density = self.room.density
    def spin(self, a): return V(a[0] * self.c - a[1] * self.s, a[0] * self.s + a[1] * self.c, a[2] + self.climb * a[1])

class Bent(Part):
    """Built straight, and every point of it carried onto a curve.  f takes (across, along, up) to a place in the station, back
    takes a place to (across, along), and level says how high the floor is there."""
    def __init__(self, room, f, back, level): self.room = room; self.f = f; self.back = back; self.level = level; self.density = room.density
    def put(self, x, d, h=0.): return self.f(V(x, d, h))
    def heading(self, d=0.): a, b = self.f(V(0, d - .5, 0)), self.f(V(0, d + .5, 0)); return math.degrees(math.atan2(a[0] - b[0], b[1] - a[1]))
    def spin(self, a): raise SystemExit('a bent part has no one direction: use put and heading')
    def quad(self, P, U, W, m, uv, den=40):
        P, U, W = V(*P), V(*U), V(*W); a, b, c = (V(*x) for x in uv); n, k = (max(1, math.ceil(abs(v[1]) / 2.)) for v in (U, W))
        for i in range(n):
            for j in range(k):
                at = lambda s, t: (self.f(P + U * s + W * t), a + b * s + c * t); q = [at(i / n, j / k), at((i + 1) / n, j / k), at((i + 1) / n, (j + 1) / k), at(i / n, (j + 1) / k)]
                self.room.face(*(p for p, _ in q), m, [t for _, t in q], den)
    def area(self, x0, x1, d0, d1):
        n = max(1, math.ceil((d1 - d0) / 2.)); return [tuple(self.put(x0, d0 + (d1 - d0) * i / n)) for i in range(n + 1)] + [tuple(self.put(x1, d1 - (d1 - d0) * i / n)) for i in range(n + 1)]

def start(samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]
    sc.cycles.device = 'GPU'; sc.cycles.samples = samples; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 6; sc.cycles.use_denoising = False; sc.cycles.sample_clamp_indirect = 6; sc.world = bpy.data.worlds.new('w')
    b = sc.render.bake; b.use_pass_direct = True; b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 2; return sc

def material(n, img, tex, glow, tint):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfDiffuse'); add = t.nodes.new('ShaderNodeAddShader'); e = t.nodes.new('ShaderNodeEmission')
    if img: u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'lm'; k = t.nodes.new('ShaderNodeTexImage'); k.image = img; t.links.new(u.outputs[0], k.inputs[0]); t.nodes.active = k; k.select = True
    t.links.new(b.outputs[0], add.inputs[0]); t.links.new(e.outputs[0], add.inputs[1]); t.links.new(add.outputs[0], o.inputs[0]); e.inputs[1].default_value = 0
    n = n.rstrip('*')
    if n == 'glass': t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0], o.inputs[0])
    elif n in glow and glow[n][0] is not None: e.inputs[0].default_value = (*glow[n][0], 1); e.inputs[1].default_value = glow[n][1]; b.inputs[0].default_value = (.8, .8, .8, 1)
    elif n != 'probe':
        c = t.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f'{tex}/{n}.png', check_existing=True); u0 = t.nodes.new('ShaderNodeUVMap'); u0.uv_map = 'uv0'; t.links.new(u0.outputs[0], c.inputs[0]); src = c.outputs[0]
        if n in tint: x = t.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[2].default_value = (*tint[n], 1); t.links.new(src, x.inputs[1]); src = x.outputs[0]
        t.links.new(src, b.inputs[0])
        if n.startswith('frame_'): clear = t.nodes.new('ShaderNodeBsdfTransparent'); mix = t.nodes.new('ShaderNodeMixShader'); seen = t.nodes.new('ShaderNodeLightPath'); t.links.new(seen.outputs['Is Camera Ray'], mix.inputs[0]);   # they must not shade the wall they sit on
        if n.startswith('frame_'): t.links.new(clear.outputs[0], mix.inputs[1]); t.links.new(b.outputs[0], mix.inputs[2]); t.links.new(mix.outputs[0], o.inputs[0])
        if n in glow: t.links.new(src, e.inputs[0]); e.inputs[1].default_value = glow[n][1]
        if n == 'train': c.image.alpha_mode = 'CHANNEL_PACKED'; mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.6; t.links.new(c.outputs[1], mu.inputs[0]); t.links.new(mu.outputs[0], e.inputs[1]); t.links.new(c.outputs[0], e.inputs[0])
    return m

def mesh(sc, name, quads, uv0, lmuv, ms, ids):
    n = len(quads); v = np.concatenate([[q[0], q[0] + q[1], q[0] + q[1] + q[2], q[0] + q[2]] for q in quads]); cut = [len(q) > 3 and q[3].endswith('*') for q in quads]; me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 3) if c else (4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i, c in enumerate(cut)]); uv0, lmuv = ([np.asarray(u)[[0, 1, 3]] if c else u for u, c in zip(us, cut)] for us in (uv0, lmuv))
    a = me.uv_layers.new(name='uv0'); a.data.foreach_set('uv', np.concatenate(uv0).astype('f4').ravel()); b = me.uv_layers.new(name='lm'); b.data.foreach_set('uv', np.concatenate(lmuv).astype('f4').ravel())
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index', ids); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o

def corners(room):
    AW, AH = room.size; uv0 = []; lm = []
    for i, q in enumerate(room.q):
        p, du, dv = q[4]; uv0.append(np.array([p, p + du, p + du + dv, p + dv])); x, y, w, h = room.rect[i]; a, b, c, d = (x + 1) / AW, (y + 1) / AH, (x + w - 1) / AW, (y + h - 1) / AH; lm.append(np.array([(a, b), (c, b), (c, d), (a, d)]))
    return uv0, lm

def add_room(sc, name, room, tex, glow, tint, bake):
    mats = sorted({q[3] for q in room.q}); img = None
    if bake: img = bpy.data.images.new(name, *room.size, float_buffer=True, alpha=False)
    uv0, lm = corners(room); buv = [u * np.array([1, -1]) + np.array([0, 1]) for u in uv0]
    o = mesh(sc, name, room.q, buv, lm, [material(n, img, tex, glow, tint) for n in mats], [mats.index(q[3]) for q in room.q]); return o, img

def copy_at(sc, o, x, d, turn=0): c = bpy.data.objects.new(o.name + '_c', o.data); c.location = (x, d, 0); c.rotation_euler = (0, 0, turn); sc.collection.objects.link(c); return c

PB = 3
def add_probes(sc, PX, PY, PZ, floor=lambda x, d: 0):
    pi = bpy.data.images.new('pi', PZ[2] * PY[2] * PB, PX[2] * 6 * PB, float_buffer=True, alpha=False); pq = []; puv = []; s = .012
    for iy in range(PY[2]):
        for iz in range(PZ[2]):
            for ix in range(PX[2]):
                c = V(PX[0] + ix * PX[1], PY[0] + iy * PY[1], PZ[0] + iz * PZ[1]); c[2] += floor(c[0], c[1])
                for f, (n, u) in enumerate(((V(1, 0, 0), V(0, 1, 0)), (V(-1, 0, 0), V(0, -1, 0)), (V(0, 1, 0), V(-1, 0, 0)), (V(0, -1, 0), V(1, 0, 0)), (V(0, 0, 1), V(1, 0, 0)), (V(0, 0, -1), V(-1, 0, 0)))):
                    w = np.cross(n, u); pq.append((c + n * s - u * s - w * s, u * 2 * s, w * 2 * s)); X = (iy * PZ[2] + iz) * PB; Y = (ix * 6 + f) * PB; a, b, cc, d = X / pi.size[0], Y / pi.size[1], (X + PB) / pi.size[0], (Y + PB) / pi.size[1]; puv.append(np.array([(a, b), (cc, b), (cc, d), (a, d)]))
    P = mesh(sc, 'probes', pq, puv, puv, [material('probe', pi, '', {}, {})], [0] * len(pq))
    for k in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow'): setattr(P, 'visible_' + k, False)
    return P, pi

def bake(sc, o, spp):
    sc.cycles.samples = spp; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, uv_layer='lm'); print('baked', o.name, '%.0fs' % (time.time() - T0), flush=True)

def pixels(img): a = np.empty(img.size[0] * img.size[1] * img.channels, 'f4'); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], -1)[..., :3]

def denoise(a):
    h, w = a.shape[:2]; im = bpy.data.images.new('dn', w, h, float_buffer=True, alpha=False); im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), 'f4')], -1).ravel()); im.update()
    s2 = bpy.data.scenes.get('dn') or bpy.data.scenes.new('dn'); s2.use_nodes = True; t = s2.node_tree; t.nodes.clear(); i = t.nodes.new('CompositorNodeImage'); i.image = im; d = t.nodes.new('CompositorNodeDenoise'); d.use_hdr = True; d.prefilter = 'NONE'; c = t.nodes.new('CompositorNodeComposite'); t.links.new(i.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], c.inputs[0])
    r = s2.render; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.image_settings.color_mode = 'RGB'; p = f'/tmp/dn_{os.getpid()}.exr'; r.filepath = p; s2.view_settings.view_transform = 'Standard'
    if not s2.camera: cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s2.collection.objects.link(cam); s2.camera = cam
    bpy.ops.render.render(scene='dn', write_still=True); o = bpy.data.images.load(p); v = np.array(o.pixels[:], 'f4').reshape(h, w, -1)[..., :3]; bpy.data.images.remove(o); bpy.data.images.remove(im); os.remove(p); return v

def finish(room, img):
    raw = pixels(img).copy()
    for i, (x, y, w, h) in room.rect.items():   # the empty half of a triangle's picture gets the light of the triangle next door, so no seam shows, or a mirror image of its own
        if not room.q[i][3].endswith('*'): continue
        r = raw[y + 1:y + h - 1, x + 1:x + w - 1]; hh, ww = r.shape[:2]; b, a = np.mgrid[0:hh, 0:ww]; s, t = (a + .5) / ww, (b + .5) / hh; over = s + t > 1 - .5 / max(ww, hh); at = lambda v, n: np.clip((v * n).astype(int), 0, n - 1)[over]
        if i in room.other: X, Y, W, H = room.rect[room.other[i]]; q = raw[Y + 1:Y + H - 1, X + 1:X + W - 1]; r[over] = q[at(1 - t, H - 2), at(1 - s, W - 2)]
        else: r[over] = r[at(1 - s, hh), at(1 - t, ww)]
    A = np.ascontiguousarray(denoise(raw))
    for i, (x, y, w, h) in room.rect.items():
        if min(w, h) - 2 < 8:   # too thin to denoise as a picture: average across, smooth along
            r = raw[y + 1:y + h - 1, x + 1:x + w - 1]; ax = 0 if r.shape[0] <= r.shape[1] else 1; m = r.mean(ax, keepdims=True); k = max(1, min(6, m.shape[1 - ax] // 4)); p = np.concatenate([m.take([0] * k, 1 - ax), m, m.take([-1] * k, 1 - ax)], 1 - ax); m = sum(p.take(range(j, j + m.shape[1 - ax]), 1 - ax) for j in range(2 * k + 1)) / (2 * k + 1); A[y + 1:y + h - 1, x + 1:x + w - 1] = np.broadcast_to(m, r.shape)
        r = A[y + 1:y + h - 1, x + 1:x + w - 1]
        if min(r.shape[:2]) >= 6:
            g = r.copy()
            for ax in (0, 1): p = np.concatenate([g.take([0], ax), g, g.take([-1], ax)], ax); n = g.shape[ax]; g = (p.take(range(0, n), ax) + 2 * p.take(range(1, n + 1), ax) + p.take(range(2, n + 2), ax)) / 4
            A[y + 1:y + h - 1, x + 1:x + w - 1] = g; r = g
        A[y, x + 1:x + w - 1] = r[0]; A[y + h - 1, x + 1:x + w - 1] = r[-1]; A[y:y + h, x] = A[y:y + h, x + 1]; A[y:y + h, x + w - 1] = A[y:y + h, x + w - 2]
    return A

def rgb9e5(a):
    a = np.clip(np.nan_to_num(a), 0, 65408.); m = a.max(-1); e = np.maximum(-16, np.floor(np.log2(np.maximum(m, 1e-9)))).astype('i4') + 1 + 15; d = 2. ** (e - 15 - 9); bump = np.floor(m / d + .5) >= 512; e = e + bump; d = 2. ** (e - 24); q = np.floor(a / d[..., None] + .5).astype('u4').clip(0, 511); return (q[..., 0] | q[..., 1] << 9 | q[..., 2] << 18 | e.astype('u4') << 27).astype('u4')

def blocks(a):
    """BC4: every 4 by 4 texels keep their lightest and darkest, and where each one falls between them."""
    h, w = a.shape; q = np.round(np.clip(a, 0, 1) * 255).astype('i4').reshape(h // 4, 4, w // 4, 4).transpose(0, 2, 1, 3).reshape(-1, 16); hi, lo = q.max(1), q.min(1); k = np.round((hi[:, None] - q) * 7 / np.maximum(hi - lo, 1)[:, None]).astype('u8'); code = np.where(k == 0, 0, np.where(k == 7, 1, k + 1)).astype('u8')
    bits = (code << (np.arange(16, dtype='u8') * np.uint64(3))).sum(1, dtype='u8'); o = np.zeros((len(q), 8), 'u1'); o[:, 0], o[:, 1] = hi, lo
    for i in range(6): o[:, 2 + i] = bits >> np.uint64(8 * i) & np.uint64(255)
    return o.tobytes()

ENG = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)
def write(path, room, light, grid=None):
    """light picture, optional light grid for people, then the rectangles of each material."""
    uv0, lm = corners(room); mats = sorted({q[3] for q in room.q}); AW, AH = room.size; light = np.clip(np.nan_to_num(light[..., :3]), 0, None); L = light.mean(-1); top = max(1e-3, min(24., float(np.percentile(L, 99.99))))
    if any(len(m.encode()) > 32 for m in mats): raise SystemExit(f"a material name does not fit in 32 bytes: {[m for m in mats if len(m.encode()) > 32]}")
    c = light.reshape(AH // 4, 4, AW // 4, 4, 3).mean((1, 3)); c = c[..., (0, 2)] / np.maximum(c.sum(-1, keepdims=True), 1e-6)
    with open(path, 'wb') as f:
        n = grid[1:] if grid else ((0, 1, 1),) * 3
        f.write(struct.pack('<4I6f3If', 0x344d4f52, len(mats), AW, AH, n[0][0], n[0][1], n[1][0], n[1][1], n[2][0], n[2][1], *(int(k[2]) if grid else 0 for k in n), top)); f.write(blocks(np.sqrt(L / top))); f.write(np.round(c * 255).astype('u1').tobytes())
        if grid:
            nx, ny, nz = (int(k[2]) for k in n); B = grid[0].reshape(nx, 6, ny, nz, 3)
            # three volumes, one per axis, the two directions stacked in height.  Engine z runs opposite to d.
            for a, b in ((0, 1), (4, 5), (3, 2)): f.write(rgb9e5(np.concatenate([B[:, a], B[:, b]], 2).transpose(1, 2, 0, 3)).tobytes())
        for m in mats:
            ids = [i for i, q in enumerate(room.q) if q[3] == m]; v = np.zeros(len(ids), dtype=[('p', '<f4', (3, 3)), ('t', '<f4', 6), ('l', '<u2', 4)]); v['p'] = ENG(np.stack([np.stack(room.q[i][:3]) for i in ids])); v['t'] = np.stack([np.concatenate(room.q[i][4]) for i in ids]); r = np.stack([lm[i] for i in ids]); v['l'] = np.round(np.concatenate([r[:, 0], r[:, 2]], 1) * 65535); f.write(m.encode().ljust(32, b'\0')); f.write(struct.pack('<I', len(ids))); f.write(v.tobytes())
    print('wrote', path, '%.1f MB' % (os.path.getsize(path) / 1e6), '%.0fs' % (time.time() - T0), flush=True)
def probe_values(pi, PX, PY, PZ): return pixels(pi).reshape(PX[2] * 6, PB, PY[2] * PZ[2], PB, 3).mean((1, 3))

def fill_in(values, good, PX, PY, PZ):
    """Spots inside a wall have no light of their own, so they borrow from the nearest spot that does."""
    a = values.reshape(PX[2], 6, PY[2], PZ[2], 3).copy(); ok = np.array([[good(PX[0] + i * PX[1], PY[0] + j * PY[1]) for j in range(PY[2])] for i in range(PX[2])])
    for _ in range(12):
        s = np.zeros_like(a); n = np.zeros(ok.shape, 'f4')
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = np.zeros_like(ok); r = np.roll(ok, (di, dj), (0, 1)); m[max(0, di):ok.shape[0] + min(0, di), max(0, dj):ok.shape[1] + min(0, dj)] = r[max(0, di):ok.shape[0] + min(0, di), max(0, dj):ok.shape[1] + min(0, dj)]; s += np.roll(a, (di, dj), (0, 2)) * m[:, None, :, None, None]; n += m
        new = ~ok & (n > 0); a = np.where(new[:, None, :, None, None], s / np.maximum(n, 1)[:, None, :, None, None], a); ok = ok | new
    return a.reshape(values.shape)

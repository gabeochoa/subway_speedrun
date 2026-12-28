"""Clothes made out of the body that wears them, in the same frames as the body.

A shell built round somebody is a tube with a box for a shoulder, and it is left behind when they
move. This takes the scanned triangles themselves from resources/people -- the points and triangles
in NAME.person, every frame of NAME.playing, NAME.sitting or the walk and idle in NAME.person, and
the clothes codes in NAME.clothes -- pushes them out along their normals by a centimetre or three,
more at the hem and under the arm, smooths them, and gives them a cloth. The result bends where the
arm bends, because it is the arm.

    from clothes import pieces, garment

    PIECES.update(pieces('agent_vest', 'Business_Male_01', 'idle',
                         [dict(region='vest', cloth='soft_agent_vest', out=.022, hem=.010,
                               height=(.96, 1.47), open_front=(.035, .13), open_sides=.20)], frames=12))
    PIECES.update(pieces('leader', 'Male_Adult_03', ('playing', 6),
                         [dict(region='top', cloth='soft_kurta', out=.018, hem=.016),
                          dict(region='legs', cloth='soft_dhoti', out=.026, hem=.014)], frames=7))
    garment(m, 'Male_Adult_11', ('playing', 2), [dict(region='legs', cloth='soft_dhoti')])  # one frame, into a mesh

`pieces` returns {prefix_0: function, ...} for a things builder's PIECES, in a thing's metres:
x to the person's left, the front toward -d, h up from the floor. Wrap them in whatever the builder
uses to put a person somewhere. For ('playing', way) the pieces run evenly from the first baked
frame to the second, so a .h on the body's idle clock (0 to 2, there and back) places piece
round((idle <= 1 ? idle : 2 - idle) * (frames - 1)) and clears the rest. For 'walk', 'idle' and
'sitting' they run evenly round the whole loop, so the piece is floor(fraction * frames) % frames.
frames=1 is the static option: one piece, the middle of a playing way or the first frame of a loop.
Seven frames is enough for hands that travel ten centimetres; a walk wants twelve or more.

A layer is a dict. Only region and cloth are needed:
    region      'torso', 'sleeves', 'top' (both), 'vest' (the torso, to be cut below), 'legs',
                'lap' (one draped piece over both crossed legs, below), 'shoes',
                'arms' (sleeves and bare arms), or a set of clothes codes from
                tools/people_clothes.py: 1 top, 2 trousers, 3 shoes, 4 suit, 6 dark tights,
                7 closed shoes. The 8 for always dyed and the arm bits are masked off, bare
                skin with 64 added goes with the garment that covers it, and hands are 0,
                so no region here can put cloth over a hand
    cloth       a material name the builder paints
    out         metres out along the normal, .018 unless said. One to three centimetres is clothes;
                five is a costume
    hem         that much more again at the bottom of the region, fading over 18 cm
    underarm    that much more again at the sides near the top, so an arm can come down
    height      (low, high) in the body's own metres, to cut a vest between belt and neck or a
                skirt at the waist. Triangles are kept by their middles, so an edge is a triangle
                or two of scallop, which cloth is
    open_front  (half width at the bottom, half width at the top) of a gap cut in the front, so
                (.035, .13) is a vest that meets at the belt and opens in a V to the neck
    open_sides  metres down from the top in which the side triangles are cut away, for armholes
    length      metres of extra cloth hung from the bottom edge, for a kurta or a coat longer than
                the top they were scanned in
    smooth      smoothing passes, 2 unless said. Edges stay where they are
    keep        a function of a triangle's middle and normal, in body metres (x left, y up, z in
                front), for a sash, a pallu or a band that is not a region of its own

UVs keep the front and the back separate, because lettering matters: the front is the left half of
the picture as you look at the person, the back is the right half as you look at their back, and
the top of the region is the top of the picture. Silver bands are stripes across the picture, a
name across the back is written in the right half and reads the right way round. The bounds come
from one reference frame, so the cloth does not swim as they move.

'lap' is the one region that is not the scan's triangles, because a dhoti or a long skirt over
crossed legs is not two tubes: it is one piece from the waist over both knees, hanging between
them and down to the floor all round. Their legs and shoes are drawn into a height field triangle
by triangle, a waist is put in under the top, the cloth is let fall at a cloth slope across the
gaps and off the edges, and long flat folds are pressed into it running from the waist to the
knees. Its UVs run round the waist and out along those folds, so stripes down a cloth picture are
the dark lines of the folds. Use it only on somebody sitting cross legged; on a chair it is a
puddle. Shoes go under it, as they do under a real dhoti.

What this cannot do: cloth that was never on the body, standing up. A skirt on somebody scanned
in trousers is their trousers pushed out, which is often enough at three centimetres and is not a
skirt at one metre. Hands, heads and hair are never included unless the region says so. Faces are
blurred in the game, so nothing here paints one. Paint clothes with a cloth_ material: soft_ still
has a highlight at a grazing angle, and cotton has none.
"""
import os, struct
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'resources', 'people')
_BODIES = {}

def _body(name):
    if name not in _BODIES:
        raw = open(os.path.join(ROOT, name + '.person'), 'rb').read()
        _, count, order, walk, idle, lods = struct.unpack('<6I', raw[:24])
        g = np.frombuffer(raw, 'f4', 9, 24); lod = np.frombuffer(raw, 'u4', lods * 3, 60).reshape(-1, 3)
        at = 60 + lods * 12 + (walk + idle) * 12
        idx = np.frombuffer(raw, 'u2', order, at + count * 8).astype(int)
        moves = np.frombuffer(raw, 'u2', count * (walk + idle) * 4, at + count * 8 + order * 2).reshape(walk + idle, count, 4)
        _BODIES[name] = dict(count=count, walk=walk, idle=idle, triangles=idx[lod[0, 0]:lod[0, 0] + lod[0, 1]].reshape(-1, 3),
                             parts=np.frombuffer(open(os.path.join(ROOT, name + '.clothes'), 'rb').read()[36:], dtype='u1'),
                             own=moves[:, :, :3] / 65535. * g[6:9] + g[3:6])
    return _BODIES[name]

def _frames(name, source):
    # the body's own frames for a source, and whether they loop or go there and back
    body = _body(name)
    if source == 'walk': return body['own'][:body['walk']], True
    if source == 'idle': return body['own'][body['walk']:], True
    kind, way = source if isinstance(source, tuple) else (source, None)
    b = open(os.path.join(ROOT, f"{name}.{'playing' if kind == 'playing' else 'sitting'}"), 'rb').read()
    _, count, frames = struct.unpack('<3I', b[:12]); lo, size = np.frombuffer(b, 'f4', 3, 12), np.frombuffer(b, 'f4', 3, 24)
    motion = np.frombuffer(b, 'u2', frames * count * 4, 36 + frames * 12).reshape(frames, count, 4)
    points = motion[:, :, :3] / 65535. * size + lo
    return (points[way * 2:way * 2 + 2], False) if kind == 'playing' else (points, True)

def _at(frames, loops, t):
    # one moment of a movement, the way the shader mixes it: t is 0 to 1 across it or round it
    if not loops: return frames[0] * (1 - t) + frames[1] * t
    f = t * len(frames); i = int(f) % len(frames)
    return frames[i] * (1 - f + int(f)) + frames[(i + 1) % len(frames)] * (f - int(f))

def _region(parts, region):
    # The kind is the low three bits, 8 is always dyed, 16 and 32 are the arms, and 64 is bare
    # skin cloth goes over. That skin may say no kind of its own, so an arm of it is a sleeve
    # and the rest of it is legs; hands say no kind, whatever arm they are on, and stay hands.
    what, arms = parts % 8, parts & 48
    bare = ((parts & 64) != 0) & (what == 0)
    return {'torso': np.isin(what, (1, 4)) & (arms == 0), 'vest': np.isin(what, (1, 4)) & (arms == 0),
            'sleeves': (np.isin(what, (1, 4)) | bare) & (arms != 0),
            'top': np.isin(what, (1, 4)) | (bare & (arms != 0)),
            'legs': (np.isin(what, (2, 6)) | bare) & (arms == 0), 'shoes': np.isin(what, (3, 7)),
            'arms': (arms != 0) & ((what != 0) | bare),
            }.get(region, np.isin(what, tuple(region)) if not isinstance(region, str) else None)

def _welded(reference, triangles):
    # points that are one point of the body wearing two places in its photo, made one again, so that
    # normals and smoothing do not open a crack along every seam of the scan
    _, weld = np.unique(np.round(reference * 2000).astype('i8'), axis=0, return_inverse=True)
    return weld, weld[triangles]

def _normals(points, triangles, weld):
    q = points[triangles]; face = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    out = np.zeros((weld.max() + 1, 3))
    for k in range(3): np.add.at(out, weld[triangles[:, k]], face)
    out /= np.linalg.norm(out, axis=1, keepdims=True) + 1e-12
    return out[weld], face / (np.linalg.norm(face, axis=1, keepdims=True) + 1e-12)

def _smooth(points, triangles, weld, passes):
    # neighbours by welded point, edges held still so a hem does not climb
    nodes = weld[triangles]; edges = np.vstack([nodes[:, [0, 1]], nodes[:, [1, 2]], nodes[:, [2, 0]]])
    seen, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    held = np.zeros(weld.max() + 1, bool); held[np.unique(seen[counts == 1])] = True
    near = np.vstack([edges, edges[:, ::-1]])
    q = points.copy()
    for _ in range(passes):
        total, n = np.zeros((weld.max() + 1, 3)), np.zeros(weld.max() + 1)
        mine = np.zeros_like(total); np.add.at(mine, weld, q); np.add.at(n, weld, 1); mine /= np.maximum(n, 1)[:, None]
        np.add.at(total, near[:, 0], mine[near[:, 1]]); count = np.bincount(near[:, 0], minlength=len(total))
        moved = mine + .38 * (total / np.maximum(count, 1)[:, None] - mine)
        q = np.where(held[weld, None], q, moved[weld])
    return q

def _layer(m, body, reference, points, layer):
    parts, triangles = body['parts'], body['triangles']
    weld, _ = _welded(reference, triangles)
    normals, face = _normals(points, triangles, weld)
    mine = _region(parts, layer['region']); chosen = mine[triangles].all(1)
    middle = reference[triangles].mean(1)
    # cut on the reference frame, so the same triangles are clothes in every frame
    _, ref_face = _normals(reference, triangles, weld)
    q = reference[mine]; low, high = layer.get('height', (q[:, 1].min(), q[:, 1].max()))
    chosen &= (middle[:, 1] >= low) & (middle[:, 1] <= high)
    centre = float(np.median(q[:, 0]))
    if layer.get('open_front'):
        a, b = layer['open_front']; wide = a + (b - a) * np.clip((middle[:, 1] - low) / max(high - low, 1e-6), 0, 1)
        chosen &= ~((ref_face[:, 2] > .2) & (np.abs(middle[:, 0] - centre) < wide))
    if layer.get('open_sides'):
        chosen &= ~((np.abs(ref_face[:, 0]) > .52) & (middle[:, 1] > high - layer['open_sides']))
    if layer.get('keep'):
        chosen &= np.array([bool(layer['keep'](c, n)) for c, n in zip(middle, ref_face)])
    triangles, face = triangles[chosen], face[chosen]
    if not len(triangles): return
    y = reference[:, 1]
    out = (layer.get('out', .018) + layer.get('hem', .010) * np.clip((low + .18 - y) / .18, 0, 1)
           + layer.get('underarm', .008) * np.abs(normals[:, 0]) * np.clip((y - (high - .38)) / .22, 0, 1))
    dressed = _smooth(points + normals * out[:, None], triangles, weld, layer.get('smooth', 2))
    normals, _ = _normals(dressed, body['triangles'], weld)
    # UV bounds from the reference frame: front in the left half, back in the right, top at the top
    x0, x1 = q[:, 0].min(), q[:, 0].max()
    def uv(p, front):
        u = np.clip((p[0] - x0) / max(x1 - x0, 1e-6), 0, 1)
        return (.02 + .46 * u if front else .98 - .46 * u, float(np.clip((high - p[1]) / max(high - low, 1e-6), 0, 1)))
    thing = lambda p: (float(p[0]), float(-p[2]), float(p[1]))
    for tri, n in zip(triangles, normals[triangles].mean(1)):
        order = tri   # the scan's winding is already outward in a thing's axes
        m.poly([thing(dressed[i]) for i in order], layer['cloth'],
               [uv(reference[i], n[2] >= 0) for i in order], [thing(normals[i]) for i in order])
    if layer.get('length'):
        # extra cloth hung from the bottom edge, out a little as it falls
        nodes = weld[triangles]; edges = np.vstack([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
        seen, at, counts = np.unique(np.sort(weld[edges], axis=1), axis=0, return_index=True, return_counts=True)
        for a, b in edges[at[counts == 1]]:
            if max(reference[a, 1], reference[b, 1]) > low + .07 or abs(reference[a, 0]) > .32: continue
            rows = []
            for k in (0, .55, 1):
                row = []
                for i in (a, b):
                    p = dressed[i].copy(); p[1] -= layer['length'] * k
                    p[[0, 2]] += normals[i][[0, 2]] * .035 * k; row.append(p)
                rows.append(row)
            for r0, r1 in zip(rows, rows[1:]):
                pts = [r0[1], r0[0], r1[0], r1[1]]
                m.poly([thing(p) for p in pts], layer['cloth'],
                       [uv(reference[b], normals[b, 2] >= 0), uv(reference[a], normals[a, 2] >= 0),
                        (uv(reference[a], normals[a, 2] >= 0)[0], 1.), (uv(reference[b], normals[b, 2] >= 0)[0], 1.)],
                       [thing(normals[b]), thing(normals[a]), thing(normals[a]), thing(normals[b])])

def _lap(m, body, reference, points, layer):
    parts, triangles = body['parts'], body['triangles']
    mine = _region(parts, 'legs') | _region(parts, 'shoes')
    xs, zs = np.arange(-.62, .621, .018), np.arange(-.30, .501, .018); H = np.full((len(zs), len(xs)), -1.)
    for tri in triangles[mine[triangles].all(1)]:
        q = points[tri]
        if q[:, 1].min() > .46: continue
        j0, j1 = np.searchsorted(xs, [q[:, 0].min() - .01, q[:, 0].max() + .01])
        i0, i1 = np.searchsorted(zs, [q[:, 2].min() - .01, q[:, 2].max() + .01])
        X, Z = np.meshgrid(xs[j0:j1], zs[i0:i1])
        d = (q[1, 2] - q[2, 2]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 2] - q[2, 2])
        if abs(d) < 1e-9: continue
        a = ((q[1, 2] - q[2, 2]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Z - q[2, 2])) / d
        b = ((q[2, 2] - q[0, 2]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Z - q[2, 2])) / d
        inside = (a >= -.08) & (b >= -.08) & (a + b <= 1.08)
        H[i0:i1, j0:j1] = np.where(inside, np.maximum(H[i0:i1, j0:j1], a * q[0, 1] + b * q[1, 1] + (1 - a - b) * q[2, 1]), H[i0:i1, j0:j1])
    legs = reference[_region(parts, 'legs')]; waist = np.array([0., legs[:, 1].max() + .065, -.035])
    for x in np.arange(-.18, .181, .018):   # the waist it hangs from, up under the top
        z = waist[2] + .055 * (1 - (x / .18) ** 2)
        i, j = np.argmin(abs(zs - z)), np.argmin(abs(xs - x)); H[i, j] = max(H[i, j], waist[1] - abs(x) * .22)
    H = np.where(H < 0, -1., H + layer.get('out', .020))
    for _ in range(30):   # one piece: across the gap between the legs, and down to the floor all round
        B = np.pad(H, 1, constant_values=-1.)
        H = np.maximum(H, np.maximum(np.maximum(B[:-2, 1:-1], B[2:, 1:-1]), np.maximum(B[1:-1, :-2], B[1:-1, 2:])) - 1.32 * .018)
    H = np.maximum(0., H)
    for _ in range(layer.get('smooth', 2)):
        B = np.pad(H, 1, mode='edge'); H = .66 * H + .34 * sum(B[i:i + len(zs), j:j + len(xs)] for i in range(3) for j in range(3)) / 9
    X, Z = np.meshgrid(xs, zs); away = np.hypot(X - waist[0], Z - waist[2]); round_ = np.arctan2(X - waist[0], Z - waist[2])
    # long flat folds from the waist to the knees: narrow valleys, not a wobble all over
    H = np.maximum(0., H - .013 * (.5 + .5 * np.cos(round_ * 15 + 1.3)) ** 3 * np.clip(away / .22, 0, 1) * np.clip(H / .10, 0, 1)
                   + .004 * np.sin(round_ * 15 + 1.3) * np.clip(away / .25, 0, 1) * np.clip(H / .12, 0, 1))
    def at(i, j):
        i, j = min(max(i, 0), len(zs) - 1), min(max(j, 0), len(xs) - 1); return np.array([xs[j], H[i, j], zs[i]])
    thing = lambda p: (float(p[0]), float(-p[2]), float(p[1]))
    for i in range(len(zs) - 1):
        for j in range(len(xs) - 1):
            if max(H[i, j], H[i, j + 1], H[i + 1, j], H[i + 1, j + 1]) <= .003: continue
            pts, uv, normals = [], [], []
            for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                pts.append(thing(at(a, b)))
                v = np.cross(at(a, b + 1) - at(a, b - 1), at(a + 1, b) - at(a - 1, b))
                normals.append(thing(v / max(np.linalg.norm(v), 1e-9)))
                uv.append((float(.5 + round_[a, b] / 4.6), float(np.clip(away[a, b] / .62, 0, 1))))
            m.poly(pts, layer['cloth'], uv, normals)


def garment(m, body, source, layers, at=.5):
    """One moment of somebody's clothes into a mesh. at is 0 to 1 across a playing way, or round a loop."""
    frames, loops = _frames(body, source); reference = _at(frames, loops, .5 if not loops else 0)
    for layer in layers: (_lap if layer['region'] == 'lap' else _layer)(m, _body(body), reference, _at(frames, loops, at), layer)

def pieces(prefix, body, source, layers, frames=7):
    """Per-frame pieces for PIECES, as the top of this file says. frames=1 is static."""
    _, loops = _frames(body, source)
    moments = [.5 if not loops else 0] if frames == 1 else [i / frames if loops else i / (frames - 1) for i in range(frames)]
    return {f'{prefix}_{i}': (lambda at: lambda m: garment(m, body, source, layers, at))(at) for i, at in enumerate(moments)}

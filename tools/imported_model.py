# A model somebody else made, from tools/models, put into one of our things.
# The file is brought to game size first (tools/models/musicians/README.md says what was done to
# each one, and CREDITS.md says who made it). Here it is only placed: place(points) takes the
# model's own points, all of them at once, and says where they are on the person, in the player's
# axes the musicians are built in (x to their left, y up, z in front of them). It may stretch one
# part more than another. The shading is worked out from how place() actually bends the model, so
# a body pulled to its true depth still shades like a body.
# choose(group, material, middle, facing, points) may say what a triangle is made of here, and
# give it a picture of our own in plan instead of the one it came with: return a material, or a
# material and three picture points, or None to leave the triangle out.
import os
import numpy as np

def imported(m, name, place, choose=None):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', name)
    points, pictures, facings, faces = [], [], [], []
    group = material = 'model'
    for line in open(path):
        a = line.split()
        if not a: continue
        if a[0] == 'v': points.append([float(x) for x in a[1:4]])
        elif a[0] == 'vt': pictures.append([float(x) for x in a[1:3]])
        elif a[0] == 'vn': facings.append([float(x) for x in a[1:4]])
        elif a[0] in ('g', 'o'): group = a[1]
        elif a[0] == 'usemtl': material = a[1]
        elif a[0] == 'f':
            faces.append((group, material, [[int(q) - 1 if q else -1 for q in (x.split('/') + ['', ''])[:3]] for x in a[1:]]))
    points, pictures, facings = np.array(points, 'f8'), np.array(pictures or [[0., 0.]], 'f8'), np.array(facings, 'f8')
    placed = np.asarray(place(points), 'f8')
    # How place() bends things at every point, a hair at a time, so the normals can follow it.
    bend = np.stack([(np.asarray(place(points + np.eye(3)[k] * 1e-5), 'f8') - placed) / 1e-5 for k in range(3)], 2)
    if np.linalg.det(bend[0]) < 0: raise ValueError(name + ' is placed inside out')
    turn = np.linalg.inv(bend).transpose(0, 2, 1)
    thing = lambda q: (float(q[0]), float(-q[2]), float(q[1]))
    for group, material, corners in faces:
        mine = points[[c[0] for c in corners]]
        facing = facings[[c[2] for c in corners]].mean(0) if corners[0][2] >= 0 else np.cross(mine[1] - mine[0], mine[2] - mine[0])
        got = choose(group, material, mine.mean(0), facing, mine) if choose else material
        if got is None: continue
        material, uv = got if isinstance(got, tuple) else (got, [(pictures[c[1]][0], 1 - pictures[c[1]][1]) if c[1] >= 0 else (0., 0.) for c in corners])   # a model's picture starts at the bottom, ours at the top
        normals = []
        for c in corners:
            n = turn[c[0]] @ facings[c[2]] if c[2] >= 0 else facing
            normals.append(np.array(thing(n / max(np.linalg.norm(n), 1e-9))))
        m.poly([thing(placed[c[0]]) for c in corners], material, uv, normals)

def bent(points, marks, axis):
    """One axis of a model pulled through real measurements: marks are (in the file, in metres)."""
    return np.interp(points[:, axis], [a for a, b in marks], [b for a, b in marks])

def open_case(m, outline, at, outside, inside, plan, deep=.12, floor=.028, wall=.018):
    """A shaped case that is actually hollow: an outside, a rim you can see the thickness of, an
    inside wall and a floor down in it, instead of a flat slab with a picture of a hollow on top.
    at(u, v, h) is where a point of the case is on the player, plan(u, v) its plush picture."""
    thing = lambda q: (float(q[0]), float(-q[2]), float(q[1]))
    middle = np.array((0., np.mean([v for u, v in outline])))
    inner = []
    for u, v in outline:
        q = np.array((u, v), 'f8'); way = q - middle; inner.append(tuple(q - way / max(np.linalg.norm(way), 1e-9) * wall))
    rings = [([(u, v, .008) for u, v in outline], [(u, v, deep) for u, v in outline], outside),
             ([(u, v, deep) for u, v in outline], [(u, v, deep) for u, v in inner], outside),
             ([(u, v, deep) for u, v in inner], [(u, v, floor) for u, v in inner], inside)]
    for A, B, material in rings:
        for j in range(len(A)):
            k = (j + 1) % len(A); pts = [A[j], A[k], B[k], B[j]]
            m.poly([thing(at(*q)) for q in pts], material,
                   [plan(q[0], q[1]) if material == inside else (j / len(A), .5 + .5 * (q[2] > floor)) for q in pts])
            m.poly([thing(at(*q)) for q in pts[::-1]], material,
                   [plan(q[0], q[1]) if material == inside else (j / len(A), .5 + .5 * (q[2] > floor)) for q in pts[::-1]])
    for j in range(len(inner)):
        k = (j + 1) % len(inner); pts = [(0., middle[1], floor), (*inner[j], floor), (*inner[k], floor)]
        m.poly([thing(at(*q)) for q in pts], inside, [plan(q[0], q[1]) for q in pts])
        m.poly([thing(at(*q)) for q in pts[::-1]], inside, [plan(q[0], q[1]) for q in pts[::-1]])

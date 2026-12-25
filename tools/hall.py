# The big hall: a middle piece that repeats, a wall piece and a doorway piece, each lit once.
#   blender -b --python tools/hall.py -- TEXTURE_DIR OUT_DIR [samples]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
B, H = 7.5, 3.75
GLOW = {'lamp': ((1, .97, .92), 15), 'ads': (None, 2.2), 'signs': (None, .3)}; TINT = {'band': (.55, .5, .45), 'enamel': (.7, .68, .66)}

def floor(r, x0, x1, d0, d1): r.quad((x0, d0, 0), (x1 - x0, 0, 0), (0, d1 - d0, 0), 'hall_floor', ((x0 / B, d0 / B), ((x1 - x0) / B, 0), (0, (d1 - d0) / B)), 30)
def ceiling(r, x0, x1, d0, d1, h=H): r.quad((x0, d1, h), (x1 - x0, 0, 0), (0, d0 - d1, 0), 'hall_ceiling', ((x0 / 2.5, d1 / 2.5), ((x1 - x0) / 2.5, 0), (0, (d0 - d1) / 2.5)), 22)
def lamp(r, x, d, w, ln, h=H): r.box(x - w / 2, x + w / 2, d - ln / 2, d + ln / 2, h - .035, h - .002, 'lamp', 1, 'h+', 8); r.box(x - w / 2 - .03, x + w / 2 + .03, d - ln / 2 - .03, d + ln / 2 + .03, h - .028, h - .001, 'brushed', 1, 'h+h-', 14)

mid = Room(1.0); c = B / 2; floor(mid, 0, B, 0, B); ceiling(mid, 0, B, 0, B)
mid.quad((1.15, 0, .004), (.3, 0, 0), (0, B, 0), 'strip', ((0, 0), (.5, 0), (0, B / .6)), 26)
for x in (B * .25, B * .75): lamp(mid, x, c, .16, 6.4)
mid.box(0, B, c - .42, c + .42, H - .34, H, 'hall_ceiling', 2.5, 'x+x-h+', 24); mid.box(c - .3, c + .3, 0, B, H - .2, H, 'hall_ceiling', 2.5, 'd+d-h+', 22)
w = .47; k = .09                                                     # column with cut corners
P = [(-w + k, -w), (w - k, -w), (w, -w + k), (w, w - k), (w - k, w), (-w + k, w), (-w, w - k), (-w, -w + k)]
def ring(r, P, h0, h1, m, uv, den=34, out=0.):
    for i in range(8):
        (a, b), (e, f) = P[i], P[(i + 1) % 8]; g = 1 + out; a, b, e, f = a * g, b * g, e * g, f * g; ln = math.hypot(e - a, f - b)
        if uv == 'panel': u = ((0 if i % 2 == 0 else .9, 1 - h0 / 3.75), (1 if i % 2 == 0 else .1, 0), (0, -(h1 - h0) / 3.75))
        else: u = ((0, (h1 - h0) / 1.), (ln, 0), (0, -(h1 - h0) / 1.))
        r.quad((c + a, c + b, h0), (e - a, f - b, 0), (0, 0, h1 - h0), m, u, den)
ring(mid, P, .22, 2.35, 'enamel', 'panel'); ring(mid, P, 2.75, H - .34, 'enamel', 'panel'); ring(mid, P, 2.35, 2.75, 'band', 'flat', 30, .012); ring(mid, P, 0, .22, 'brushed', 'flat', 24, .025)
for s in (-1, 1):                                                    # a lit ad on two sides
    for (n, sl) in ((s, 0),):
        y = c + s * (w + .03); a = -.35 * s; pic = 0 if s < 0 else 3
        mid.box(c - .40, c + .40, min(c + s * w, y), max(c + s * w, y), .95, 1.63, 'brushed', 1, 'd-' if s < 0 else 'd+', 16); mid.quad((c - s * -.36 if s > 0 else c - .36, y + s * .004, .99), (-.72 if s > 0 else .72, 0, 0), (0, 0, .60), 'ads', ((pic * .25, .5), (.25, 0), (0, -.5)), 20)
for x, d in ((1.0, 1.5), (6.4, 5.9), (5.2, .9)): mid.tube((x, d, H - .05), 'h', .06, .05, 'brushed', 8, 14)
for x, d in ((.6, 5.6), (4.7, 6.7)): mid.quad((x, d + .6, H - .006), (.6, 0, 0), (0, -.6, 0), 'dark', ((0, 0), (1, 0), (0, 1)), 18)

def wall_strip(r, d0, d1):   # wall at x = 0 facing the hall
    r.quad((0, d0, 0), (0, d1 - d0, 0), (0, 0, H), 'hall_wall', ((d0 / B, 1), ((d1 - d0) / B, 0), (0, -1)), 30); r.box(0, .03, d0, d1, 2.62, 2.92, 'band', 1, 'x-', 22)
wall = Room(1.0); wall_strip(wall, 0, B)
for d, p in ((.75, 1), (4.35, 6)):
    wall.box(0, .10, d - .06, d + 2.46, .84, 2.26, 'brushed', 1, 'x-', 16); wall.quad((.104, d, .90), (0, 2.4, 0), (0, 0, 1.30), 'ads', (((p % 4) * .25 + .002, (p // 4) * .5 + .5), (.246, 0), (0, -.5)), 20)
wall.box(0, .22, 3.52, 3.98, 0, 1.9, 'enamel', 1, 'x-', 22); wall.box(.22, .235, 3.56, 3.94, .95, 1.75, 'dark', 1, 'x-', 16)

door = Room(1.0); D0, D1, DH = 1.5, 6.0, 2.85; L = 9.
wall_strip(door, 0, D0); wall_strip(door, D1, B); door.quad((0, D0, DH), (0, D1 - D0, 0), (0, 0, H - DH), 'hall_wall', ((D0 / B, 1 - DH / H), ((D1 - D0) / B, 0), (0, -(H - DH) / H)), 30); door.box(0, .03, D0, D1, 2.95, 3.2, 'band', 1, 'x-', 20)
for d in (D0, D1): door.box(-.25, .06, d - .11, d + .11, 0, DH + .1, 'brushed', 1, '', 20)
door.box(-.25, .06, D0, D1, DH, DH + .1, 'brushed', 1, 'd+d-', 20)
floor(door, -L, 0, D0, D1); ceiling(door, -L, 0, D0, D1, DH)
door.quad((0, D0, 0), (-L, 0, 0), (0, 0, DH), 'hall_wall', ((0, 1), (L / B, 0), (0, -DH / H)), 26); door.quad((-L, D1, 0), (L, 0, 0), (0, 0, DH), 'hall_wall', ((0, 1), (L / B, 0), (0, -DH / H)), 26)
door.box(-L, 0, D0, D0 + .02, 1.6, 1.85, 'band', 1, 'd-x+x-', 16); door.box(-L, 0, D1 - .02, D1, 1.6, 1.85, 'band', 1, 'd+x+x-', 16)
door.quad((-L, D0, 0), (0, D1 - D0, 0), (0, 0, DH), 'hall_wall', ((0, 1), (.6, 0), (0, -DH / H)), 26)
door.box(-L, -L + .06, 2.4, 5.1, .85, 2.3, 'brushed', 1, 'x-', 14); door.quad((-L + .064, 2.46, .91), (0, 2.58, 0), (0, 0, 1.33), 'ads', ((.752, 1.), (.246, 0), (0, -.5)), 16)
for x in (-2.2, -6.6): lamp(door, x, (D0 + D1) / 2, .16, 3.2, DH)

sc = start(SPP); LW = {'mid': 512, 'wall': 512, 'door': 512}; rooms = {'mid': mid, 'wall': wall, 'door': door}; obj = {}
for n, r in rooms.items(): r.pack(LW[n]); obj[n] = add_room(sc, n, r, TEX, GLOW, TINT, True)
PX, PY, PZ = (0., B / 6, 6), (0., B / 6, 6), (.25, .75, 3)
def scene(name, others):
    for o in list(sc.collection.objects):
        if o.name.endswith('_c') or '_c.' in o.name or o.name == 'probes': bpy.data.objects.remove(o, do_unlink=True)
    for n, (o, _) in obj.items(): o.hide_render = n != name
    [copy_at(sc, obj[n][0], x, d) for n, x, d in others]
    bpy.context.view_layer.update()
scene('mid', [('mid', x * B, d * B) for x in range(-3, 4) for d in range(-3, 4) if x or d]); bake(sc, obj['mid'][0], SPP); P, pi = add_probes(sc, PX, PY, PZ); bake(sc, P, SPP * 2); val = probe_values(pi, PX, PY, PZ); light = finish(mid, obj['mid'][1]); write(OUT + '/hall_mid.room', mid, light, (val, PX, PY, PZ)); print('light on the floor %.2f, on people %.2f' % (np.mean([light[y + 2:y + h - 2, x + 2:x + w - 2].mean() for i, (x, y, w, h) in mid.rect.items() if mid.q[i][3] == 'hall_floor']), val.mean()))
near = [('mid', x * B, d * B) for x in range(0, 3) for d in range(-2, 3)]
scene('wall', near + [('wall', 0, d * B) for d in (-2, -1, 1, 2)]); bake(sc, obj['wall'][0], SPP); write(OUT + '/hall_wall.room', wall, finish(wall, obj['wall'][1]))
scene('door', near + [('wall', 0, d * B) for d in (-2, -1, 1, 2)]); bake(sc, obj['door'][0], SPP); write(OUT + '/hall_door.room', door, finish(door, obj['door'][1]))

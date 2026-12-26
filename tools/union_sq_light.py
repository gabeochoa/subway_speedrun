# Lights every piece of Union Sq, then measures the light people stand in, everywhere there is floor.  Run by union_sq.py.
GLOW = {'lamp': ((1, .955, .92), 30), 'train': (None, 0), 'go': (None, 2.), 'sky': ((.56, .66, .84), 1.5), 'street_front': (None, .8)}
sc = start(SPP); cars.pack(1024); C, _ = add_room(sc, 'cars', cars, TEX, GLOW, {}, False); objs = {}
for n, (r, _) in PIECES.items(): r.pack(4096); objs[n] = add_room(sc, n, r, TEX, GLOW, {'tactile': (.62, .74, 3.4), 'rivets': (.8, .9, 2.4), 'ochre': (.8, .9, 2.4)}, True)   # less color off the yellow, or the steel above it looks like brass

STEP = 1.5; PX, PY, PZ = (STEP / 2, STEP, int(PLAN.size[0] / STEP)), (STEP / 2, STEP, int(PLAN.size[1] / STEP)), (.25, .75, 3)
gx, gy = np.meshgrid(PX[0] + STEP * np.arange(PX[2]), PY[0] + STEP * np.arange(PY[2]), indexing='ij'); mask = np.zeros(gx.shape, bool)
def inside(a, z, grow): s = PLAN.by(z); return (gx > a[0] + s[0] - grow) & (gx < a[2] + s[0] + grow) & (gy > a[1] + s[1] - grow) & (gy < a[3] + s[1] + grow)
for z, *f in PLAN.floors: mask |= inside(f[:4], z, -.28)
for kind, z, a, rest in PLAN.rows:
    if kind == 'block': mask &= ~inside(a, z, .1)
spots = []
for i, j in np.argwhere(mask): s, x, d = PLAN.world(gx[i, j], gy[i, j]); s and spots.append((i, j, x, d, PLAN.height(s, x, d)[0], s))
print('measuring light at', len(spots), 'spots', flush=True); across = 4096 // PB; n = len(spots) * PZ[2] * 6; size = (4096, (n // across + 1) * PB); pi = bpy.data.images.new('pi', *size, float_buffer=True, alpha=False); pq, puv, k, s = [], [], 0, .012
DIRS = [(V(*a), V(*b)) for a, b in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (-1, 0, 0)))]
for i, j, x, d, h, _ in spots:
    for z in range(PZ[2]):
        c = V(x, d, h + PZ[0] + z * PZ[1])
        for a, u in DIRS: w = np.cross(a, u); pq.append((c + a * s - u * s - w * s, u * 2 * s, w * 2 * s)); X, Y = k % across * PB, k // across * PB; p, q, r, t = X / size[0], Y / size[1], (X + PB) / size[0], (Y + PB) / size[1]; puv.append(np.array([(p, q), (r, q), (r, t), (p, t)])); k += 1
probes = mesh(sc, 'probes', pq, puv, puv, [material('probe', pi, '', {}, {})], [0] * n)
for v in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow'): setattr(probes, 'visible_' + v, False)
bake(sc, probes, SPP * 2); im = pixels(pi); im = im[:size[1] // PB * PB, :across * PB].reshape(size[1] // PB, PB, across, PB, 3).mean((1, 3)).reshape(-1, 3)[:n].reshape(len(spots), PZ[2], 6, 3)
B = np.zeros((PX[2], 6, PY[2], PZ[2], 3), 'f4')
for (i, j, *_), v in zip(spots, im): B[i, :, j] = v.transpose(1, 0, 2)
grid = (fill_in(B.reshape(-1, 3), lambda x, d: mask[round((x - PX[0]) / STEP), round((d - PY[0]) / STEP)], PX, PY, PZ), PX, PY, PZ)

# A floor somebody can walk on must not come out black. That is always a plate between it and its lamps.
lit = im.mean((1, 2, 3)); by_zone = {}
for (i, j, x, d, h, sheet), v in zip(spots, lit):
    z = next((z for z, a, b, c, e, *_ in PLAN.floors if PLAN.sheet[z] == sheet and a <= x <= c and b <= d <= e), sheet)
    by_zone.setdefault(z, []).append(v)
dark = {z: float(np.mean(v)) for z, v in by_zone.items() if len(v) >= 4 and np.mean(v) < .1 * lit.mean()}
patches = [(round(float(v), 3), z, round(float(x), 1), round(float(d), 1)) for (i, j, x, d, h, sheet), v in zip(spots, lit) if v < .05 * lit.mean() for z in [next((z for z, a, b, c, e, *_ in PLAN.floors if PLAN.sheet[z] == sheet and a <= x <= c and b <= d <= e), sheet)] if not z.startswith('up_')]
if patches: dark['patches'] = patches[:20]
print('floor light', {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if len(v) >= 4}, 'station', round(float(lit.mean()), 3), flush=True)
if dark: raise SystemExit(f'walkable floors came out black: {dark}')

# The walls behind the tracks are lit as if no train were in.  When one is, you cannot see them.
C.hide_render = True
for i, (n, (r, _)) in enumerate(PIECES.items()): bake(sc, objs[n][0], SPP); write(f'{OUT}/{n}.room', r, finish(r, objs[n][1]), grid if i == 0 else None)

# Lights every piece of Times Sq, then measures the light people stand in, everywhere there is floor. Run by
# times_sq.py. The method is Union Sq's, with this station's pieces, its lit glass, and a coarser people grid
# because the packed plan is 321 by 590 m and a metre grid alone would break the room size limit.
# A screen is the light over the square, so it emits its own picture hard enough to colour the pavement under
# it. At the indoor cases' .45 the towers, the sky 47 m up and nothing else reached the ground, and the road
# round every stair measured about half a hall floor before its own dark asphalt took it almost to black.
# The sky carries more of it now than the screens do. A lamp head and a billboard are small, hard sources,
# and on their own they cut the railings and the stair mouth into black shapes with edges nobody sees at
# dusk, when the whole sky is still lighting the square and every tower face is throwing some of it back.
GLOW = {'lamp': ((1, .955, .92), 36), 'train': (None, 0), 'ts_glass': (None, .55), 'ts_mural': (None, .30), 'ads': (None, .45), 'ts_screen': (None, 4.6), 'sky': ((.56, .66, .84), 3.2), 'street_front': (None, .8), 'ts_shop': (None, .55), 'ts_shop_sign': (None, .8), 'ts_block': (None, .16), 'ts_tower': (None, .55), 'ts_shopfront': (None, 1.9), 'ts_haze': (None, 1.15), 'ts_far_tower': (None, .38)}
sc = start(SPP); sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '4'))   # the Mac is shared, and build_times_sq.sh starts Blender with the same count
cars_room.pack(1024); C, _ = add_room(sc, 'cars', cars_room, TEX, GLOW, {}, False); objs = {}
for n, (r, _) in PIECES.items(): r.pack(4096); objs[n] = add_room(sc, n, r, TEX, GLOW, {'tactile': (.62, .74, 3.4), 'ts_hall_floor': (1.5, 1.8, 2.1), 'ts_mural': (.8, .85, 1.1)}, True)   # less color off the yellow, or the steel above it looks like brass
def only(street=None):
    # Every exit carries its own sky and its own streets running out of it, and the exits are closer
    # together than those streets are long. Baked together, one stair stands under three skies and
    # measures two and a half times a platform, so a street is baked with the station and nothing else.
    for n, (o, _) in objs.items(): o.hide_render = n.startswith('ts_up_') and n != street

STEP = 1.5; PX, PY, PZ = (STEP / 2, STEP, int(PLAN.size[0] / STEP)), (STEP / 2, STEP, int(PLAN.size[1] / STEP)), (.25, .75, 3)
# A spot counts when it and the four spots .28 away are all floor of the same sheet.  On something as narrow as an escalator the light is
# measured at the nearest place where that is so.
NUDGE = sorted(((a * .25, b * .25) for a in range(-2, 3) for b in range(-2, 3)), key=lambda t: math.hypot(*t))
def roomy(x, y): c = on_cell(x, y); return c if c and all((e := on_cell(x + u, y + v)) and e[0] == c[0] for u, v in ((.28, 0), (-.28, 0), (0, .28), (0, -.28))) else None
spots = []; mask = np.zeros((PX[2], PY[2]), bool); on_cell = lambda x, y: PLAN.where.get((math.floor(x / .25), math.floor(y / .25)))
for i in range(PX[2]):
    for j in range(PY[2]):
        x, y = PX[0] + i * STEP, PY[0] + j * STEP; c = on_cell(x, y)
        got = c and next(((x + a, y + b, o) for a, b in NUDGE for o in [roomy(x + a, y + b)] if o and o[0] == c[0]), None)
        if got: x, y, c = got; mask[i, j] = True; s = PLAN.at[c[0]]; spots.append((i, j, x - s[0] * .25, y - s[1] * .25, PLAN.on[c[0]][c[1:]][1], c))
print('measuring light at', len(spots), 'spots', flush=True); across = 4096 // PB; n = len(spots) * PZ[2] * 6; size = (4096, (n // across + 1) * PB); pi = bpy.data.images.new('pi', *size, float_buffer=True, alpha=False); pq, puv, k, s = [], [], 0, .012
DIRS = [(V(*a), V(*b)) for a, b in (((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (-1, 0, 0)))]
for i, j, x, d, h, _ in spots:
    for z in range(PZ[2]):
        c = V(x, d, h + PZ[0] + z * PZ[1])
        for a, u in DIRS: w = np.cross(a, u); pq.append((c + a * s - u * s - w * s, u * 2 * s, w * 2 * s)); X, Y = k % across * PB, k // across * PB; p, q, r, t = X / size[0], Y / size[1], (X + PB) / size[0], (Y + PB) / size[1]; puv.append(np.array([(p, q), (r, q), (r, t), (p, t)])); k += 1
probes = mesh(sc, 'probes', pq, puv, puv, [material('probe', pi, '', {}, {})], [0] * n)
for v in ('camera', 'diffuse', 'glossy', 'transmission', 'shadow'): setattr(probes, 'visible_' + v, False)
im = np.zeros((len(spots), PZ[2], 6, 3), 'f4')
for street in (None, *[n for n in PIECES if n.startswith('ts_up_')]):
    only(street); bake(sc, probes, SPP * 2); a = pixels(pi); a = a[:size[1] // PB * PB, :across * PB].reshape(size[1] // PB, PB, across, PB, 3).mean((1, 3)).reshape(-1, 3)[:n].reshape(len(spots), PZ[2], 6, 3)
    mine = set(PIECES[street][1]) if street else None
    for i, (*_, c) in enumerate(spots):
        if (PLAN.on[c[0]][c[1:]][0] in mine) if mine else not any(PLAN.on[c[0]][c[1:]][0] in PIECES[m][1] for m in PIECES if m.startswith('ts_up_')): im[i] = a[i]
B = np.zeros((PX[2], 6, PY[2], PZ[2], 3), 'f4')
for (i, j, *_), v in zip(spots, im): B[i, :, j] = v.transpose(1, 0, 2)
grid = (fill_in(B.reshape(-1, 3), lambda x, d: mask[round((x - PX[0]) / STEP), round((d - PY[0]) / STEP)], PX, PY, PZ), PX, PY, PZ)

# A floor somebody can walk on must not come out black. That is always a plate between it and its lamps.
lit = im.mean((1, 2, 3)); by_zone = {}; bad = {}; zone_at = lambda c: PLAN.on[c[0]][c[1:]][0]
for (*_, c), v in zip(spots, lit): by_zone.setdefault(zone_at(c), []).append(v)
for z, v in by_zone.items():
    if len(v) >= 4 and np.mean(v) < .1 * lit.mean(): bad[z] = round(float(np.mean(v)), 3)
patches = [(round(float(v), 3), zone_at(c), round(float(x), 1), round(float(d), 1)) for (i, j, x, d, h, c), v in zip(spots, lit) if v < .05 * lit.mean() and not zone_at(c).startswith('up_')]
if patches: bad['patches'] = patches[:20]
# The streets get their own floor. They measured .19 to .34 when the screens were indoor ad cases and the lamps
# were props the bake never saw, against .34 to .40 for a hall and .45 to .53 for a platform.
streets = {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if z.startswith('up_')}
print('street light', streets, flush=True)
if len(streets) != 8 or min(streets.values()) < .38: bad['dark streets'] = streets
# and every floor cell needs a measured spot near it, or people there take light from nowhere
near = {(i, j) for i, j, *_ in spots}; cells_ = PLAN.where; lone = []
for (i, j), c in cells_.items():
    if all(cells_.get((i + u, j + v), (None,))[0] == c[0] for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        a, e = i // int(STEP / .25), j // int(STEP / .25)
        if not any((a + u, e + v) in near for u in (-1, 0, 1, 2) for v in (-1, 0, 1, 2)): lone.append((zone_at(c), round((c[1] + .5) * .25, 1), round((c[2] + .5) * .25, 1)))
if lone: bad['no spot near'] = (len(lone), lone[::max(1, len(lone) // 8)][:8])
print('floor light', {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if len(v) >= 4}, 'station', round(float(lit.mean()), 3), flush=True)
if bad: print('LOOK AT:', bad, flush=True)
# A whole black zone stops the bake. Single patches do not: the covered lower mezzanine's footprint is inferred,
# and the 1 2 3 track beds really do shadow a few spots of it until somebody surveys that level properly.
if (([z for z in bad if z not in ('patches', 'no spot near', 'dark streets')] and SPP >= 100) or ('dark streets' in bad and SPP >= 16)) and '--anyway' not in A: raise SystemExit('some of the floor is black')

# The walls behind the tracks are lit as if no train were in.  When one is, you cannot see them.
C.hide_render = True
LIT = {}
def lift(n, r, a, k):
    """A floor of pale tile throws a third of its light back up. Ours are darker and get a longer exposure, so the
    ceilings miss most of that. White tile is never quite black either, however far it is from a lamp.
    Street ground gets the same kind of floor, in sky color: the bake only sees the box of towers round
    one stair, so it misses the lit square carrying on past them, and a shadow there is never black.
    Whatever hangs from a ceiling takes the ceiling's lift too, as it does at Union Sq. Without it the
    main hall's gray beams, the lower mezzanine's pipes and the 7's plant all came out black shapes
    under a lit ceiling, because the tubes underneath them are the only real sources up there."""
    hangs = {i for q, a_, b_ in OVERHEAD if q is r for i in range(a_, b_)}
    for i, q in enumerate(r.q):
        if n.startswith('ts_up_') and q[3].rstrip('*') in ('sidewalk', 'road', 'ts_plaza', 'ts_far_walk', 'ts_far_road', 'ts_far_plaza', 'dark', 'stair', 'ts_cream', 'step_paint'):
            x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + (np.array((.62, .72, .92), 'f4') * .17) ** 2)
        if q[3].rstrip('*').endswith('_wall'): x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + .025 ** 2)
        if n == 'ts_40' and q[3].rstrip('*') in ('ts_bmt_40_wall', 'ts_irt_40_wall', 'ts_cream', 'ts_rivets_cream', 'ts_white', 'ts_40_ceiling'):
            x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + (np.array((.94, .98, 1.04), 'f4') * .12) ** 2)   # white tile and paint throw the tubes back at each other
        if 'ceiling' in q[3] or i in hangs: x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] += np.array((1, .95, .89), 'f4') * k * (1 if 'ceiling' in q[3] else .9)
    return a
for i, (n, (r, _)) in enumerate(PIECES.items()): only(n if n.startswith('ts_up_') else None); bake(sc, objs[n][0], SPP); LIT[n] = lift(n, r, finish(r, objs[n][1]), {'ts_upper': .03, 'ts_irt': .12, 'ts_bmt': .12, 'ts_40': .10, 'ts_seven': .20, 'ts_lower': .30, 'ts_shuttle': .07}.get(n, .07)); write(f'{OUT}/{n}.room', r, LIT[n], grid if n == 'ts_up_42_bway' else None)   # the grid rides a small piece, so no room file gets huge

# Lights every piece of Fulton St, then measures the light people stand in, everywhere there is floor. Run by
# fulton_st.py. The method is Union Sq's by way of Times Sq, with this station's pieces and a coarse people
# grid, because the packed plan is big and a metre grid alone would break the room size limit.
# There are no screens down here. The sky carries the street, the street lamps put pools on the pavement,
# and the office lobbies at the foot of the towers throw a little of it back, which is what a narrow
# Financial District street looks like in the evening anyway.
GLOW = {'lamp': ((1, .955, .92), 36), 'train': (None, 0), 'ads': (None, .45), 'sky': ((.56, .66, .84), 4.4), 'street_front': (None, .8), 'fs_tower': (None, .55), 'fs_shopfront': (None, 2.5), 'fs_glow_shop': (None, 2.6), 'fs_glow_shop_sign': (None, 1.8), 'fs_shiny_mirror': (None, .55), 'fs_haze': (None, 1.15), 'fs_circles': (None, .9), 'fs_totem': (None, .7), 'fs_center_name': (None, .8), 'fs_directory': (None, .55), 'fs_ads': (None, 14.0), 'fs_screens': (None, 2.2), 'fs_downtown_signs': (None, .35), 'fs_dey_signs': (None, .35), 'fs_glow_band': (None, 1.8), 'fs_glow_ads': (None, 2.4), 'fs_ac_signs': (None, .35), 'fs_jz_signs': (None, .35), 'fs_ac_panel': (None, .25), 'fs_far_tower': (None, .38), 'fs_tablets': (None, 1.6), 'fs_plates': (None, .35)}
sc = start(SPP); sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('THREADS', '4'))   # the Mac is shared, and the build script starts Blender with the same count
cars_room.pack(1024); C, _ = add_room(sc, 'cars', cars_room, TEX, GLOW, {}, False); objs = {}
for n, (r, _) in PIECES.items(): r.pack(4096); objs[n] = add_room(sc, n, r, TEX, GLOW, {'tactile': (.62, .74, 3.4), 'fs_hall_floor': (1.5, 1.8, 2.1), 'fs_granite': (1.2, 1.4, 1.7), 'wet_fs_slate': (.85, .95, 1.25)}, True)   # less color off the yellow, or the steel above it looks like brass
def only(street=None):
    # Every exit carries its own sky and its own streets running out of it, and the exits are closer
    # together than those streets are long. Baked together, one stair stands under three skies and
    # measures two and a half times a platform, so a street is baked with the station and nothing else.
    for n, (o, _) in objs.items(): o.hide_render = n.startswith('fs_up_') and n != street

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
for street in (None, *[n for n in PIECES if n.startswith('fs_up_')]):
    only(street); bake(sc, probes, SPP * 2); a = pixels(pi); a = a[:size[1] // PB * PB, :across * PB].reshape(size[1] // PB, PB, across, PB, 3).mean((1, 3)).reshape(-1, 3)[:n].reshape(len(spots), PZ[2], 6, 3)
    mine = set(PIECES[street][1]) if street else None
    for i, (*_, c) in enumerate(spots):
        if (PLAN.on[c[0]][c[1:]][0] in mine) if mine else not any(PLAN.on[c[0]][c[1:]][0] in PIECES[m][1] for m in PIECES if m.startswith('fs_up_')): im[i] = a[i]
# The concourse is dim and warm in the walks, with bright lamp lines in a dark ceiling.
# Scaling the baked general light leaves lamp, shop and screen glow alone, because the
# renderer adds those after the bake. The A C strip, escalator shaft, street hall and
# balconies sit in some of the same room files, so place decides, not the file name alone.
CONCOURSE_LIGHT = np.array((1.35, 1.30, 1.22), 'f4'); PAVILION_LIGHT = np.array((2.4, 2.35, 2.2), 'f4')  # dim and warm, but the old .58 left the hall and south concourse too dark to read beside the other stations
def concourse_spot(zone, x, d):
    return zone in ('center_hall', 'center_downtown_low', 'center_street', 'center_balcony', 'center_gallery', 'up_fulton_center') or (zone == 'mezz_west' and x < -86 and d < -3.7)
def concourse_quad(n, q):
    x, d, z = q[0] + (q[1] + q[2]) / 2
    return n in ('fs_center_street', 'fs_center_balcony', 'fs_center_gallery', 'fs_up_fulton_center') or (n == 'fs_center_hall' and z < 16.05) or (n == 'fs_center_downtown_low' and z < 7.9) or (n == 'fs_mezz_west' and x < -86 and d < -3.7)
for i, (*_, x, d, h, c) in enumerate(spots):
    im[i] *= PAVILION_LIGHT if PLAN.on[c[0]][c[1:]][0] in ('center_street','up_fulton_center') else CONCOURSE_LIGHT if concourse_spot(PLAN.on[c[0]][c[1:]][0], x, d) else 1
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
# The streets get their own floor. A narrow street between tall towers is darker than a square, so the
# bar sits under the one Times Sq uses, but a black stair mouth is still a defect.
streets = {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if z.startswith('up_')}
print('street light', streets, flush=True)
if len(streets) != len(EXIT) or (streets and min(streets.values()) < .30): bad['dark streets'] = streets
# and every floor cell needs a measured spot near it, or people there take light from nowhere
near = {(i, j) for i, j, *_ in spots}; cells_ = PLAN.where; lone = []
for (i, j), c in cells_.items():
    if all(cells_.get((i + u, j + v), (None,))[0] == c[0] for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))):
        a, e = i // int(STEP / .25), j // int(STEP / .25)
        if not any((a + u, e + v) in near for u in (-1, 0, 1, 2) for v in (-1, 0, 1, 2)): lone.append((zone_at(c), round((c[1] + .5) * .25, 1), round((c[2] + .5) * .25, 1)))
if lone: bad['no spot near'] = (len(lone), lone[::max(1, len(lone) // 8)][:8])
print('floor light', {z: round(float(np.mean(v)), 3) for z, v in sorted(by_zone.items()) if len(v) >= 4}, 'station', round(float(lit.mean()), 3), flush=True)
if bad: print('LOOK AT:', bad, flush=True)
# A whole black zone stops the bake. Single patches do not, because a track bed really does shadow a
# few spots of the level under it, and that is a survey question rather than a broken bake.
if (([z for z in bad if z not in ('patches', 'no spot near', 'dark streets')] and SPP >= 100) or ('dark streets' in bad and SPP >= 16)) and '--anyway' not in A: raise SystemExit('some of the floor is black')

# The walls behind the tracks are lit as if no train were in.  When one is, you cannot see them.
C.hide_render = True
LIT = {}
# A floor plate the light cannot reach, because another plate lies on it or a slab covers it,
# bakes at zero light. Where two plates nearly share a plane the unlit one can still win
# pixels, and a player sees a black rectangle like a hole. The people probes measured
# the real light at that place, so a walkable floor texel that came back black borrows
# the nearest probe on its own level. Track beds and tunnel ends are not walkable, and
# they keep their darkness.
WALK = {}
for on in PLAN.on.values():
    for c, v in on.items(): WALK.setdefault(c, []).append(v[1])
PROBES = {}
for i, (*_, x, d, h, c) in enumerate(spots): PROBES.setdefault((int(x // 3), int(d // 3)), []).append((x, d, h, im[i, 0, 4]))
def probe_light(x, d, h):
    best = None
    for a in range(int(x // 3) - 2, int(x // 3) + 3):
        for b in range(int(d // 3) - 2, int(d // 3) + 3):
            for q in PROBES.get((a, b), ()):
                if abs(q[2] - h) > 1.2: continue
                k = (q[0] - x) ** 2 + (q[1] - d) ** 2
                if best is None or k < best[0]: best = k, q[3]
    return None if best is None else best[1]
FLOORS = {'fs_soft_jz', 'fs_soft_dey', 'fs_checked', 'fs_soft_jz_gray', 'fs_charcoal', 'wet_fs_slate', 'fs_granite', 'tactile', 'tread', 'dark', 'stair', 'sidewalk', 'road', 'fs_far_walk', 'fs_far_road'}

def lift(n, r, a, k):
    """A floor of pale tile throws a third of its light back up. Ours are darker and get a longer exposure, so the
    ceilings miss most of that. White tile is never quite black either, however far it is from a lamp.
    Street ground gets the same kind of floor, in sky color: the bake only sees the box of towers round
    one stair, so it misses the lit street carrying on past them, and a shadow there is never black.
    Whatever hangs from a ceiling takes the ceiling's lift too, as it does at Union Sq. Without it the round hall's steel,
    the mezzanine pipes and the plant over the A C all came out black shapes
    under a lit ceiling, because the tubes underneath them are the only real sources up there."""
    hangs = {i for q, a_, b_ in OVERHEAD if q is r for i in range(a_, b_)}; filled = [0]
    for i, q in enumerate(r.q):
        if n.startswith('fs_up_') and q[3].rstrip('*') in ('sidewalk', 'road', 'fs_far_walk', 'fs_far_road', 'dark', 'stair', 'fs_cream', 'step_paint'):
            x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + (np.array((.62, .72, .92), 'f4') * .17) ** 2)
        if q[3].rstrip('*').endswith('_wall'): x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] = np.sqrt(a[y:y + h, x:x + w] ** 2 + .06 ** 2)
        if 'ceiling' in q[3] or i in hangs:
            x, y, w, h = r.rect[i]
            # The underpass ceiling is nearly black between its coves in the walks, and its
            # beams and plant go with it. The general pale-ceiling lift would undo both.
            amount = .07 if n in ('fs_underpass', 'fs_underpass_landing') else .12 if n == 'fs_dey' else 1 if 'ceiling' in q[3] else .9   # Dey tubes hang on a dark ceiling; the pale lift made it a lit lid
            a[y:y + h, x:x + w] += np.array((1, .95, .89), 'f4') * k * amount
        if concourse_quad(n, q): x, y, w, h = r.rect[i]; a[y:y + h, x:x + w] *= PAVILION_LIGHT if n in ('fs_center_street','fs_up_fulton_center') else CONCOURSE_LIGHT
        m = q[3].rstrip('*')
        if m.endswith('floor') or m in FLOORS:
            nn = np.cross(q[1], q[2])
            if np.linalg.norm(nn) > 1e-6 and nn[2] / np.linalg.norm(nn) > .7:
                x, y, w, h = r.rect[i]; sub = a[y + 1:y + h - 1, x + 1:x + w - 1]
                for yy, xx in np.argwhere(sub.mean(-1) < .02):
                    s, tt = (xx + .5) / max(sub.shape[1], 1), (yy + .5) / max(sub.shape[0], 1)
                    if q[3].endswith('*') and s + tt > 1: continue
                    g = q[0] + q[1] * s + q[2] * tt
                    if not any(abs(v - g[2]) < .5 for a in (-1, 0, 1) for b in (-1, 0, 1) for v in WALK.get((math.floor(g[0] / .25) + a, math.floor(g[1] / .25) + b), ())): continue
                    v = probe_light(g[0], g[1], g[2])
                    if v is not None: sub[yy, xx] = np.maximum(v, .03); filled[0] += 1
    if filled[0]: print('floor light borrowed from probes', n, filled[0], 'texels', flush=True)
    return a
CENTER_ROOMS = {'fs_center_hall', 'fs_center_street', 'fs_center_balcony', 'fs_center_gallery', 'fs_mezz_west', 'fs_mezz_east', 'fs_ac', 'fs_up_fulton_center', 'fs_underpass', 'fs_underpass_landing', 'fs_jz_south', 'fs_jz_north', 'fs_jz_south_hall', 'fs_jz_south_passage', 'fs_dey', 'fs_lex_south_east', 'fs_william_john_lobby', 'fs_nassau_south', 'fs_nassau_west'}   # plain walls close to the camera show low-sample blotches too
for i, (n, (r, _)) in enumerate(PIECES.items()):
    # The Center gets the finished light first, one room after the other. Its pale
    # ceilings and dark slate show low sample blotches that plainer rooms hide.
    samples = 240 if n in CENTER_ROOMS and SPP >= 32 else SPP
    print('bake', n, samples, flush=True); only(n if n.startswith('fs_up_') else None); bake(sc, objs[n][0], samples); LIT[n] = lift(n, r, finish(r, objs[n][1]), .52 if not n.startswith('fs_up_') else .07); write(f'{OUT}/{n}.room', r, LIT[n], grid if n == sorted(k for k in PIECES if k.startswith('fs_up_'))[0] else None)   # ceilings are pale in the walks; .17 left them black lids. The grid rides a small piece, so no room file gets huge
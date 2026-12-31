# The boards at Times Sq that say what the real ones say.  Run by times_sq.py at the end, once the stairs
# and platforms this hangs signs over already stand.
#
# sign_faces.py lays a face out at real letter heights and gives it its width. This file hangs the result:
# across a walking line with different words each way, along a track over the trains, in a stair brow, on a
# column, or as a countdown case whose lit faces the game fills with this trip's own trains. Every arrow
# carries to=, which becomes a sign line in the plan for the route test to walk.
#
# Two rules from the station itself bind every board over a walking line, and the checker at the bottom of
# this file enforces them: no board is wider than the column bay it hangs in, and at least 2.30 m of air
# stays under it. Boards over tracks span bays the way the real long boards do, because the columns stand
# on the island and nobody walks under a track board; there the checker asks for train clearance instead.
# The shuttle rooms are here now, with their two column rows, but their real boards are later work, as
# the note at the bottom says. Nothing below pretends the old generic boards are those boards.
import sign_faces as F
from sheets import around

FACES = []
def register(spec):
    if spec not in FACES: FACES.append(spec)
    return FACES.index(spec)
def face_uv(i):
    # A number, turned into this station's rectangle once every face is known.
    return ((i % 2 * .5, i // 2 / 512 + 1 / 512), (.5, 0), (0, -1 / 512))
def promise(p, x, d, spec, way, zone):
    for a, to in F.promises(spec) if zone else ():
        q = p.put(x, d - .8 * way); f = p.put(x, d + .05 * way) - p.put(x, d - .05 * way); f = f / np.hypot(*f[:2])
        PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {a} {",".join(to)}', zone, q[0], q[1])

PLACED = []   # every board, for the checker: label, zone, kind, its two ends in the station, bottom, top, bay
SIGHT_FACES = []   # every painted or lit face: label, zone, kind, centre, along, the way it looks, width, bottom and top in the station, and how its reader comes
def sight_face(label, zone, kind, centre, along, looks, wide, z0, z1, how='auto', approach=None):
    flat = lambda v: np.array([v[0], v[1], 0.]) / np.hypot(v[0], v[1])
    SIGHT_FACES.append((label, zone, kind, np.array([centre[0], centre[1], (z0 + z1) / 2]), flat(along), flat(looks), wide, z0, z1, how, None if approach is None else np.array([approach[0], approach[1], (z0 + z1) / 2])))
def noted(label, zone, kind, a, b, bottom, top, bay=4.57):
    PLACED.append((label, zone, kind, tuple(float(v) for v in a[:2]), tuple(float(v) for v in b[:2]), bottom, top, bay))
def hang_board(p, x, d, front, back, up, h=2.30, zone=None, label='board', bay=4.57, how=('auto', 'auto'), approach=None):
    """Across a walking line. front is for people walking toward +d and back for people coming the other
    way, with their own words: the groups swap ends on a real board, so the back is never a mirror."""
    w, hh = front['wide'], front['tall']
    READABLE.append((p.room, p.put(x, d + .03), p.put(x + 1, d) - p.put(x, d), p.put(x, d + 1) - p.put(x, d), w / 2, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, zone or 'sign'))
    for (spec, P, U, way), come, from_ in zip(((front, (x - w / 2, d, h), (w, 0, 0), 1), (back, (x + w / 2, d + .06, h), (-w, 0, 0), -1)), how, approach if isinstance(approach, list) else (approach, approach)):
        if spec is not None:
            p.quad(P, U, (0, 0, hh), 'ts_sign_faces', face_uv(register(spec)), 50); promise(p, x, d, spec, way, zone)
            sight_face(label + (' front' if way > 0 else ' back'), zone, 'walk', p.put(x, d if way > 0 else d + .06),
                p.put(x + way, d) - p.put(x, d), p.put(x, d - way) - p.put(x, d), w, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, come, from_)
    p.box(x - w / 2, x + w / 2, d, d + .06, h, h + hh, 'dark', 1, 'd+d-' if back is not None else 'd-', 20)
    for q in (-w / 2 + .35, w / 2 - .35) if w < 4.5 else (-w / 2 + .4, 0., w / 2 - .4):
        if up > h + hh + .015: p.tube((x + q, d + .03, h + hh), 'h', .011, up - h - hh, 'steel', 5, 12)
    noted(label, zone, 'walk', p.put(x - w / 2, d + .03), p.put(x + w / 2, d + .03), h, h + hh, bay)
    return w
def across(zone, at_, angle, front, back, bottom=2.30, label='board', bay=None, how=('auto', 'auto'), approach=None):
    angle = math.radians(angle) if abs(angle) > 6.3 else angle
    p = Place(room_of(zone), *at_, HIGH[zone](*at_), angle)
    return hang_board(p, 0, 0, front, back, CLEAR[zone], bottom, zone, label, bay or (FACE[zone][5] if zone in FACE else 4.57), how=how, approach=approach)
def beam_at(zone, at_, angle, front, back, label='beam', bay=None):
    # On the beam's own line, but under it rather than up in it. Raised to the ceiling, these boards sat
    # in the pipes and tray that run beside every beam here, and the sightline checker found the plant in
    # front of the words from both sides; at 2.30 m the whole face is below the plant and the flange.
    return across(zone, at_, angle, front, back, 2.30, label, bay)
def live_countdown(p, x, d, zone, wide, lines, shows, up, h=2.30, label='countdown', bay=4.57, tall=None):
    """Steel here, lit faces in the game. wide is the case, lines how many trains it shows, and shows names
    platforms or whole lines, comma separated. The minutes are never painted."""
    tall = tall or min(.40, .08 + lines * .075, up - 2.30)
    p.box(x - wide / 2, x + wide / 2, d - .055, d + .055, h, h + tall, 'ts_charcoal', .5, '', 20)
    for q in (-wide / 2 + .18, wide / 2 - .18):
        if up > h + tall + .01: p.tube((x + q, d, h + tall), 'h', .013, up - h - tall, 'steel', 5, 12)
    c = p.put(x, d); turn = math.degrees(math.atan2(getattr(p, 's', 0.), getattr(p, 'c', 1.))) if hasattr(p, 's') else p.heading(d)
    PLAN.spot(f'countdown case @ {turn:.1f} {float(c[2]):.2f} {h:.3f} {wide - .10:.3f} {tall - .06:.3f} {lines} {zone} {shows if isinstance(shows, str) else chr(44).join(shows)}', zone, c[0], c[1])
    READABLE.append((p.room, c, p.put(x + 1, d) - c, p.put(x, d + 1) - c, wide / 2, c[2] + h, c[2] + h + tall, zone))
    for way in (1, -1):   # the game puts each lit face .062 m out, wide-.10 by tall-.06, from the case bottom
        sight_face(label + (' front' if way > 0 else ' back'), zone, 'walk', p.put(x, d - way * .062),
            p.put(x + way, d) - c, p.put(x, d - way) - c, wide - .10, c[2] + h, c[2] + h + tall - .06)
    noted(label, zone, 'walk', p.put(x - wide / 2, d), p.put(x + wide / 2, d), h, h + tall, bay)
def live_countdown_across(zone, at_, angle, wide, lines, shows, bottom=2.30, label='countdown'):
    angle = math.radians(angle) if abs(angle) > 6.3 else angle
    p = Place(room_of(zone), *at_, HIGH[zone](*at_), angle)
    return live_countdown(p, 0, 0, zone, wide, lines, shows, CLEAR[zone], bottom, label, FACE[zone][5] if zone in FACE else 4.57)
def beside_track(p, x, d, spec, side, up, h, zone=None, label='track board', kind='track'):
    """Along a track, face toward the island, words starting at the end a rider reads first. One face: the
    other side is a tunnel wall or another track, and the real board is black steel there."""
    w, hh = spec['wide'], spec['tall']; face_x = x - side * .035
    READABLE.append((p.room, p.put(x, d), p.put(x, d + 1) - p.put(x, d), p.put(x + 1, d) - p.put(x, d), w / 2, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, zone or 'sign'))
    p.quad((face_x, d + side * w / 2, h), (0, -side * w, 0), (0, 0, hh), 'ts_sign_faces', face_uv(register(spec)), 50)
    promise_along(p, x, d, spec, side, zone)
    p.box(min(face_x, x + side * .025), max(face_x, x + side * .025), d - w / 2, d + w / 2, h, h + hh, 'dark', 1, 'x-' if side > 0 else 'x+', 20)
    for q in (-w / 2 + .45, 0., w / 2 - .45) if w > 3 else (-w / 2 + .4, w / 2 - .4):
        if up > h + hh + .01: p.tube((x, d + q, h + hh), 'h', .012, up - h - hh, 'steel', 5, 12)
    sight_face(label, zone, kind, p.put(face_x, d), p.put(x, d - side) - p.put(x, d), p.put(x - side, d) - p.put(x, d),
        w, p.put(x, d)[2] + h, p.put(x, d)[2] + h + hh, 'centre')
    noted(label, zone, kind, p.put(x, d - w / 2), p.put(x, d + w / 2), h, h + hh, 99)
def promise_along(p, x, d, spec, side, zone):
    """Arrows on a track board point along the platform. The reader stands on the island facing the track,
    so left and right on the face become the two ways along it, and the route test walks from the island."""
    for a, to in F.promises(spec) if zone else ():
        q = p.put(side * 1.8, d); f = p.put(side, d) - p.put(0, d); f = f / np.hypot(*f[:2])
        PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {a} {",".join(to)}', zone, q[0], q[1])
def track_board(zone, side, q, spec, bottom=2.60, label=None):
    label = label or f'track board {zone} {side:+d} q{q:.1f}'
    p, ln, w = FRAME[zone]
    x = side * (w / 2 + 2.95) if abs(w / 2 + 2.95) < w / 2 + 4.0 else side * (w / 2 + 2.6)
    # Local tracks have a wall about 4.1 m past the edge and express tracks the next island, so an express
    # board hangs closer in and higher, clear of the train roof.
    inner = INNER.get(zone) == side
    # Higher is not clearer: the track roof carries a beam across it every 1.5 m, 3.14 m up on the 1 2 3 and
    # Broadway and only 2.94 m up on the 7, and an express board at 2.84 m put its top line behind every
    # one of them. These bottoms keep the face under the beams and still over the trains.
    x = side * (w / 2 + (2.05 if inner else 2.95)); bottom = 2.66 if inner else 2.55 if zone == 'seven' else bottom
    beside_track(p, x, q, spec, side, CLEAR[zone] + .16, bottom, zone, label)
def name_along(zone, q, spec, side=0, bottom=2.42):
    """The station name running with the island in a column bay, read from either aisle."""
    p, ln, w = FRAME[zone]; wide, hh = spec['wide'], spec['tall']
    READABLE.append((p.room, p.put(0, q), p.put(0, q + 1) - p.put(0, q), p.put(1, q) - p.put(0, q), wide / 2, p.put(0, q)[2] + bottom, p.put(0, q)[2] + bottom + hh, zone))
    for s_ in (1, -1):
        p.quad((s_ * .035, q + s_ * wide / 2, bottom), (0, -s_ * wide, 0), (0, 0, hh), 'ts_sign_faces', face_uv(register(spec)), 50)
        sight_face(f'name {zone} q{q:.1f}', zone, 'walk', p.put(s_ * .035, q), p.put(0, q - s_) - p.put(0, q), p.put(s_, q) - p.put(0, q),
            wide, p.put(0, q)[2] + bottom, p.put(0, q)[2] + bottom + hh, 'centre')
    p.box(-.035, .035, q - wide / 2, q + wide / 2, bottom, bottom + hh, 'dark', 1, 'x+x-', 20)
    for r in (-wide / 2 + .4, wide / 2 - .4): p.tube((0, q + r, bottom + hh), 'h', .012, CLEAR[zone] - bottom - hh, 'steel', 5, 12)
    noted(f'name {zone} q{q:.1f}', zone, 'walk', p.put(0, q - wide / 2), p.put(0, q + wide / 2), bottom, bottom + hh, 4.57)
def column_plate(p, x, d, spec, side, h=1.55, zone=None):
    w, hh = spec['wide'], spec['tall']
    p.quad((x, d - side * w / 2, h), (0, side * w, 0), (0, 0, hh), 'ts_sign_faces', face_uv(register(spec)), 50)
    p.box(min(x, x - side * .018), max(x, x - side * .018), d - w / 2, d + w / 2, h, h + hh, 'dark', .4, 'x+' if side > 0 else 'x-', 16)
# Measured nudges from the sightline checker, (metres farther from the mouth, metres to the stair's own
# side) by (flight, at its top). A jaw of the bulkhead, a column or a pipe was in front of an end of each of
# these at the plain spot; only the fare pocket moves one off its flight's middle, and none brings one nearer the mouth,
# because the route test stands .8 m in front of each face and that spot has to stay on the floor.
STAIR_NUDGE = {('irt_down_upper0', True): (0., -1.7),   # east of the 41 St fare pocket: centred, its bars and gates stood in every south eye
    ('irt_down_upper2', True): (0., .4),
    ('irt_up_upper0', True): (.3, -.4), ('irt_up_upper2', True): (.3, 0.),
    ('bmt_down_upper0', True): (0., -.8), ('ex_41_bway', False): (1.5, .8), ('ex_40_7', False): (.3, -.4),
    ('ex_40_bway_e', False): (.3, 1.6), ('seven_esc_e', True): (0., -.4), ('seven_lower_e', True): (.45, 0.),   # just east of the well girder's end, centred on the top
    ('irt_down_upper1', False): (0., .4), ('irt_up_upper2', False): (0., .4),
    ('bmt_down_40', False): (0., .4), ('bmt_down_40n', False): (0., .4), ('bmt_up_40', False): (0., -.4),
    ('seven_esc_w', False): (0., -.4), ('bmt_down_upper1', True): (1.0, -1.2)}   # Place 3: the north downtown board sits in the bay west of the 31.99 column, not behind it from the bridge
def stair_board(name, top, front, back, bottom=2.30, aside=0.):
    st = STAIR[name]; zone = st.upper if top else st.lower
    if not top and st.upper in FRAME and st.lower not in FRAME: zone = st.upper; top = True   # a flight down through a platform floor is met at its top
    out, side = STAIR_NUDGE.get((name, top), (0., 0.)); aside += side
    if top:
        q = st.p.put(aside, st.ln + (1.35 if name in ENCLOSED else .55) + out); angle = math.atan2(st.u[0], -st.u[1])
    else:
        q = st.p.put(aside, -.65 - out); angle = math.atan2(-st.u[0], st.u[1])
    p = Place(room_of(zone), q[0], q[1], HIGH[zone](q[0], q[1]), angle)
    # People come to the flight, even when its board hangs in the bay beside a column, unless a fare
    # pocket has taken the flight's own line: the west downtown top is read from the paid hall east of it.
    mouth = st.p.put(0, st.p.back(q[0], q[1])[1]); mouth = [q, mouth] if name == 'irt_down_upper0' else mouth
    hang_board(p, 0, 0, front, back, CLEAR[zone], bottom, zone, f'{"top" if top else "foot"} {name}', FACE[zone][5] if zone in FACE else 4.57, how=('auto', 'centre'), approach=mouth)   # the back is for whoever comes off the flight itself, not for an aisle round its cheek
def stair_top(name, front, back, **k): stair_board(name, True, front, back, **k)
def stair_foot(name, front, back, **k): stair_board(name, False, front, back, **k)
def brow_board(name, spec):
    """Flat in the brow over a platform flight, for whoever is coming down it. The board sits on the cut
    face of the platform ceiling, so it cannot hang into the stair or hide the mouth."""
    st = STAIR[name]; p = st.stand(room_of(st.lower)); m = OPENING[name][0]; w, hh = spec['wide'], spec['tall']
    h = CLEAR[st.lower] - .26   # the fascia hangs just under the cut, below the shaft lamp that sat across the 40 St brows
    p.quad((w / 2, m + .015, h), (-w, 0, 0), (0, 0, hh), 'ts_sign_faces', face_uv(register(spec)), 50)
    p.box(-w / 2, w / 2, m - .03, m + .015, h, h + hh, 'dark', 1, 'd+', 16)
    READABLE.append((p.room, p.put(0, m), p.put(1, m) - p.put(0, m), p.put(0, m + 1) - p.put(0, m), w / 2, st.h0 + h, st.h0 + h + hh, st.lower))
    sight_face(f'brow {name}', st.lower, 'brow', p.put(0, m + .015), p.put(-1, m) - p.put(0, m), p.put(0, m + 1) - p.put(0, m),
        w, st.h0 + h, st.h0 + h + hh, ('stair', name))
    noted(f'brow {name}', st.lower, 'brow', p.put(-w / 2, m), p.put(w / 2, m), h, h + hh, 99)
    for a, to in F.promises(spec):
        q = p.put(0, -.8); f = p.put(0, m - .05) - p.put(0, m + .05); f = f / np.hypot(*f[:2])
        PLAN.spot(f'sign @ {f[0]:.3f} {f[1]:.3f} {a} {",".join(to)}', st.lower, q[0], q[1])
def live_countdown_platform(zone, q, wide=1.7, lines=4, shows=None, x=0.):
    p, ln, w = FRAME[zone]
    live_countdown(p, x, q, zone, wide, lines, shows if isinstance(shows, str) else zone, CLEAR[zone], 2.30, f'countdown {zone} q{q:.1f}')

def check_sightlines():
    """Nothing between a reader and any word, as far as the station allows a reader to stand.

    Every painted face and every lit countdown face gets eyes 1.65 m up at 12, 9, 6 and 3 m, along the
    main way people come to it, not from every lateral spot a person could invent. A board across an
    island is read from the keep-right aisle for that direction, a quarter of the island's width from the
    columns, because the crowd routes keep right and nobody walks through the column row; a stair board's
    path runs to the flight itself, even when the board hangs in a bay beside a column; a track board or a name along
    the island is read square on from the island; the face of a stair board that looks at the flight is
    read on the flight's own line, not from an aisle round its cheek; and a brow board is read by a rider
    on the flight's centreline, 1.65 m over the steps, at those distances where the flight is still there.
    The brow is the one face made to be read from another level. A stair board's back is read as somebody
    emerges, so it often has no same-level eye as far away as 3 m; the checker lists it under NO EYE rather
    than calling the stair's own ceiling bulkhead a sign failure. Apart from the brow, an
    eye only counts where the plan has floor on the board's own sheet at that spot -- its own island for a
    platform board, never a train -- with the columns and furniture the plan shuts off taken out, and where
    the straight way in does not cross more than a metre with no floor under it. That is what keeps a spot
    in a wall, on another level, or the far side of a stair well from counting, while a column standing in
    the walking line still does. A track board needs no floor under the track it hangs over, so only its
    reader's spot on the island is asked for.

    The words are a grid no coarser than .25 m across the face and five rows up it, inset .06 m at the ends
    and .04 m at the top and bottom, just in front of the paint. The raycast is the kit's Sight over the
    pieces the game draws from the board's zone, front faces only the way the game draws them, with two
    changes: HANGING is emptied while the tree is built, because Sight skips lamps that could go up and this
    test wants the lamps where they finally are, and glass is stepped through, because the game draws it
    clear. Tactile column plaques are not boards and are not here; they are read by hand at the column.

    A face with no fully clear eye on its main approach is class A, which is the failure that has to move
    or go. A face that's fully readable somewhere from 3 to 12 m but loses a column slice at another
    distance is class B, the way real stations work. No same-level eye at any tested distance is class C,
    always with its reason, and it never counts as a pass.
    """
    shut = {}
    for zone, ring, grow, keep in PLAN.shut:
        if grow > 900: continue   # a gate lane, not something taken away
        on = PLAN.on[PLAN.sheet[zone]]; shut.setdefault(PLAN.sheet[zone], set()).update(
            c for c in around(ring, grow) if c in on and on[c][0] == zone and c not in set(keep))
    def floor(zone, x, d):
        c = (math.floor(x / .25), math.floor(d / .25)); v = PLAN.on[PLAN.sheet[zone]].get(c)
        if not v or c in shut.get(PLAN.sheet[zone], ()) or v[0].startswith('tr_') or (zone in FRAME and v[0] != zone): return None
        return v
    link = {z: {z} for z in PLAN.names}
    for a, b in NEXT: link[a].add(b); link[b].add(a)
    open_ = [[z for z in PLAN.names if z.startswith(('irt_', 'tr_irt')) and not z.startswith('irt_40')],
             [z for z in PLAN.names if z.startswith(('bmt_', 'tr_bmt')) and not z.startswith('bmt_40')]]
    trees = {}
    def tree(zone):
        seen = set().union(*(link[y] for y in link[zone]), *(o for o in open_ if zone in o))
        pieces = tuple(sorted({PIECE_OF[z] for z in seen if z in PIECE_OF}))
        if pieces not in trees:
            lamps = HANGING[:]; HANGING.clear()
            try: sight = Sight([ROOMS[n] for n in pieces])
            finally: HANGING.extend(lamps)
            trees[pieces] = (sight, [(n, q[3].rstrip('*')) for n in pieces for q in ROOMS[n].q])
        return trees[pieces]
    def blocker(sight, meta, a, b):
        a, b = sight.V(tuple(a)), sight.V(tuple(b)); way = (b - a).normalized(); left = (b - a).length - .004
        for _ in range(40):
            q, n, i, far = sight.T.ray_cast(a, way, left)
            if q is None: return None
            if n.dot(way) < 0 and meta[i][1] != 'glass': return meta[i]
            a = q + way * .003; left -= far + .003
            if left <= 0: return None
        return None
    def eyes(label, zone, kind, centre, along, looks, how, approach=None):
        centre = centre if approach is None else approach   # the path people walk, which a board in a side bay is read from at a slight angle
        if isinstance(how, tuple):
            st = STAIR[how[1]]
            for far in (12., 9., 6., 3.):
                e = centre + looks * far; d = st.p.back(e[0], e[1])[1]
                if 0 <= d <= st.ln:
                    q = st.p.put(0, d); yield far, 'on the flight', np.array([q[0], q[1], st.step(q[0], q[1]) + 1.65])
            return
        spots = [(0., 'centre')]
        if how == 'auto' and zone in FRAME and zone != 'shuttle':
            p, ln, iw = FRAME[zone]; here = np.array(p.back(*centre[:2])); way = np.array(p.back(*(centre + looks)[:2])) - here
            if abs(way[1]) > abs(way[0]):
                across_ = np.array(p.back(*(centre + along)[:2])) - here
                x = -math.copysign(iw / 4, way[1]); spots = [((x - here[0]) / across_[0], f'keep-right aisle {x:+.1f}')]   # the reader travels against looks, so this is their right
        for side, tag in spots:
            for far in (12., 9., 6., 3.):
                e = centre + looks * far + along * side; v = floor(zone, e[0], e[1])
                if not v: continue
                if kind != 'track':
                    front = centre + looks * .5 + along * side; n = max(2, math.ceil((far - .5) / .25)); run = worst = 0
                    for i in range(n + 1):
                        q = e + (front - e) * i / n; run = 0 if floor(zone, q[0], q[1]) else run + 1; worst = max(worst, run)
                    if worst * (far - .5) / n > 1.0: continue
                yield far, tag, np.array([e[0], e[1], v[1] + 1.65])
    classes, used, bad_eyes = {'A': [], 'B': [], 'C': [], 'clear': []}, 0, 0
    for label, zone, kind, centre, along, looks, wide, z0, z1, how, approach in SIGHT_FACES:
        sight, meta = tree(zone); mine = list(eyes(label, zone, kind, centre, along, looks, how, approach)); hits, clear = [], []
        for far, tag, eye in mine:
            used += 1; bad = {}; total = 0
            for u in np.linspace(-wide / 2 + .06, wide / 2 - .06, max(5, int(wide / .25) + 1)):
                for z in np.linspace(z0 + .04, z1 - .04, 5):
                    total += 1; hit = blocker(sight, meta, eye, np.array([centre[0], centre[1], z]) + along * u + looks * .015)
                    if hit: bad[hit[1]] = bad.get(hit[1], 0) + 1
            if bad:
                bad_eyes += 1; hits.append(f"{far:.0f} m {tag}: {sum(bad.values())}/{total} words behind " +
                    ', '.join(f'{m} x{n}' for m, n in sorted(bad.items(), key=lambda q: -q[1])))
            else: clear.append(f'{far:.0f} m {tag}')
        where = f'{label} in {zone} at ({centre[0]:.1f}, {centre[1]:.1f})'
        if not mine:
            why = ('read as somebody emerges from the flight; no same-level floor as far away as 3 m on its line' if label.endswith(' back') and label.startswith(('top ', 'foot ', 'mouth '))
                else 'the square-on spot is off the island or in shut-off furniture at every tested distance' if kind == 'track' or label.startswith('name ')
                else 'its main approach crosses a well, a wall or another level, with no same-level floor at 12/9/6/3 m')
            classes['C'].append(f'{where} -- {why}')
        elif hits and not clear: classes['A'].append(f"{where} -- no clear eye; " + '; '.join(hits))
        elif hits: classes['B'].append(f"{where} -- fully readable at {', '.join(clear)}; " + '; '.join(hits))
        else: classes['clear'].append(where)
    print(f"sign sightlines: {len(SIGHT_FACES)} faces, {used} main-approach eyes, {len(classes['A'])} class A unreadable, "
          f"{len(classes['B'])} class B readable with a slice blocked somewhere, {len(classes['clear'])} clear everywhere, "
          f"{len(classes['C'])} class C no same-level eye ({bad_eyes} blocked eyes in all)")
    for k in 'ABC':
        for q in classes[k]: print(f'  SIGHT {k}', q)
    return classes

def check_boards():
    """The rules a board has to keep, checked where it was placed rather than remembered in a report."""
    bad = []
    def seg_dist(a, b, c, d):
        def point(p, a, b):
            v = np.array(b) - a; t = 0 if (v @ v) == 0 else np.clip((np.array(p) - a) @ v / (v @ v), 0, 1)
            return float(np.linalg.norm(np.array(p) - (np.array(a) + v * t)))
        return min(point(a, c, d), point(b, c, d), point(c, a, b), point(d, a, b))
    columns = [(n, (x, d)) for n, x, d in COLUMNS]
    for n, (p, ln, w) in FRAME.items():
        if n == 'shuttle': continue
        for i, q in enumerate(np.arange(5.7, ln - 3, 4.57)):
            if not near_stair(n, *p.put(0, q)[:2], 2.2) and all(abs(q - t) > 1.1 for t in [*np.arange(28, ln, 48.), *np.arange(18, ln, 44.)]):
                columns.append((n, tuple(float(v) for v in p.put(0, q)[:2])))
    for label, zone, kind, a, b, bottom, top, bay in PLACED:
        wide = math.dist(a, b)
        if kind == 'walk' and bottom < 2.295: bad.append(f'{label}: {bottom:.2f} m of air')
        if kind == 'walk' and wide > bay + .01: bad.append(f'{label}: {wide:.2f} m in a {bay:.2f} m bay')
        if kind == 'track' and bottom < 2.55: bad.append(f'{label}: track board at {bottom:.2f} m')
        if zone in CLEAR and kind != 'brow' and top > CLEAR[zone] + (.17 if kind == 'track' else .01): bad.append(f'{label}: top {top:.2f} over a {CLEAR[zone]} m ceiling')
        for n, c in columns:
            if n == zone and kind in ('walk',) and seg_dist(a, b, c, c) < .24: bad.append(f'{label}: a column at {c} is through it')
    for i, (label, zone, kind, a, b, bottom, top, bay) in enumerate(PLACED):
        for other, z2, k2, c, d, bot2, top2, _ in PLACED[i + 1:]:
            if zone == z2 and bottom < top2 and bot2 < top and seg_dist(a, b, c, d) < .18:
                bad.append(f'{label} and {other} are in front of each other')
    print(f'sign checker: {len(PLACED)} boards and cases, {len(bad)} problems')
    for q in bad: print('  SIGN', q)
    check_sightlines()
    return bad

PLAN.spot('signplace bryant_park @', 'bryant', *mid(at((6120, 2640)), at((6060, 2730))))

# ---- halls
def grid(zone, x, d): return tuple(frame_of(zone, room_of(zone)).put(x, d)[:2])

# ---- the stairs in the halls.  A flight gets the words read at its kind of mouth, and a twin flight that the
# walks did not happen to read gets the same face rather than a made-up variation.  Backs are the reverse route
# in plain words, with no arrow where leaving the stair does not by itself choose a direction, because an arrow
# there would promise more than the mouth knows.  The 40 St platform stairs are absent on purpose, since the
# table found no board over them and the beam over the Broadway wells does that work.
def stair_beam(words, routes, to, cap=.085):
    return F.beam(F.arrow('v', .165), F.words(cap, words), F.circles(.125, routes), between=.07, to=[('v', to)])
def leaving(words, routes=()):
    return F.beam(F.exit_(.115), F.words(.08, words), *([F.circles(.125, routes)] if routes else []), between=.07)
for name in ('irt_down_upper0', 'irt_down_upper1', 'irt_down_upper2'):
    stair_top(name, *F.pair(stair_beam('Downtown & Brooklyn', '123', ('irt_down',)), leaving('Times Square', '7')))
for name in ('irt_up_upper0', 'irt_up_upper1', 'irt_up_upper2', 'irt_up_upper3'):
    stair_top(name, *F.pair(stair_beam('Uptown & The Bronx', '123', ('irt_up',), .09), leaving('Times Square', '7')))
stair_top('bmt_down_upper2', *F.pair(stair_beam('Downtown & Brooklyn only', 'NQRW', ('bmt_down',), .08),
    leaving('41 St & 7 Av', '1237')))
for name in ('bmt_down_upper0',):
    stair_top(name, *F.pair(F.hanging(F.arrow('v', .23), F.chair(.075), F.words(.09, 'Downtown', '& Brooklyn', pitch=.11),
            F.circles(.14, 'NQRW'), between=.07, to=[('v', ('bmt_down',))]),
        F.hanging(F.exit_(.15), F.words(.085, 'Times Square', '42 Street', pitch=.105), F.circles(.13, '123S'), between=.07)))
for name in ('bmt_up_upper0', 'bmt_up_upper1'):
    stair_top(name, *F.pair(stair_beam('Uptown & Queens', 'NQRW', ('bmt_up',), .10), leaving('Times Square', '123S')))
# One Broadway well really does carry circles and nothing else.  It is the north downtown flight here because
# the bridge board a few metres away has already said which way each island runs.
stair_top('bmt_down_upper1', *F.pair(F.beam(F.arrow('v', .18), F.circles(.17, 'NQRW'), tall=.25, between=.08,
        to=[('v', ('bmt_down',))]),
    F.beam(F.exit_(.13), F.words(.085, 'Times Square'), F.circles(.13, '123S'), tall=.25, between=.07)))
# ---- street stairs.  The fare lines stand now, but their paid-side Exit fascia is later work, written
# down at the bottom; this join only gets the boards below out of the bars' way.  The words
# go on the stair a rider can actually take, and the back is the entry side, read at the north entrance and the
# honest reverse everywhere else.  The north entrance says 43 Street, because that is where it comes out.
def street_stair(name, lines, goal, routes='1237'):
    stair_foot(name, *F.pair(
        F.hanging(F.arrow('^', .23), F.exit_(.16), F.words(.105, *lines, pitch=.125), between=.07, to=[('^', (goal,))]),
        F.hanging(F.words(.105, 'Entry'), F.circles(.15, routes), between=.08)))
street_stair('ex_41_7', ('41 St & 7 Av', 'NW corner'), 'ex_41_7')
street_stair('ex_41_bway', ('41 Street & Broadway',), 'ex_41_bway', 'NQRW')
street_stair('ex_42_7w', ('Times Square-42 Street', '& 7 Avenue'), 'ex_42_7w')
street_stair('ex_42_bway', ('42 St & Broadway',), 'ex_42_bway', 'NQRWS')
street_stair('ex_40_7', ('40 Street & 7 Avenue',), 'ex_40_7', '123')
street_stair('ex_40_bway_w', ('40 Street & Broadway',), 'ex_40_bway_w', 'NQRW')
street_stair('ex_40_bway_e', ('40 Street & Broadway',), 'ex_40_bway_e', 'NQRW')
stair_foot('ex_42_north', *F.pair(
    F.hanging(F.arrow('^', .23), F.exit_(.18), F.words(.11, 'Times Square', '43 Street & Broadway', pitch=.13),
        between=.07, to=[('^', ('ex_42_north',))]),
    F.hanging(F.words(.11, 'Entry'), F.circles(.13, 'NQRWS', '1237'), between=.08)))
# People going north through the tall north entrance meet the trains before the stair.  This is the one hall
# with ceiling to spare, and the case still keeps its own rods a few metres clear of the board.
live_countdown_across('north_ent', grid('north_ent', 8.4, 92.4), -29, 1.6, 4, ('irt_down', 'irt_up'), bottom=2.30)

# ---- 41 St.  The corridor is thirteen metres wide at the east end and its columns stand in two rows, so the
# boards centre in the aisle between those rows, nudged off the plain grid spots where a beam, a tray or a
# column stood in front of the words; the sightline checker at the bottom is what measured those nudges.
# Westbound first, over the downtown mouth and then on toward the escalators.  The spare Av after corner is on
# the real board, so it stays.  The backs of both are the reverse route east, not read faces.
beam_at('upper_41', grid('upper_41', -38.4, -12.0), 61, *F.pair(   # front westbound, east of the 1 2 3 mouths
    F.beam(F.arrow('^', .165), F.exit_(.115), F.words(.08, '41 St & 7 Av NW corner Av'), F.rule(),
        F.words(.08, 'Downtown & Bklyn'), F.circles(.12, '123'), F.arrow('v>', .165), between=.055, pad=.06,
        to=[('^', ('ex_41_7',)), ('v>', ('irt_down',))]),
    F.beam(F.arrow('^', .165), F.words(.085, 'Times Square'), F.circles(.12, '1237'), between=.07,
        to=[('^', ('irt_up', 'seven'))])))
beam_at('upper_41', grid('upper_41', -23.4, -7.0), 61, *F.pair(   # front westbound in the north aisle, since the escalator well takes the middle
    F.beam(F.arrow('^', .165), F.circles(.12, 'ACE7'), F.words(.08, '8 Av & Port Authority via passageway'),
        between=.07, to=[('^', ('seven', 'port_authority'))]),
    F.beam(F.arrow('^', .165), F.exit_(.115), F.words(.08, '41 St & Broadway'), F.circles(.12, 'NQRW'), between=.07,
        to=[('^', ('ex_41_bway', 'bmt_down'))])))
# Eastbound at the mouth of the 7 Avenue arm, where 42 St turns off to the left and Broadway carries on down
# the hall.  Only the Broadway group has an arrow on the real face.
across('upper_41', grid('upper_41', -26.4, -7.0), -119, *F.pair(   # front eastbound
    F.hanging(F.exit_(.15), F.words(.07, 'Times Sq', '42 Street', pitch=.09), F.circles(.11, 'NQRW', 'S'), F.rule(),
        F.words(.07, '41 St &', 'Bway', pitch=.09), F.arrow('^>', .23), between=.06, to=[('^>', ('ex_41_bway', 'bmt_down'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, '41 St & 7 Av', 'Port Authority', pitch=.09),
        F.circles(.11, '1237', 'ACE'), between=.06, to=[('^', ('ex_41_7', 'seven'))])), bottom=2.30, bay=4.8)
# The long way back, then the beam over the Broadway opening.  They face opposite ways a bay and a half apart,
# which is how the hall signs a choice it does not trust anybody to remember.
across('upper_41', grid('upper_41', 7.2, -11.5), 61, *F.pair(   # front westbound
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.06, '7 Avenue', '8 Avenue', 'Port Authority', pitch=.08),
        F.circles(.16, '1237ACE'), between=.07, to=[('^', ('ex_41_7', 'irt_down', 'irt_up', 'seven'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, '41 St &', 'Broadway', pitch=.09), F.circles(.13, 'NQRW'),
        between=.07, to=[('^', ('ex_41_bway', 'bmt_down'))])), bottom=2.30, bay=4.8)
beam_at('upper_41', grid('upper_41', 16.2, -11.5), -119, *F.pair(   # front eastbound, before the hall narrows
    F.beam(F.arrow('^', .165), F.exit_(.115), F.words(.085, 'Times Square, 42 St, 7 Av & Broadway'),
        F.circles(.12, 'NQRWS'), between=.055, pad=.06, to=[('^', ('bmt_down', 'shuttle', 'ex_41_bway'))]),
    F.beam(F.arrow('^', .165), F.exit_(.115), F.words(.085, '41 St & 7 Av'), F.circles(.12, '1237'), between=.07,
        to=[('^', ('ex_41_7', 'seven', 'irt_down', 'irt_up'))])))

# ---- the 7 Avenue arm.  Both faces were read in this arm, though they may be two boards rather than two sides
# of one, and the table says so.  The board keeps over the west aisle, clear of the centre columns.  Our ceiling
# and a proper bottom height leave no room for the countdown above it, so the case hangs a few metres south on
# its own rods and a rider going north reads the trains first.
live_countdown_across('upper_7ave', grid('upper_7ave', -24.3, 12.4), -29, 1.6, 4, ('irt_down', 'irt_up'), bottom=2.30)
across('upper_7ave', grid('upper_7ave', -24.3, 16.5), -29, *F.pair(   # front northbound to 42 St
    F.hanging(F.arrow('^', .23), F.exit_(.18), F.chair(.075), F.words(.062, '42 Street', '7 Avenue', 'Times Sq', pitch=.082),
        F.circles(.11, 'NQRWS', align='top'), F.rule(), F.circles(.11, 'BD', 'FM'), F.arrow('^', .23), between=.06, pad=.07,
        to=[('^', ('bmt_down', 'bmt_up', 'shuttle', 'bryant_park'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.125), F.words(.07, '41 St &', '7 Av', '{A}{C}{E}', pitch=.082), F.rule(),
        F.arrow('^', .23), F.chair(.075), F.circles(.135, '1237', align='top'), between=.06, pad=.07,
        to=[('^', ('irt_down', 'irt_up', 'seven', 'port_authority'))])), bottom=2.30, bay=4.57)

# ---- 42 St, west and middle.  The arm arrives in the main hall in ours rather than the west room, so the board
# with no words but Exit stands at the junction it was read at, in the zone that owns that floor.
across('hall42', grid('hall42', -20.0, 53.2), -29, *F.pair(   # front northbound out of the 7 Avenue arm
    F.hanging(F.arrow('^', .23), F.circles(.11, 'BD', 'FM'), F.exit_(.15), F.chair(.075), F.circles(.17, 'NQRWS'),
        F.arrow('^>', .23), between=.06, to=[('^', ('bryant_park',)), ('^>', ('bmt_down', 'bmt_up', 'shuttle'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, '41 St & 7 Av', 'Port Authority', pitch=.09),
        F.circles(.11, '1237', 'ACE'), between=.06, to=[('^', ('ex_41_7', 'seven', 'port_authority'))])),
    bottom=2.30, bay=5.6)
# North of the downtown stair the hall is a choice between the two corners, and the longest board in the halls
# makes it with an arrow at each end.  Its circles stack in two rows here rather than running seven metres,
# because a board wider than the bay would take a column through the words.  The back is for the stair behind you.
across('hall42_w', grid('hall42_w', -45.25, 69.6), -29, *F.pair(   # front northbound, 7 Av left and Broadway right
    F.hanging(F.arrow('<', .23), F.exit_(.14), F.words(.07, '42 St & 7 Av', 'Times Sq', pitch=.09),
        F.circles(.11, '123NQRW', 'SBDFM'), F.words(.07, '42 St &', 'Broadway', pitch=.09), F.exit_(.14),
        F.arrow('>', .23), tall=.30, between=.055, pad=.06,
        to=[('<', ('ex_42_7w',)), ('>', ('bmt_down', 'bmt_up', 'shuttle', 'ex_42_bway'))]),
    F.hanging(F.arrow('^', .23), F.words(.075, 'Downtown', '& Brooklyn', pitch=.095), F.circles(.14, '123'),
        between=.07, to=[('^', ('irt_down',))])), bottom=2.30, bay=4.8, approach=grid('hall42_w', -44.5, 69.6))   # three quarters of a metre west of the walking line, out from under the cream pipe
# Westbound toward both 1 2 3 stairs.  The exit group kept only the words that could be read, and the three
# groups stack their circles under three short lines so the board stays inside one bay of the main hall.
across('hall42', grid('hall42', -22.4, 62.2), 61, *F.pair(   # front westbound, uptown down to the left
    F.hanging(F.arrow('v<', .23), F.stack(F.words(.065, 'Uptown &', 'The Bronx', pitch=.08), F.circles(.10, '123'), between=.015),
        F.rule(), F.arrow('^', .23), F.stack(F.words(.065, 'Downtown &', 'Brooklyn', pitch=.08), F.circles(.10, '123'), between=.015),
        F.rule(), F.arrow('^', .23), F.exit_(.13), F.words(.065, 'Times Sq', '42 St & 7 Av', pitch=.08),
        between=.05, pad=.06, to=[('v<', ('irt_up',)), ('^', ('irt_down', 'ex_42_7w'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, 'Times Square', '42 St & Broadway', pitch=.09),
        F.circles(.11, 'NQRWS', 'BDFM'), between=.06, to=[('^', ('bmt_down', 'bmt_up', 'shuttle', 'ex_42_bway'))])),
    bottom=2.30, bay=5.6)
# Southbound in the middle of the hall, over the way down to Broadway.  The 7 and the uptown 1 2 3 are both off
# to the right from here, which is what the two diagonals on the read face say.
beam_at('hall42', grid('hall42', 2.8, 67.2), 151, *F.pair(   # front southbound; a beam board, so it takes the grid line
    F.beam(F.arrow('^', .20), F.circles(.105, 'BDFM', 'NQRWS', between=.014), F.rule(), F.circles(.105, 'ACE', '7', between=.014), F.arrow('^>', .20),
        F.rule(), F.words(.07, 'Uptown &', 'The Bronx', pitch=.085), F.circles(.11, '123'), F.arrow('v>', .20),
        tall=.25, between=.055, pad=.06,
        to=[('^', ('bmt_down', 'bmt_up', 'shuttle')), ('^>', ('seven', 'port_authority')), ('v>', ('irt_up',))]),
    F.beam(F.arrow('^', .20), F.exit_(.13), F.words(.075, '42 St & Broadway', '43 St & Broadway', pitch=.09),
        tall=.25, between=.07, to=[('^', ('ex_42_bway', 'ex_42_north'))])))

# ---- 42 St, east.  Two tall boards and the shuttle approach carry a room with almost nothing else in it.  The
# Broadway twin's arrow was cut off in every walk, so it points straight rather than borrowing a diagonal, and
# its back sends riders down to the trains they came from.
across('hall42', grid('hall42', 24.7, 72.0), -29, *F.pair(   # front northbound to the Broadway corner, on the line down to the Broadway arm
    F.tall_board(F.arrow('^', .34), F.exit_(.17), F.words(.09, 'Times Square', '42 Street &', 'Broadway', pitch=.115),
        F.circles(.11, 'NQRW', '1237', 'ACE'), between=.07, to=[('^', ('ex_42_bway',))]),
    F.tall_board(F.arrow('^', .34), F.words(.09, 'Broadway', 'Trains', pitch=.115), F.circles(.11, 'NQRW', '1237'),
        between=.07, to=[('^', ('bmt_down', 'bmt_up'))])), bottom=2.30, bay=5.6)
live_countdown_across('hall42', grid('hall42', 31.6, 76.5), -119, 1.6, 4, ('irt_down', 'irt_up'), bottom=2.30)
across('hall42', grid('hall42', 33.0, 74.0), -119, *F.pair(   # front eastbound to the shuttle stairs
    F.hanging(F.circles(.17, 'S'), F.words(.09, 'Shuttle to', 'Grand Central', pitch=.11), F.chair(.075),
        F.circles(.11, 'BD', 'FM'), F.arrow('^>', .23), between=.06, to=[('^>', ('shuttle', 'bryant_park'))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, 'Times Square', '42 St & 7 Av', pitch=.09),
        F.circles(.11, '1237', 'ACE'), between=.06, to=[('^', ('irt_down', 'irt_up', 'seven', 'ex_42_7w'))])),
    bottom=2.30, bay=5.6)
across('hall42', grid('hall42', 38.2, 69.5), 61, *F.pair(   # front westbound, in the south aisle
    F.tall_board(F.arrow('^', .34), F.exit_(.17), F.words(.09, 'Times Square', '42 Street &', '7 Avenue', pitch=.115),
        F.circles(.11, 'NQRW', '1237', 'ACE'), F.chair(.07), between=.07,
        to=[('^', ('bmt_down', 'bmt_up', 'irt_down', 'irt_up', 'seven', 'ex_42_7w'))]),
    F.tall_board(F.arrow('^', .34), F.circles(.17, 'S'), F.words(.09, 'Shuttle to', 'Grand Central', pitch=.115),
        F.circles(.11, 'BD', 'FM'), between=.07, to=[('^', ('shuttle', 'bryant_park'))])), bottom=2.30, bay=5.6)

# ---- Broadway.  The opening board stands in the east arm out of the main hall, because that is the way in:
# Queens straight on, Brooklyn off to the right, and the hall straight back the way you came.  The two crossing
# boards sit on the bridges at either end of the wells and face the stairs below them.  Their backs send riders
# north along the east corridor to the hall, since a diagonal from a bridge only promises a well.
across('upper_bway', grid('upper_bway', 41.0, 54.0), 167, *F.pair(   # front southbound in the east arm
    F.hanging(F.arrow('^', .23), F.words(.07, 'Uptown &', 'Queens', pitch=.09), F.chair(.07), F.lift(.07),
        F.circles(.15, 'NQRW'), F.words(.07, 'Downtown &', 'Brooklyn', pitch=.09), F.chair(.07), F.lift(.07),
        F.arrow('>', .23), between=.05, pad=.06, to=[('^', ('bmt_up',)), ('>', ('bmt_down',))]),
    F.hanging(F.arrow('^', .23), F.exit_(.15), F.words(.07, 'Times Square', '42 St & Broadway', pitch=.09),
        F.circles(.11, '123S', 'BDFM'), between=.06, to=[('^', ('shuttle', 'ex_42_bway', 'irt_down', 'irt_up'))])),
    bottom=2.30, bay=4.57, approach=grid('upper_bway', 40.5, 54.0))   # met earlier in the east arm, where the cream plant is not across a corner of either face
def crossing(d):
    beam_at('upper_bway', grid('upper_bway', 38.8, d), 167, *F.pair(   # front southbound between the wells
        F.beam(F.arrow('v<', .165), F.words(.09, 'Uptown & Queens'), F.circles(.14, 'NQRW'),
            F.words(.09, 'Downtown & Brooklyn'), F.arrow('v>', .165), between=.06, pad=.06,
            to=[('v<', ('bmt_up',)), ('v>', ('bmt_down',))]),
        F.beam(F.arrow('^', .165), F.exit_(.115), F.words(.085, 'Times Square'), F.circles(.12, '123S'),
            between=.07, to=[('^', ('shuttle', 'irt_down', 'irt_up'))])))
crossing(19.5); crossing(37.25)   # a quarter metre south gives the north bridge front a clear main approach; beam_at already hangs it under the beam and plant
# The south board is the one whose two faces were both read, in different walks, and it is the proof that a back
# is not a mirror: the groups swap ends and the arrows change.  Westbound across the south walk, 41 St turns off
# down the left and 42 St carries on to the right.  The circles stack so one board fits the bay without shrinking
# a letter below the size the table read.
across('upper_bway', grid('upper_bway', 29.0, 16.0), 77, *F.pair(   # front westbound, then the read eastbound back
    F.hanging(F.arrow('<^', .23), F.words(.07, '41 St, Bway, 7 Av', 'Port Authority', pitch=.09), F.circles(.11, 'ACE', '7'),
        F.rule(), F.exit_(.14), F.words(.07, 'Times Sq-42 St', '7 Av Bway', pitch=.09), F.circles(.11, '123S', 'BDFM'),
        F.arrow('>', .23), between=.05, pad=.06,
        to=[('<^', ('seven', 'port_authority', 'ex_41_bway')), ('>', ('shuttle', 'irt_down', 'irt_up'))]),
    F.hanging(F.circles(.11, '123S', 'BDFM'), F.exit_(.14), F.circles(.11, 'ACE', '7'),
        F.words(.07, '41 St, Bway, 7 Av', 'Port Authority', pitch=.09), F.arrow('^>', .23), between=.055, pad=.06,
        to=[('^>', ('ex_41_bway', 'seven'))])), bottom=2.30, bay=4.57)

# ---- 40 St on Broadway.  There is no transfer here, and "via platform" is the honest part of the board, so it
# keeps its place even though the board has to stack its circles to fit between the wells.  The back is the
# reverse route: the islands swap sides, and the transfer still goes through a platform.
beam_at('bmt_40', grid('bmt_40', 38.8, -91.9), 167, *F.pair(   # front southbound over the wells
    F.beam(F.arrow('v<', .20), F.circles(.105, '1237', 'SACE', between=.014), F.words(.07, 'via', 'platform', pitch=.085), F.rule(),
        F.arrow('v<', .20), F.words(.07, 'Uptown & Queens'), F.circles(.12, 'NQRW'), F.arrow('v>', .20),
        tall=.25, between=.055, pad=.06,
        to=[('v<', ('bmt_up',)), ('v>', ('bmt_down',))]),
    F.beam(F.arrow('^>', .20), F.circles(.105, '1237', 'SACE', between=.014), F.words(.07, 'via', 'platform', pitch=.085), F.rule(),
        F.arrow('<^', .20), F.words(.07, 'Downtown & Brooklyn'), F.circles(.12, 'NQRW'), F.arrow('^>', .20),
        tall=.25, between=.055, pad=.06,
        to=[('^>', ('bmt_up',)), ('<^', ('bmt_down',))])))

# ---- platforms
# side -1 is the west track of an island and +1 the east one. On the 1 2 3 the express runs between the islands,
# and on Broadway the Q does, so neither line can borrow the other island's choice board.
PLATFORM_TRACKS = {
    'irt_down': {-1: ('Local', '1', 'irt_down_local'), 1: ('Express', '23', 'irt_down_express')},
    'irt_up': {-1: ('Express', '23', 'irt_up_express'), 1: ('Local', '1', 'irt_up_local')},
    'bmt_down': {-1: ('Local', 'NRW', 'bmt_down_local'), 1: ('Express', 'Q', 'bmt_down_express')},
    'bmt_up': {-1: ('Express', 'Q', 'bmt_up_express'), 1: ('Local', 'NRW', 'bmt_up_local')},
}
IRT_TRANSFER = ('bmt_down', 'bmt_up', 'seven', 'shuttle')
BMT_TRANSFER = ('irt_down', 'irt_up', 'seven', 'shuttle')

# ---- the eight service boards, with only the words that could be read
#
# A cut heading keeps only its readable end, and a route block that nobody could finish ends at its last complete
# line. That leaves black on a few boards, which the real ones have anyway. The downtown Q keeps its late-night
# block at the far end for the same reason.
def _service_board(heading, routes, least=0., cap=.095, gap=.24):
    items = [F.words(.09, *heading, pitch=.115, align='top')]
    for routes_, lines in routes:
        items += [F.gap(gap), F.circles(.20, routes_, align='top'),
                  F.words(cap, *lines, pitch=.12, align='top')]
    return F.service(*items, between=.07, pad=.10, least=least)

SERVICE_BOARDS = {
    ('irt_down', -1): _service_board(('Downtown', 'via 7 Av local'), (
        ('1', ('To South Ferry', 'Late nights {2} to Bklyn also stops here')),), least=4.5),
    ('irt_down', 1): _service_board(('Downtown & Bklyn', 'via 7 Av Express'), (
        ('2', ('To Flatbush Av', 'Late nights on local track')),
        ('3', ('To New Lots Av', 'Late nights take {2} to Franklin Av for {4}')))),
    ('irt_up', -1): _service_board(('Uptown & The Bronx', 'via Bwy Express'), (
        ('2', ('To Wakefield-241 St', 'Late nights on local track')),
        ('3', ('To Harlem-148 St', 'all times')))),
    ('irt_up', 1): _service_board(('Uptown & The Bronx', 'via Bwy Local'), (
        ('1', ('To Van Cortlandt Pk-242 St', 'Late nights {2} to Wakefield-241 St also stops here.')),)),
    ('bmt_down', -1): _service_board(('Downtown &', 'Brooklyn via', 'Broadway'), (
        ('N', ('To Coney Island via Sea Beach', 'Weekdays express, weekends local.',
               'Late nights local via Lower Manhattan')),
        ('R', ('Local to Bay Ridge.', 'Late nights take {N}{Q}', 'to Dekalb Av for {R}')),
        ('W', ('Local to Whitehall St.',))), cap=.088, gap=.18),
    ('bmt_down', 1): F.service(
        F.words(.09, 'Express', align='top'), F.gap(.24), F.circles(.20, 'Q', align='top'),
        F.words(.095, 'To Coney Island-Stillwell Av', 'via Brighton Local', pitch=.12, align='top'),
        F.gap(.55), F.words(.095, 'Late nights {Q} Local', 'on opposite track', pitch=.12, align='top'),
        between=.07, pad=.10, least=5.0),
    ('bmt_up', -1): _service_board(('Express',), (
        ('Q', ('To 96 St/2 Av.', 'Late nights local on opposite track')),), least=5.0),
    # The proof board's words and spacing, kept as they were. Its last real block couldn't be read, so the board
    # ends with the R rather than inventing the rest.
    ('bmt_up', 1): F.service(
        F.words(.09, 'Uptown &', 'Queens via', 'Bway Local', pitch=.115), F.gap(.26),
        F.circles(.20, 'NW', align='top'),
        F.words(.095, 'To Astoria-Ditmars Blvd,', 'Either train', pitch=.12, align='top'), F.gap(.32),
        F.circles(.20, 'R', align='top'),
        F.words(.095, 'To Forest Hills-71 Av. Late nights', 'take {N} to Lex Av-59 St, then',
                'Downtown {4}{6} to 51 St for {E}', pitch=.12),
        between=.07, pad=.10),
}

# ---- exit and transfer boards in the same band
#
# Each end is (lines, circle rows, what its arrow promises). The builder puts an end at the geographic end it
# names, whichever track the board hangs over: facing the east track, north is to your left, and facing the west
# track it is to your right. Writing the boards by the face instead would get half the arrows backwards.
# Wheelchair and elevator marks stay off these boards because the game has no elevator for them to promise.
EXIT_ENDS = {
    'irt40': (('40 St &', '7 Av'), (), ('ex_40_7',)),
    'irt41pa': (('41 Street &', '7 Avenue', 'Port Authority'), ('ACEBDFM', 'NQRWS7'), IRT_TRANSFER),
    'irt42': (('42 Street &', '7 Avenue', 'Times Sq'), ('BDFMS', 'NQRW'), ('shuttle', 'bmt_down', 'bmt_up')),
    'irt_north': (('40 St & 7 Av', '41 Street', 'Port Authority'), ('ACEBDFM', 'NQRWS7'), IRT_TRANSFER),
    'bmt40': (('40 Street', 'Broadway'), (), ('ex_40_bway_w', 'ex_40_bway_e')),
    'bmt_down_north': (('41 Street', '42 Street', 'Port Authority'), ('ACEBDFM', 'S1237'), BMT_TRANSFER),
    'bmt_up_north': (('Times Sq', '42 Street', 'PABT'), ('ACEBDFM', 'S1237'), BMT_TRANSFER),
    'bmt42': (('Times Sq', '42 Street', 'PABT'), ('ACEBDFM', 'S1237'), BMT_TRANSFER),
    'bmt_from_south': (('40 Street', 'Broadway', 'Times Sq-42 St'), ('ACEBDFM', 'S1237'), BMT_TRANSFER),
    # Boards whose arithmetic spot sits past the crossover get only the circles that way
    # really serves. A south arrow near the north stair still leads to the 7, but sending
    # somebody that way for the shuttle is a detour the sign test now measures.
    'irt41_noshuttle': (('41 Street &', '7 Avenue', 'Port Authority'), ('ACEBDFM', 'NQRW7'), ('bmt_down', 'bmt_up', 'seven')),
    'irt41_seven': (('41 Street &', '7 Avenue', 'Port Authority'), ('ACE', '7'), ('seven', 'port_authority')),
    'bmt42_noseven': (('Times Sq', '42 Street', 'PABT'), ('ACEBDFM', 'S123'), ('irt_down', 'irt_up', 'shuttle')),
    'irt42_shuttle': (('42 Street &', '7 Avenue', 'Times Sq'), ('BDFMS',), ('shuttle',)),
    'bmt41_seven': (('41 Street', '42 Street', 'Port Authority'), ('ACE', '7'), ('seven', 'port_authority')),
}

def _track_exit(side, south, north):
    """One exit board over a track. south and north name ends in EXIT_ENDS, and either may be None where the
    stairs really are all one way, as they are past the last flight at the north end of Broadway."""
    left = 'south' if side < 0 else 'north'
    named = {'south': south, 'north': north}
    items, to = [], []
    for at_left, where in ((True, left), (False, 'north' if left == 'south' else 'south')):
        key = named[where]
        if key is None:
            if at_left: items.append(F.gap(1.60))   # the one real group keeps its own end of the board
            continue
        lines, rows, goals = EXIT_ENDS[key]
        arrow = '<' if at_left else '>'
        body = [F.exit_(.14), F.words(.09, *lines, pitch=.115)]
        if rows: body.append(F.circles(.125, *rows, between=.016))
        if items and items[-1]['kind'] != 'gap': items.append(F.gap(.55))
        items += [F.arrow(arrow, .26), *body] if at_left else [*body[::-1], F.arrow(arrow, .26)]
        to.append((arrow, goals))
    return F.tall_board(*items, between=.055, pad=.09, least=5.0 if south is None or north is None else 0., to=to)

# The band, island by island. A number with 'service' repeats that track's service board; a pair of end names is
# an exit board whose words know which stairs the rider has already passed. The two tracks of an island are out
# of step except where a stair really lines them up, notably the uptown Broadway pair at its 40 St foot.
TRACK_BAND = {
    'irt_down': {
        -1: [(9, 'service'), (32, ('irt40', 'irt41pa')), (54, 'service'), (72, ('irt40', 'irt41pa')),
             (98, 'service'), (122, ('irt41pa', 'irt42_shuttle')), (148.5, 'service')],
        1: [(12, (None, 'irt_north')), (35, 'service'), (58, ('irt40', 'irt41pa')), (84, 'service'),
            (108, ('irt41_noshuttle', 'irt42')), (132, 'service'), (150.5, ('irt41_seven', 'irt42'))],
    },
    'irt_up': {
        -1: [(14, (None, 'irt_north')), (38.5, 'service'), (62, ('irt40', 'irt41pa')), (88, 'service'),
             (112, ('irt41_seven', 'irt42')), (136, 'service'), (154, ('irt41_seven', 'irt42'))],
        1: [(12, 'service'), (34, ('irt40', 'irt41pa')), (58, 'service'), (80, ('irt40', 'irt41pa')),
            (104, 'service'), (128, ('irt41_seven', 'irt42')), (150, 'service')],
    },
    'bmt_down': {
        -1: [(13.5, 'service'), (36, (None, 'bmt_from_south')), (62, 'service'), (90, ('bmt40', 'bmt_down_north')),
             (114, 'service'), (137, ('bmt40', 'bmt_down_north')), (160.5, 'service'),
             (188, ('bmt_down_north', None))],
        1: [(18, (None, 'bmt_from_south')), (41.5, 'service'), (68, ('bmt40', 'bmt_down_north')), (94, 'service'),
            (120.5, ('bmt40', 'bmt_down_north')), (146, 'service'), (174, ('bmt41_seven', 'bmt42_noseven')),
            (198, 'service')],
    },
    'bmt_up': {
        -1: [(20, (None, 'bmt_from_south')), (55, 'service'), (78, ('bmt40', 'bmt_up_north')), (104, 'service'),
             (130, ('bmt40', 'bmt_up_north')), (156, 'service'), (184, ('bmt_up_north', None))],
        1: [(16, 'service'), (36, (None, 'bmt_from_south')), (54, 'service'), (82, ('bmt40', 'bmt_up_north')),
            (108, 'service'), (134, ('bmt40', 'bmt_up_north')), (160, 'service'), (186, ('bmt_up_north', None))],
    },
}
for _zone, _tracks in TRACK_BAND.items():
    for _side, _boards in _tracks.items():
        for _q, _what in _boards:
            track_board(_zone, _side, _q,
                        SERVICE_BOARDS[(_zone, _side)] if _what == 'service' else _track_exit(_side, *_what))

# ---- stair feet, their real backs, and the brow boards
#
# A rider coming off a flight needs the tracks, not the street they just left, so the back of a stair-foot board
# is the local and express choice. The Broadway version carries it in circles alone and the 1 2 3 version says
# the words too, which is how the two lines divide the work in the station.
def _choice(zone, left_side, tall=.45, circles=.17, words=None, arrow=.27, target=0.):
    sides = [PLATFORM_TRACKS[zone][s] for s in (left_side, -left_side)]
    groups = []
    for label, routes, _g in sides:
        group = ([F.words(words, label)] if words else []) + [F.circles(circles, routes)]
        groups.append(group)
    make = lambda gap: F.face(tall, F.arrow('<', arrow), *groups[0], F.gap(gap), *groups[1][::-1],
                              F.arrow('>', arrow), between=.065, pad=.09, to=[('<', (sides[0][2],)), ('>', (sides[1][2],))])
    # On the back of a long stair board the two choices belong at their own ends, not huddled at the left.
    return make(.24 + max(0., target - make(.24)['wide']))

def _brow(zone, left_side, shallow=False):
    if zone.startswith('irt'):
        # No circles on the 1 2 3 brow. Its 40 St flights also meet a much shallower ceiling cut than the long
        # flights to the upper halls, so that board is shorter rather than pretending the brow is taller.
        sides = [PLATFORM_TRACKS[zone][s][0] for s in (left_side, -left_side)]
        return F.face(.28 if shallow else .40, F.arrow('<', .20 if shallow else .30),
                      F.words(.125 if shallow else .155, sides[0]), F.gap(.34),
                      F.words(.125 if shallow else .155, sides[1]), F.arrow('>', .20 if shallow else .30),
                      between=.07, pad=.09, to=[('<', (PLATFORM_TRACKS[zone][left_side][2],)), ('>', (PLATFORM_TRACKS[zone][-left_side][2],))])
    return _choice(zone, left_side, tall=.42, circles=.22, arrow=.32)

STAIR_FRONTS = {
    # The blank black after the 40 St words is real, so least keeps the board long instead of closing it up.
    'irt40': F.tall_board(F.arrow('^', .30), F.exit_(.16), F.words(.10, '40 St &', '7 Av', pitch=.125),
                          between=.07, pad=.09, least=3.2, to=[('^', ('ex_40_7',))]),
    'irt41': F.tall_board(F.arrow('^', .30), F.exit_(.16), F.words(.10, '41 Street &', '7 Avenue', pitch=.125),
                          F.circles(.13, 'BDFMS', 'NQRW'), between=.07, pad=.09,
                          to=[('^', ('bmt_down', 'bmt_up', 'shuttle'))]),
    'irt_lower': F.tall_board(F.arrow('v', .32), F.circles(.24, 'ACE7'),
                              F.words(.105, 'Port Authority', 'Bus Terminal', pitch=.13),
                              between=.08, pad=.09, least=3.0, to=[('v', ('seven',))]),
    'irt7ave': F.tall_board(F.arrow('^', .30), F.exit_(.16),
                            F.words(.095, 'Times Sq', '42 Street', '7 Avenue', pitch=.115),
                            F.circles(.13, 'BDFMS', 'NQRW'), between=.07, pad=.09,
                            to=[('^', ('shuttle', 'bmt_down', 'bmt_up'))]),
    'irt42': F.tall_board(F.arrow('^', .30), F.exit_(.16), F.words(.10, '42 Street &', '7 Avenue', pitch=.125),
                          F.circles(.13, 'BDFMS', 'NQRW'), between=.07, pad=.09,
                          to=[('^', ('shuttle', 'bmt_down', 'bmt_up'))]),
    'bmt40': F.tall_board(F.arrow('^', .30), F.exit_(.16), F.words(.10, '40 Street &', 'Broadway', pitch=.125),
                          between=.07, pad=.09, least=3.0, to=[('^', ('ex_40_bway_w', 'ex_40_bway_e'))]),
    # The downtown 41 St board is the illuminated one, with the arrow under Exit and Port Authority under the
    # circles. The painter has no lamp behind a face, but it can at least keep the different layout.
    'bmt41': F.tall_board(F.stack(F.exit_(.14, block=.22), F.arrow('^', .17), between=.025),
                          F.words(.105, '41 Street', 'Broadway', '7 Avenue', pitch=.125),
                          F.stack(F.circles(.12, 'ACE', '1237'), F.words(.068, 'Port Authority'), between=.025),
                          tall=.50, between=.07, pad=.09, to=[('^', ('seven', 'irt_down', 'irt_up'))]),
    'bmt_bway': F.tall_board(F.arrow('^', .30), F.exit_(.16),
                             F.words(.095, 'Times Sq-42 St', 'Port Authority', pitch=.12),
                             F.circles(.105, 'ACEBDFM', 'S1237', between=.014), between=.07, pad=.09,
                             to=[('^', BMT_TRANSFER)]),
}

# (flight, island, front, the side on a descending rider's left, brow kind)
# The left side follows from which way the flight climbs in the current map. A flight climbing north puts the
# east track on that rider's left; one climbing south puts the west track there. The lower-mezzanine flights
# have no brow over the platform, because they go down through its floor, but a rider coming up from below still
# meets the back of the foot board. On both 1 2 3 islands that rider is walking south, so east is on their left.
PLATFORM_STAIRS = [
    ('irt_down_40', 'irt_down', 'irt40', -1, 'shallow'),
    ('irt_down_upper1', 'irt_down', 'irt41', 1, 'brow'),
    ('irt_down_lower', 'irt_down', 'irt_lower', 1, None),
    ('irt_down_upper0', 'irt_down', 'irt41', -1, 'brow'),
    ('irt_down_upper2', 'irt_down', 'irt42', 1, 'brow'),
    ('irt_up_40', 'irt_up', 'irt40', -1, 'shallow'),
    ('irt_up_upper0', 'irt_up', 'irt41', 1, 'brow'),
    ('irt_up_lower', 'irt_up', 'irt_lower', 1, None),
    ('irt_up_upper3', 'irt_up', 'irt41', -1, 'brow'),
    ('irt_up_upper1', 'irt_up', 'irt7ave', 1, 'brow'),
    ('irt_up_upper2', 'irt_up', 'irt42', 1, 'brow'),
    ('bmt_down_40', 'bmt_down', 'bmt40', 1, 'brow'),
    ('bmt_down_40n', 'bmt_down', 'bmt40', -1, 'brow'),
    ('bmt_down_upper2', 'bmt_down', 'bmt41', -1, 'brow'),
    ('bmt_down_upper0', 'bmt_down', 'bmt_bway', 1, 'brow'),
    ('bmt_down_upper1', 'bmt_down', 'bmt_bway', 1, 'brow'),
    ('bmt_up_40', 'bmt_up', 'bmt40', 1, 'brow'),
    ('bmt_up_40n', 'bmt_up', 'bmt40', -1, 'brow'),
    ('bmt_up_upper0', 'bmt_up', 'bmt_bway', 1, 'brow'),
    ('bmt_up_upper1', 'bmt_up', 'bmt_bway', 1, 'brow'),
]
for _name, _zone, _front, _left, _brow_kind in PLATFORM_STAIRS:
    _front = STAIR_FRONTS[_front]
    _back = _choice(_zone, _left, tall=_front['tall'], words=.115 if _zone.startswith('irt') else None, target=_front['wide'])
    stair_foot(_name, *F.pair(_front, _back))
    if _brow_kind: brow_board(_name, _brow(_zone, _left, _brow_kind == 'shallow'))

# The one crosswise board that isn't over a stair foot: the middle of the uptown Broadway island, in the gap
# between its two Broadway flights. Both flights climb north, though, and the gap is only 5.5 m short of the
# north foot at q 178 while the south foot is 20.5 m away, round the back of its own flight at q 152. So the
# read Times Sq face belongs to people walking north, and the other face names the next exit that way instead
# of promising transfers in the direction that takes a rider farther from the nearest flight to them.
_middle = F.tall_board(F.arrow('^', .30), F.exit_(.16),
                       F.words(.09, 'Times Sq-42 St', 'Port Authority', '24 hr booth', pitch=.11),
                       F.circles(.105, 'ACEBDFM', 'S1237', between=.014), tall=.50,
                       between=.07, pad=.09, least=3.2, to=[('^', BMT_TRANSFER)])
_middle_south = F.tall_board(F.arrow('^', .30), F.exit_(.16),
                             F.words(.095, '40 Street', 'Broadway', pitch=.12), tall=.50,
                             between=.07, pad=.09, to=[('^', ('ex_40_bway_w', 'ex_40_bway_e'))])
hang_board(FRAME['bmt_up'][0], 0, 172.5, *F.pair(_middle, _middle_south), CLEAR['bmt_up'], 2.35, 'bmt_up')

# ---- names along the islands and countdowns across them
#
# The 1 2 3 name is longer than Broadway's, but .22 m capitals are what fit the table's board length in this
# font; .25 m capitals would make it well over 4 m and leave almost nothing between its ends and the columns.
NAME_BOARDS = {
    'irt': F.face(.50, F.words(.22, 'Times Square-42 Street'), pad=.14),
    'bmt': F.face(.40, F.words(.21, 'Times Sq-42 St'), pad=.12),
}
PLATFORM_FURNITURE = {
    'irt_down': {'names': (44.54, 67.40, 140.52), 'countdowns': (28., 72.5, 125.5),
                 'shows': ('irt_down/local', 'irt_down/express')},
    'irt_up': {'names': (49.12, 71.97, 145.08), 'countdowns': (28., 67.8, 124.),
               'shows': ('irt_up/express', 'irt_up/local')},
    'bmt_down': {'names': (28.5, 106., 131.38), 'countdowns': (49.12, 124.5, 177.),
                 'shows': ('bmt_down/local', 'bmt_down/w', 'bmt_down/express')},
    'bmt_up': {'names': (44.54, 94.82, 140.52), 'countdowns': (49.12, 124.7, 136.9),
               'shows': ('bmt_up/express', 'bmt_up/local', 'bmt_up/w')},
}
for _zone, _spots in PLATFORM_FURNITURE.items():
    for _q in _spots['names']: name_along(_zone, _q, NAME_BOARDS[_zone[:3]], 0)
    for _q in _spots['countdowns']:
        live_countdown_platform(_zone, _q, 1.9 if _zone.startswith('irt') else 1.4, 2, _spots['shows'])

# ---- tactile plaques on columns that really stand there
#
# The columns already carry the alternating Times Square and 42 Street plates on their faces along the platform,
# so this doesn't add a second set. A plaque is small, low, track-facing, and names the track beside it. The
# painter can't raise letters or draw braille, which is worth remembering before these grow any bigger.
TACTILE = {
    'irt_down': (78.82, 129.09), 'irt_up': (78.82, 142.80),
    'bmt_down': (51.40, 138.23), 'bmt_up': (51.40, 147.37),
}
for _zone, _columns in TACTILE.items():
    _p = FRAME[_zone][0]
    for _q in _columns:
        for _side in (-1, 1):
            _label, _routes, _g = PLATFORM_TRACKS[_zone][_side]
            _marks = ''.join('{' + _r + '}' for _r in _routes)
            _lines = (('TIMES SQ-', f'42 ST. {_marks}', f"{'DOWNTOWN' if _zone.endswith('down') else 'UPTOWN'}",
                       _label.upper()) if _zone.startswith('irt') else
                      ('TIMES SQUARE-', f'42 ST {_marks}',
                       'DOWNTOWN &' if _zone.endswith('down') else 'UPTOWN &',
                       'BROOKLYN' if _zone.endswith('down') else 'QUEENS'))
            column_plate(_p, _side * .17, _q, F.face(.22, F.words(.025, *_lines, pitch=.040), pad=.035, least=.30),
                         _side, h=1.28)

# Nothing here adds a Boarding Area flag, an elevator mark, a car marker or a standing information screen. The
# first two would promise an elevator and a boarding area the game hasn't built, the car markers that could be
# read came with no honest stopping position, and a screen is furniture with a floor footprint rather than a
# sign face. All four are named in the report instead of being faked.

# ---- the 7 and passages
_s7_p, _s7_ln, _s7_w = FRAME['seven']
_s7_u = _s7_p.put(0, 1)[:2] - _s7_p.put(0, 0)[:2]     # east along the 7, in world metres
_s7_east = math.atan2(-_s7_u[0], _s7_u[1])            # Place angle with +d pointing east
def _s7_at(q, x=0.): return tuple(float(v) for v in _s7_p.put(x, q)[:2])

# The closed gate at the far end of the Port Authority passage, named the way the Bryant Park gate is, so
# an A C E arrow can promise somewhere the route test can walk to.  The spot sits just east of the bars.
PLAN.spot('signplace port_authority @', 'pa_passage', *_s7_at(5., 6.5))

_TSQ = ('irt_down', 'irt_up', 'bmt_down', 'bmt_up', 'shuttle')

def _s7_pa_face():
    # The westbound face the corridor boards really carry, circles before the words here.
    return F.hanging(F.arrow('^', .21), F.exit_(.155), F.circles(.135, 'ACE'),
        F.words(.072, '8 Avenue', 'Port Authority', 'Bus Terminal', pitch=.088),
        between=.07, to=[('^', ('port_authority',))])
def _s7_service_face():
    # Over every stair well down to the 7: the circle, three lines of stops, and a down arrow pointing at
    # the flight itself rather than off to one side, because our board is centred on the mouth.
    return F.hanging(F.circles(.17, '7'),
        F.words(.070, '5 Av, Grand Central', 'Mets-Willets Pt & Main St, Qns', '34 St-Hudson Yards', pitch=.088),
        F.arrow('v', .21), between=.07, to=[('v', ('seven',))])
def _s7_name_face(tall=.30):
    return F.hanging(F.words(.185, 'Times Sq-42 St'), pad=.12, least=2.4, top_rule=True, tall=tall)
def _s7_choice_face(left, right, tall=.35):
    # Which track goes where, for somebody who has just come down a flight.  left and right are
    # (words, destinations) in the order this reader sees them, with an arrow at each outer edge.
    return F.tall_board(F.arrow('<', .24), F.words(.075, *left, pitch=.095), F.circles(.18, '7'),
        F.words(.075, *right, pitch=.095), F.arrow('>', .24), between=.06, pad=.07, tall=tall,
        to=[('<', ('seven_yards' if 'Yards' in ' '.join(left) else 'seven_queens',)), ('>', ('seven_yards' if 'Yards' in ' '.join(right) else 'seven_queens',))])
_QUEENS = ('5 Av, Grand Central', 'Mets-Willets Pt &', 'Main St, Queens')
_YARDS = ('34 Street-', 'Hudson Yards')

# ---- the Port Authority passage.  The real passage keeps its overhead clear apart from the poem plaques
# on the beams, and its one lit screen sits in the ad-case row on the wall, so the only boards here belong
# to the 7 stair at q 47.  The plaques stay the game's own eight, on the existing texture: they want
# remounting flat on the beams at about 1.2 by .15 m, which is a geometry change in times_sq.py rather
# than a sign face, since the painter has no white plaque.  
#
# The stair top gets the full service board.  Its back is only the station name, honestly: somebody coming
# up this flight for Port Authority has climbed east and must turn right round, and neither the painter's
# promises nor the route test can say that yet.  A forward arrow here would sell them the wrong direction.
stair_top('seven_pa', *F.pair(_s7_service_face(), _s7_name_face()))
# The first hanging 7 countdown on this side, just east of the stair top over the passage's walking line.
live_countdown_across('pa_passage', _s7_at(52.5, 4.8), _s7_east, 1.3, 2, 'seven', label='countdown pa stair top')

# ---- the ramp foot, the clearest board on the transfer route.  It hangs over the contained ramp at
# q 83.5, x 6.0, where the ramp is still wide before the fixed stair beside the west escalator, and
# clear of the pipe bundle on the south wall; at the old q 88.5, x 3.5 it stood across that stair, a
# hand's breadth over its treads, and further east its ends meet that stair's wall and the pipes.
# Eastbound it splits the choice in two, the 7 down and to the
# left where the north line goes, then Exit straight on for everything else with the newer circles, the
# 6 Avenue routes included.  Westbound the same physical board names 8 Avenue and the bus terminal, with
# the circles after the words.  There may be a second board over the ramp mouth at the other end carrying
# those same westbound words; the walks never show both in one pass, so this treats it as one board.
across('pa_ramp', _s7_at(83.5, 6.0), _s7_east, *F.pair(
    F.hanging(F.arrow('v<', .21), F.circles(.14, '7'), F.rule(), F.arrow('^', .21), F.exit_(.155),
        F.words(.072, 'Times Sq', '7 Avenue', 'Broadway', pitch=.088),
        F.circles(.125, '123S', 'NQRW'), F.rule(), F.circles(.125, 'BD', 'FM'),
        between=.055, pad=.06, to=[('v<', ('seven',)), ('^', _TSQ)]),
    F.hanging(F.arrow('^', .21), F.exit_(.155),
        F.words(.082, '8 Avenue & 42 Street', 'Port Authority Bus Terminal', pitch=.105),
        F.circles(.15, 'ACE'), between=.07, to=[('^', ('port_authority',))])), label='ramp foot')

# ---- the lower mezzanine, west to east along the south corridor, the only line wide enough for these
# boards now that utility rooms and a shut elevator close the north side.  They centre at x 4.7, between
# the well columns and the mosaic wall, at spots the beams and transverse fixtures leave them.  First the
# board where the 1 2 3 choices split, at q 101.9, before the downtown flight crosses the floor at q 108.
# The cross passage leaves to the left from here, so downtown takes the real board's left arrow again,
# while Exit keeps its unusual place in the middle of the board.  The back points back to 8 Avenue, which
# is what the walks read there.
across('lower', _s7_at(101.9, 4.7), _s7_east, *F.pair(
    F.hanging(F.arrow('<', .21), F.words(.078, 'Downtown', '& Brooklyn', pitch=.098), F.circles(.125, '123'),
        F.exit_(.155), F.arrow('^', .21),
        F.words(.078, 'Uptown &', 'The Bronx', pitch=.098),
        F.circles(.115, '123', 'NQRW'), F.rule(), F.circles(.115, 'BD', 'FM'), F.circles(.115, 'S', align='top'),
        between=.05, pad=.055, to=[('<', ('irt_down',)), ('^', ('irt_up', 'bmt_down', 'bmt_up', 'shuttle'))]),
    _s7_pa_face()), label='lower split')

# The two flights up to the 1 2 3 get the big-circle mouth boards the cross passages carry, each over the
# flight this game has instead of a passage mouth it does not.  Somebody coming down one of them steps out
# facing north, so the backs split the mezzanine left and right: Port Authority west, the 7 east.
def _s7_irt_mouth(name, words_, zone):
    # Hung by hand rather than through stair_foot(), which treats a flight up through a platform floor as
    # met at its top and would put this board on the 1 2 3 platform above.  It stands well clear of the
    # mouth, in the cross passage, so somebody coming down has stepped out of the flight before
    # they read the back and turn either way along the mezzanine.  A metre out, not nearly two: the
    # utility rooms have taken the line behind it, and the uptown back's 7 arrow has to leave along
    # the north aisle rather than through a room.
    st = STAIR[name]; q = st.p.put(0, -1.0)
    across('lower', tuple(float(v) for v in q[:2]), math.atan2(-st.u[0], st.u[1]), *F.pair(
        F.hanging(F.arrow('^', .21), F.exit_(.155), F.words(.085, *words_, pitch=.105),
            F.circles(.19, '123'), between=.07, to=[('^', (zone,))]),
        F.hanging(F.arrow('<', .21), F.circles(.125, 'ACE'),
            F.words(.070, '8 Avenue &', 'Port Authority', pitch=.09), F.rule(),
            F.circles(.15, '7'), F.words(.070, 'Flushing &', 'Hudson Yards', pitch=.09),
            F.arrow('>', .21), between=.06, pad=.06,
            to=[('<', ('port_authority',)), ('>', ('seven',))])), label=f'mouth {name}', how=('auto', 'centre'))
_s7_irt_mouth('irt_down_lower', ('Downtown', '& Brooklyn'), 'irt_down')
_s7_irt_mouth('irt_up_lower', ('Uptown &', 'The Bronx'), 'irt_up')

# South of the west 7 well, the corridor board with the two long rows of circles.  The walks put a
# wheelchair symbol on it, but the elevator beside this corridor is shut in the game, so the symbol
# stays off rather than promise a route nobody can take.  It hangs at q 112.5, where straight on still
# reaches the uptown flight, the east fixed stair and everything beyond them.  Westbound it is the Port
# Authority face again.  The 7 countdown follows at q 117.0, by the west stair's top and clear of the
# fixtures either side of it.
across('lower', _s7_at(112.5, 4.7), _s7_east, *F.pair(
    F.hanging(F.arrow('^', .21), F.exit_(.155),
        F.words(.072, 'Times Square', '42 St, 7 Av &', 'Broadway', pitch=.088),
        F.circles(.10, '123BDFM', 'NQRWS'), between=.06, to=[('^', _TSQ)]),
    _s7_pa_face()), label='lower times sq')
live_countdown_across('lower', _s7_at(117.0, 4.7), _s7_east, 1.3, 2, 'seven', label='countdown lower west stair')
# The small 1 2 3 screen doesn't go up here: the corridor boards and the 7 case already carry this
# stretch, and a case squeezed between them would be clutter.

# The west 7 stair well keeps the full service board, and its back carries on east to the uptown flight,
# which is where somebody coming up here for the street or Broadway really goes in this geometry.
stair_top('seven_lower_w', *F.pair(_s7_service_face(),
    F.hanging(F.arrow('^', .21), F.exit_(.155), F.circles(.125, '123'),
        F.words(.072, 'Uptown &', 'The Bronx', 'Times Sq', pitch=.088),
        between=.07, to=[('^', ('irt_up', 'bmt_down', 'bmt_up', 'shuttle'))])))

# Past the uptown flight the real eastbound board can stand at last, because the fixed stair beside the
# east escalator is in the game: the 7 down and to the left, then Exit straight on to 7 Avenue, Broadway
# and the 6 Avenue lines by that stair.  Its wheelchair symbol stays off for the shut elevator's sake.
# Westbound, the 1 2 3 first and Port Authority beyond them.
across('lower', _s7_at(126.2, 4.7), _s7_east, *F.pair(
    F.hanging(F.arrow('v<', .21), F.circles(.14, '7'), F.rule(), F.arrow('^', .21), F.exit_(.155),
        F.words(.072, '7 Avenue', 'Broadway', 'Times Sq', pitch=.088),
        F.circles(.11, 'S', 'NQRW'), F.rule(), F.circles(.11, 'BD', 'FM'),
        between=.055, pad=.06, to=[('v<', ('seven',)), ('^', ('bmt_down', 'bmt_up', 'shuttle'))]),
    F.hanging(F.arrow('^', .21), F.exit_(.155), F.circles(.125, '123'), F.rule(), F.circles(.125, 'ACE'),
        F.words(.072, '8 Avenue', 'Port Authority', 'Bus Terminal', pitch=.088),
        between=.06, to=[('^', ('irt_down', 'irt_up', 'port_authority'))])), label='lower east')

# The east 7 stair well gets the same service board as the west one.  Its back is for somebody coming
# up here now: the fixed stair to the 41 St hall is ahead and to the right, not a turn round to a dead
# end.  The walks show no separate board at that fixed stair's top in the hall, only the escalator
# mouth's, so none is invented there.
stair_top('seven_lower_e', *F.pair(_s7_service_face(),
    F.hanging(F.arrow('^>', .21), F.exit_(.155),
        F.words(.072, 'Times Square', '41 St, 42 St', 'Broadway', pitch=.088),
        F.circles(.11, 'NQRW', 'S'), between=.06, to=[('^>', ('bmt_down', 'bmt_up', 'shuttle'))])))

# ---- the escalator tops in the 41 St hall.  The walks couldn't read the board over the east mouth, so
# both tops take the stair-well service board the other 7 flights carry; that much is inferred.  The backs
# are for people riding up, who step off heading east: the west bank lands them before the 41 St and
# 7 Avenue exit and the 1 2 3, the east bank before Broadway.
stair_top('seven_esc_w', *F.pair(_s7_service_face(),
    F.hanging(F.arrow('^', .21), F.exit_(.155),
        F.words(.072, '41 Street', '7 Avenue', 'Times Sq', pitch=.088),
        F.circles(.12, '123', 'NQRW'), between=.06,
        to=[('^', ('ex_41_7', 'irt_down', 'irt_up', 'bmt_down', 'bmt_up'))])))
stair_top('seven_esc_e', *F.pair(_s7_service_face(),
    F.hanging(F.arrow('^', .21), F.exit_(.155),
        F.words(.072, '41 Street', 'Broadway', 'Times Sq', pitch=.088),
        F.circles(.12, 'NQRW', '123S'), between=.06,
        to=[('^', ('bmt_down', 'bmt_up', 'ex_41_bway'))])))

# ---- the 7 platform.  Flights first, and each foot names its own streets: the west side says 41 Street
# and 7 Avenue, the east side says 41 Street and Broadway, and the Port Authority flight spells the bus
# terminal out.  The old generic board named 7 Avenue over the east lower stair, which is simply the wrong
# avenue for that stair.  Every flight climbs east in this game, so somebody coming down one steps onto the
# island heading west, with Queens on their left and Hudson Yards on their right; the backs say that in
# short form and the full direction boards below repeat it where the island opens up.
def _s7_foot(name, words_, circles_, to, rule_circles=None):
    items = [F.arrow('^', .25), F.exit_(.17), F.words(.082, *words_, pitch=.102), F.circles(.125, *circles_)]
    if rule_circles: items += [F.rule(), F.circles(.125, *rule_circles)]
    stair_foot(name, *F.pair(
        F.tall_board(*items, between=.065, tall=.35, to=[('^', to)]),
        _s7_choice_face(('Main St,', 'Queens'), _YARDS)))
_s7_foot('seven_pa', ('8 Avenue', 'Port Authority', 'Bus Terminal'), ('ACE',), ('port_authority',))
_s7_foot('seven_esc_w', ('41 Street', '7 Avenue', 'Times Sq'), ('NQRW', '123S'),
    ('ex_41_7', 'irt_down', 'irt_up', 'bmt_down', 'bmt_up', 'shuttle'), ('BD', 'FM'))
_s7_foot('seven_lower_w', ('41 Street', '7 Avenue', 'Times Sq'), ('NQRW', '123'),
    ('irt_down', 'irt_up', 'bmt_down', 'bmt_up'))
_s7_foot('seven_lower_e', ('41 Street', 'Broadway', 'Times Sq'), ('NQRW', '123'),
    ('irt_down', 'irt_up', 'bmt_down', 'bmt_up'))
_s7_foot('seven_esc_e', ('41 Street', 'Broadway', 'Times Sq'), ('NQRW', '123S'),
    ('ex_41_bway', 'bmt_down', 'bmt_up', 'irt_down', 'irt_up', 'shuttle'), ('BD', 'FM'))

# One full direction board where the island opens west of the west lower stair.  The east repeat doesn't
# go up: the close flights leave its back unreadable at every main-approach distance, and every flight
# foot already carries the same choice in short form.  Each face puts the
# destinations on the side its reader will actually find them: eastbound, Hudson Yards left and Queens
# right; westbound, the other way round.
for _q in (105.,):
    across('seven', _s7_at(_q), _s7_east, *F.pair(
        _s7_choice_face(_YARDS, _QUEENS), _s7_choice_face(_QUEENS, _YARDS)), label=f'seven direction {_q:.0f}')

# Name boards at the ends the walks read, 2.4 m with the thin rule along the top, plus the middle repeat
# a 161 m island needs.  There is no q 100 repeat: the west escalator cheek hides that slot at every
# main-approach distance, and the direction board a few metres east does the useful work there.  Countdowns hang near each escalator, as they do in the
# station, with one more before the Port Authority flight.  The generic clocks every 48 m and name boards
# every 44 m go, clocks included, because a 2.0 m case placed by arithmetic is what these replace.
for _q in (13.0, 63.3, 160.):
    across('seven', _s7_at(_q), _s7_east, *F.pair(_s7_name_face(.35), _s7_name_face(.35)), label=f'seven name {_q:.0f}')
for _q in (29.6, 71.9, 132.):
    live_countdown_platform('seven', _q, 1.3, 2, 'seven')

# ---- along the girders over both tracks, facing the island.  Service boards and Exit boards alternate
# about every 24 m, which is far enough apart that a train in the station hides one at a time rather than a
# row.  The Exit boards name the exit a rider at that spot would really use, Port Authority on the west
# half and Broadway on the east, and their arrows point at that flight from where the rider stands.  That
# means the arrow flips with the side of the island, because east is on your left when you face the Queens
# track and on your right when you face the Hudson Yards one.  Arrows also flip either side of the Port
# Authority flight at q 38 to 47.  track_board() puts the route-test spot on the
# island rather than over the track, or no girder arrow can pass.
def _s7_girder_service(side, q):
    words_ = ('To Grand Central, Mets-Willets Pt', 'Main St, Queens') if side > 0 else \
        ('To 34 Street-Hudson Yards', 'all times')
    track_board('seven', side, q, F.service(F.circles(.19, '7'),
        F.words(.108, *words_, pitch=.14), between=.09, pad=.10, least=3.0), label=f'seven service {side} {q:.0f}')
def _s7_girder_exit(side, q, words_, circles_, to, east):
    # east says whether the flight is east of this board; the drawn arrow then follows the reader's hands.
    way = '<' if east == (side > 0) else '>'
    body = [F.exit_(.17), F.words(.088, *words_, pitch=.112), F.circles(.13, *circles_)]
    items = [F.arrow(way, .26)] + body if way == '<' else body + [F.arrow(way, .26)]
    track_board('seven', side, q, F.service(*items, between=.07, pad=.08, to=[(way, to)]), label=f'seven girder exit {side} {q:.0f}')
_PA = (('8 Avenue', 'Port Authority', 'Bus Terminal'), ('ACE',), ('port_authority',))
_BWAY = (('41 Street', 'Broadway', 'Times Sq'), ('NQRW', '123S'), ('bmt_down', 'bmt_up', 'ex_41_bway'))
for _side in (1, -1):
    for _q in (39., 99., 155.): _s7_girder_service(_side, _q)   # clear of the flights, whose cheeks hid the plain spots from the far side of the island
    _s7_girder_exit(_side, 18., *_PA, east=True)      # the flight is still ahead of a west-end rider
    _s7_girder_exit(_side, 66., *_PA, east=False)
    _s7_girder_exit(_side, 118., *_BWAY, east=True)

# Later, written down so this join does not smuggle it in: a paid-side Exit fascia over every fare line
# (the walks read them at 43 St, both 41 St lines, 42 St and both 40 St halls, and today a paid rider
# meets the street board only beyond the gates), and the shuttle and Bryant Park platform boards in
# their column rows, countdowns included.  Skipped here on purpose, the small 8 Av and Port Authority
# board over a 7 stair could not be placed from one frame, and the column plates and mosaics the kit
# already draws correctly are left alone.

# ---- the shuttle boards the walks read, and the paid side of the fare lines
#
# The shuttle's middle board says Exit Bryant Park, 42 Street and 6 Avenue with the
# B D F M circles. That face goes in the column rows where the walk meets it, with a
# countdown for the shuttle instead of the small repeated clocks the platform had.
_sh = FRAME['shuttle'][0]
for _q, _front in ((48., True), (76., True)):
    hang_board(_sh, 0, _q, *F.pair(
        F.hanging(F.arrow('^', .23), F.exit_(.16), F.words(.08, 'Bryant Park', '42 Street', '6 Avenue', pitch=.10),
            F.circles(.12, 'BDFM'), between=.07, tall=.38, to=[('^', ('bryant_park',))]),
        F.hanging(F.circles(.17, 'S'), F.words(.09, 'Shuttle to', 'Grand Central', pitch=.11), between=.07, tall=.38)),
        CLEAR['shuttle'], 2.30, 'shuttle', f'shuttle bryant {_q:.0f}', 4.57)
for _q in (34., 62., 88.):
    live_countdown(_sh, 0, _q, 'shuttle', 1.3, 2, 'shuttle', CLEAR['shuttle'], 2.30, f'countdown shuttle {_q:.0f}')
# A paid rider meets the street before the gates. The words are the street each line
# serves and nothing more, because the walks didn't read every fascia in full.
_FARE_WORDS = {'north': (('Times Square', '43 Street & Broadway'), 'ex_42_north'),
    '42_7w': (('42 St & 7 Av',), 'ex_42_7w'), '41_7': (('41 St & 7 Av',), 'ex_41_7'),
    '41_bway': (('41 Street & Broadway',), 'ex_41_bway'), '42_bway': (('42 St & Broadway',), 'ex_42_bway'),
    'irt_40': (('40 Street & 7 Avenue',), 'ex_40_7'), 'bmt_40': (('40 Street & Broadway',), 'ex_40_bway_w')}
for _line in FARE_LINES:
    if _line['area'] not in _FARE_WORDS: continue
    for _item in _line['items']:
        if _item[0] != 'bank': continue
        _c = fare_at(_line, _item[1] + {'42_7w': -2.2, '41_7': -1.4, '41_bway': 1.6, '42_bway': -1.6}.get(_line['area'], 0.)); _out = _line['out']
        _at = (_c[0] - _out[0] * 1.0, _c[1] - _out[1] * 1.0); _words, _goal = _FARE_WORDS[_line['area']]
        across(_line['rooms'][0], _at, math.atan2(-_out[0], _out[1]), *F.pair(
            F.hanging(F.arrow('^', .21), F.exit_(.15), F.words(.095, *_words, pitch=.12), between=.07, to=[('^', (_goal,))]),
            F.hanging(F.words(.095, 'Entry'), between=.07)), bottom=2.30, bay=6.0, label=f"fare {_line['area']} {_item[1]:.0f}")

# The kit lifts a lamp against the ceiling where it would hang in front of a readable board, the way Union
# Sq already does it. Times Square never called it, which is why a lamp cut the top third off the 7 Avenue
# arm board; the sightline checker below still counts every lamp where this leaves it.
clear_view()
check_boards()

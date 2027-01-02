# Everything that stands, leans or hangs at Union Sq, from union_sq_props.tsv: what it is, where it is on the map and which way
# it faces.  Run by union_sq.py.  Things on walls go on the nearest wall that is really there, flat against it and clear of each
# other.  Things on the floor stay well away from stairs and gates.
def clear(n, x, d): return TL if n == 'l' else 2.65 if S.south_of(*uv(x, d)) > STEP_S else 3.15   # from a platform's floor to its roof
ROWS = list(csv.DictReader(open(HERE + '/union_sq_props.tsv'), delimiter='\t')); PLATFORMS = ('l', *SPAN, *PX)
def room_at(u, v, r=None):
    """Where a mezzanine crosses over a platform, the row says when it means the platform."""
    hits = [n for n, (o, _, _) in ROOMS.items() if inside((u, v), o)]; ok = level(r); return next((n for n in hits if n in ok), hits[0] if hits else None)
def ends(r):
    """A row of things says where it stops."""
    u, v = float(r['u']), float(r['v']); t = [w[3:].split(',') for w in r['words'].split('; ') if w.startswith('to=')]; return (u, v), (float(t[0][0]), float(t[0][1])) if t else (u, v)

# ---- on the walls: how wide each one is, and how far the spot it is placed at stands off the wall
WIDE = {'machine': (.95, .28), 'map_case': (1.25, .07), 'notice_case': (1.65, .07), 'mirror': (.75, .07), 'newspaper_rack': (1.25, .26), 'plaque': (.4, .03), 'red_recess': (.42, 0), 'cabinet': (.9, 0), 'door_a': (1.15, .03), 'door_b': (1.15, .03), 'ad_0': (1.15, 0), 'ad_1': (1.15, 0), 'ad_2': (1.15, 0), 'ad_wide_0': (2.8, 0), 'ad_wide_1': (2.8, 0), 'shutter': (3.3, .02), 'hoarding': (3.7, .03), 'emergency': (.45, 0), 'tablet': (1.6, 0), 'plain_door':(1.1,.03), 'red_strip': (.42, 0), 'glass_case': (1.03, .07), 'low_door': (1.05, 0), 'old_exit': (1.95, .02), 'bar_gate': (2.4, .06), 'sprinkler_case': (1.2, .02), 'tablet14':(.55,.03), 'police_window': (4.2, .05), 'newsstand': (3.1, .74), 'lintel':(1.0,.03), 'column_help':(.4,.1), 'round_mirror':(.6,.35), 'pier_face':(1.5,.03)}
def joined(walls):
    """Long walls are built in pieces.  This puts them back together."""
    key = lambda p: (round(p[0], 2), round(p[1], 2)); first = {}; [first.setdefault(key(w[0]), []).append(w) for w in walls]; way = lambda w: ((w[1][0] - w[0][0]) / math.dist(w[0], w[1]), (w[1][1] - w[0][1]) / math.dist(w[0], w[1]))
    after = lambda w: [v for v in first.get(key(w[1]), ()) if v is not w and way(v)[0] * way(w)[0] + way(v)[1] * way(w)[1] > .9999 and abs(v[2] - w[3]) < .05 and v[4] > 2.2]; walls = [w for w in walls if w[4] > 2.2]; later = {id(v) for w in walls for v in after(w)}; used, out = set(), []
    for w in sorted(walls, key=lambda w: id(w) in later):
        if id(w) in used: continue
        a, tall = w[0], w[4]
        while w and id(w) not in used: used.add(id(w)); last = w; tall = min(tall, w[4]); w = next((v for v in after(w) if id(v) not in used), None)
        first_ = next(v for v in walls if v[0] is a); out.append((a, last[1], first_[2], last[3], tall))
    return out
HUNG = []; LONG_WALLS = joined(FLAT_WALLS); DEEP = {'machine': .3, 'newspaper_rack': .3, 'newsstand': .74}; TAKEN = {}; LEFT_OUT = []
def level(r): return PLATFORMS if r and ('platform' in r['words'] and 'mezz' not in r['id'] or r['id'].startswith('l_') or '_ut' in r['id'] or '_dt' in r['id']) else [n for n in ROOMS if n not in PLATFORMS]
def on_wall(rooms, x, d, wide, far=3.6):
    """The nearest free piece of wall in any of these rooms: which wall, how far along, the spot, which way it runs, the room, and its floor."""
    best = None
    for i, (a, b, ha, hb, tall) in enumerate(LONG_WALLS):
        ln = math.dist(a, b)
        if ln < wide + .2 or tall < 2.2: continue
        u = ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln); n = (u[1], -u[0]); t0 = (x - a[0]) * u[0] + (d - a[1]) * u[1]
        if abs((x - a[0]) * n[0] + (d - a[1]) * n[1]) > far or not -far < t0 < ln + far: continue
        for o in (0, .4, -.4, .8, -.8, 1.3, -1.3, 1.9, -1.9, 2.6, -2.6):
            t = min(ln - wide / 2 - .1, max(wide / 2 + .1, t0 + o)); q = (a[0] + u[0] * t, a[1] + u[1] * t); m = (q[0] + n[0] * .4, q[1] + n[1] * .4)
            if any(t - wide / 2 < e + .15 and t + wide / 2 > s - .15 for s, e in TAKEN.get(i, ())) or any(abs((g[0] - q[0]) * n[0] + (g[1] - q[1]) * n[1]) < .4 and abs((g[0] - q[0]) * u[0] + (g[1] - q[1]) * u[1]) < (wide + g[2]) / 2 + .1 and abs(g[3] * u[0] + g[4] * u[1]) > .95 for g in HUNG): continue   # two walls can run on from each other
            z = next((z for z in rooms if inside(m, RING[z]) and abs(ha + (hb - ha) * t / ln - HIGH[z](*m)) < .2 and not any(inside(m, h) for h in HOLES[z])), None); c = math.dist(q, (x, d))
            if z and c < far + 1 and (best is None or c < best[0]): best = (c, i, t, q, u, z, HIGH[z](*m))
            break
    return best
def mount(name, u, v, r=None, room=None):
    w, off = WIDE[name]; b = on_wall([room] if room else level(r), *at((u, v)), w)
    if not b: LEFT_OUT.append(name); return
    _, i, t, q, a, z, h = b; TAKEN.setdefault(i, []).append((t - w / 2, t + w / 2)); HUNG.append((*q, w, *a)); n = (a[1], -a[0]); p = Place(ROOM_PIECE[z], q[0] + n[0] * off, q[1] + n[1] * off, h, math.atan2(n[0], -n[1]))
    if name == 'tablet': tablet(Place(ROOM_PIECE[z], 0, 0, h, 0), q, a, 3, 2.24, 1.5)
    else: prop(p, name, 0, 0, z)
    if name in DEEP: PLAN.block(z, p.area(-w / 2, w / 2, -DEEP[name], DEEP[name]), .05)
    return z
def row_of(names, r, apart):
    a, b = ends(r); k = max(1, min(6, round(math.dist(at(a), at(b)) / apart) + 1))
    for i in range(k): t = i / max(1, k - 1); mount(names[i % len(names)], a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, r)
ADS, SCREENS = ('ad_wide_0', 'ad_0', 'ad_wide_1', 'ad_2'), ('ad_1', 'ad_2')
ON_WALLS = {'ticket_machine': ('machine',), 'map_case': ('map_case',), 'information_case': ('map_case',), 'mirror': ('mirror',), 'navilens_plaque': ('plaque',), 'red_panel': ('red_recess',), 'red_wall_panel': ('red_recess',), 'access_panel': ('cabinet',), 'door': ('plain_door',), 'ad_panel': ADS, 'digital_ad_panel': SCREENS, 'closed_kiosk': ('shutter',), 'emergency_phone': ('emergency',)}
IN_ROWS = {'ad_panel_row': (ADS, 3.4), 'digital_ad_panel_row': (SCREENS, 1.3), 'red_wall_panel_row': (('red_recess',), 4.2), 'notice_case_row': (('notice_case',), 2.), 'door_row': (('plain_door',), 4.0)}
LEX_, BWAY_ = ('lex_down', 'lex_up'), ('bway_down', 'bway_up'); LEADS = {(512, 672): [('>', LEX_)], (586, 650): [('<', BWAY_), ('<', ('lex_down',))]}   # what the arrows on the walls promise
for u, v, room, w, h, items in ((440, 653, 'link_e', 2.2, 2.0, ('Exit', 'Union Sq East &\n15 Street', '|', '>')), (512, 672, 'link_e', 1.0, 2.1, ('(456)', '>')), (512, 697, 'link_e', 1.2, 2.1, ('@', '(NQRW)', '^>')), (586, 650, 'bridge_n', 3.2, 2.0, ('<', 'Exit', '14 St-16 St\nUnion Sq West', '(LNQRW)', '|', '<', 'Downtown\n& Brooklyn', '(456)')), (600, 644, 'bridge_n', 2.0, 2.0, ('^', 'Exit', '15 Street & Union\nSquare East')), (569, 661, 'bridge_n', 1.1, 2.05, ('<', 'POLICE\nTransit Bureau'))):   # signs on the walls
    b = on_wall([room], *at((u, v)), w)
    if not b: LEFT_OUT.append('sign ' + items[1]); continue
    _, i, t, q, a, z, hz = b; TAKEN.setdefault(i, []).append((t - w / 2, t + w / 2)); n = (a[1], -a[0]); flat_board(Place(ROOM_PIECE[z], *q, hz, math.atan2(n[0], -n[1])), 0, 0, long_board(w, *items, to=LEADS.get((u, v), ())), h, z)
for a, b, room in S.MACHINES:   # drawn on the map
    k = max(1, round(math.dist(at(a), at(b)) / 1.1))
    for i in range(k): t = (i + .5) / k; mount('machine', a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, room=room)
ROWS = [r for r in ROWS if 'girder' not in r['id'] and not (r['id'].startswith('ad_mezz') and 400 < float(r['v']) < 560) and not (r['kind'] == 'ticket_machine' and any(math.dist((float(r['u']), float(r['v'])), mid(a, b)) < 22 for a, b, _ in S.MACHINES))]   # the girders have their pictures already
for name, u, v, room in (('newsstand', 664, 862, 'main'), ('hoarding', 246, 536, 'strip'), ('hoarding', 252, 553, 'strip'), ('shutter', 517, 575, 'gallery_d'), ('notice_case', 610, 879, 'main'), ('shutter', 624, 879, 'main'), ('map_case', 285, 742, 'hall'), ('notice_case', 200, 380, 'north'), ('map_case', 320, 720, 'hall'), ('map_case', 650, 850, 'main'), ('notice_case', 740, 840, 'out_se'), ('shutter', 580, 875, 'out_sw'), ('notice_case', 240, 870, 'west'), ('map_case', 260, 860, 'west'), ('police_window',278,570,'strip'), ('police_window',283,584,'strip'), ('notice_case',285,610,'strip'), ('old_exit', 432, 645, 'out_pk'), ('sprinkler_case', 236, 874, 'west'), ('bar_gate', 286.5, 757, 'west_n')): mount(name, u, v, room=room)   # shops that have closed, and what is new
for k in sorted(ON_WALLS, key=lambda k: -max(WIDE[n][0] for n in ON_WALLS[k])):   # the big ones choose first
    for i, r in enumerate(r for r in ROWS if r['kind'] == k): mount(ON_WALLS[k][i % len(ON_WALLS[k])], float(r['u']), float(r['v']), r)
for r in ROWS:
    if r['kind'] in IN_ROWS: row_of(IN_ROWS[r['kind']][0], r, IN_ROWS[r['kind']][1])
    elif r['kind'] == 'tile_tablet' and 'union' in r['id']: mount('tablet', float(r['u']), float(r['v']), r)

# ---- on the floor
FOOT = {'bench': (.65, 2.4), 'bench_lex': (.65, 2.6), 'bench_bway': (.65, 2.4), 'bin': (.6, .6), 'booth': (2.4, 1.6), 'newsstand': (3., 1.4), 'pillar': (.6, .6), 'kiosk': (.8, .3), 'help': (.4, .4), 'barrier': (.5, 2.), 'police_barrier':(2.2,.5), 'newspaper_box':(.65,.5), 'info_totem':(.2,.75)}
def clear_of(x, d, room, need=2.5):
    if any(math.dist((x, d), m) < need for st in STAIR.values() if room in (st.lower, st.upper) for m in (st.f, st.t)): return False
    return not any(math.dist((x, d), at(mid(a, b))) < need for f in S.FARE.values() for a, b in f['banks'])
def stand(name, u, v, angle, room, need=2.5):
    x, d = at((u, v))
    if not room or not clear_of(x, d, room, need): LEFT_OUT.append(name); return
    if name == 'bin' and room not in PLATFORMS:   # they stand against a column, not in the middle of the floor
        c = min(STANDING, key=lambda c: math.dist(c, (x, d))); k = math.dist(c, (x, d))
        if .1 < k < 5: x, d = (c[i] + (o - c[i]) / k * .56 for i, o in enumerate((x, d)))
    p = Place(ROOM_PIECE[room], x, d, HIGH[room](x, d), angle); w, l = FOOT[name]; ring = p.area(-w / 2, w / 2, -l / 2, l / 2)
    floor_ = [n for n in ROOMS if PLAN.sheet[n] == PLAN.sheet[room]]
    if not all(any(inside(c, RING[n]) for n in floor_) for c in ring) or any(inside(c, h) for n in floor_ for h in HOLES[n] for c in ring): LEFT_OUT.append(name); return
    prop(p, name, 0, 0, room); PLAN.block(room, ring, .05); return p
for a, b, room in S.BENCHES:   # these are drawn on the map
    p = stand('bench_lex' if room == 'lex_down' else 'bench_bway' if room in SPAN else 'bench', *mid(a, b), turned(a, b), room, 1.5)
    for k in (-.9, -.3, .3, .9) if p else ():
        for s in (-1, 1): PLAN.spot(f'stool {room} @ ' + ' '.join(f'{c:.3f}' for c in p.spin((s, 0, 0))[:2]), room, *p.put(s * .25, k)[:2])
for u, v, room in S.BINS: stand('bin', u, v, 0., room, 1.6)
STAND = {'booth': 'booth', 'station_booth': 'booth', 'conductor_booth': 'booth', 'newsstand': 'newsstand', 'help_point': 'help', 'totem': 'pillar', 'information_totem': 'info_totem', 'digital_totem': 'kiosk', 'barrier': 'barrier', 'trash_can': 'bin'}
for r in ROWS:
    if r['kind'] not in STAND or r['id'] == 'booth_east' or r['kind'] == 'trash_can' and any(math.dist((float(r['u']), float(r['v'])), b[:2]) < 14 for b in S.BINS): continue
    stand(STAND[r['kind']], float(r['u']), float(r['v']), math.radians(90 - float(r['facing'] or 0)), room_at(float(r['u']), float(r['v']), r), 1.2 if 'booth' in r['kind'] else 2.5)

# ---- cameras under the ceilings
for r in ROWS:
    if r['kind'] in ('camera', 'camera_row'):
        a, b = ends(r)
        for t in ((0,), (0, .5, 1))[a != b]: q = at((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); n = room_at(a[0], a[1], r); n and n in PIECE and inside(q, RING[n]) and prop(Place(ROOM_PIECE[n], *q, HIGH[n](*q), math.radians(float(r['facing'] or 0))), 'dome_cam', 0, 0, n, h=LID[n](*q) - HIGH[n](*q) - .06)
for n, spots in (('north', ((160, 262), (196, 262), (180, 322))), ('strip', ((224, 440), (247, 510), (270, 580))), ('hall', ((318, 706), (352, 694), (300, 728))), ('link', ((372, 676), (412, 676))), ('link_e', ((455, 680), (497, 682))), ('west_n', ((280.5, 765),)), ('west', ((250, 862), (277, 868))), ('bridge_n', ((566, 668),)), ('main', ((640, 822), (700, 846), (556, 838), (600, 822))), ('out_se', ((740, 842), (780, 875))), ('cut', ((535, 742),))):   # and where the videos show one
    for u, v in spots: q = at((u, v)); inside(q, RING[n]) and prop(Place(ROOM_PIECE[n], *q, HIGH[n](*q), 0), 'dome_cam', 0, 0, n, h=LID[n](*q) - HIGH[n](*q) - .06)
for n, k in (('l', 14), ('bway_down', 13), ('bway_up', 13), ('lex_down', 10), ('lex_up', 10)):   # one every few columns under the platform roofs
    for i in range(k):
        if n in PX: s = S.ENDS[n][0] + (i + .6) * (S.ENDS[n][1] - S.ENDS[n][0]) / k; q = SX.put(s, (E[n][0](s) + E[n][1](s)) / 2)
        elif n == 'l': q = P.put(.35, (i + .6) * LEN / k)
        else: q = DECK[n].put(-.5, (i + .6) * (SPAN[n][2] - SPAN[n][1]) * S.UNIT / k)
        f = HIGH[n](*q[:2]); h = clear(n, *q[:2]) if n not in PX else over(*q[:2]) - f; taken(q[0], q[1], .3, on=n) or h < 2.5 or prop(Place(ROOM_PIECE[n], q[0], q[1], f, 0), 'dome_cam', 0, 0, n, h=min(h, 3.15) - .06)
print('left out for want of a place:', {n: LEFT_OUT.count(n) for n in dict.fromkeys(LEFT_OUT)}, flush=True)

for t, s_, side in ((78, 659.5, 1), (78, 667.8, 1), (83, 671.2, 0), (91, 671.2, 0)): u, v = S.B(t, s_); stand('police_barrier', u, v, UPTOWN + side * math.pi / 2, 'head', 1.2)   # round the police station's corner
for k in range(7): mount('red_strip', 216 + 50 * k / 6, 400 + 145 * k / 6, room='strip')

for q in UPWARD:   # red notices on the columns beside the plates that slide out
    s, t = SX.find(*q)
    if t > 0 or taken(q[0], q[1], on='lex_down') or not any(abs(t - E['lex_down'][side](s)) < 1.9 and min(e) - 1.5 < s < max(e) + 1.5 for a, b, side in S.PLATES for e in [[SX.find(*at(c))[0] for c in (a, b)]]): continue
    w_ = SX.smooth_way(s); edge = next(side for a, b, side in S.PLATES if abs(t - E['lex_down'][side](s)) < 1.9); e = SX.put(s, E['lex_down'][edge](s))
    for a in (math.atan2(-w_[0], w_[1]), math.atan2(w_[0], -w_[1])): prop(Place(lex, *q, lexh(*q), a), 'stand_clear' if (e[0] - q[0]) * math.cos(a) + (e[1] - q[1]) * math.sin(a) > 0 else 'stand_clear_left', 0, -.15, 'lex_down')   # the arrow points at the plates
for r in ROWS:
    if r['kind']=='tile_tablet' and '_14_' in r['id']: mount('tablet14',float(r['u']),float(r['v']),r)
for name, u, v, room in (('tablet14', 534, 669, 'bridge_n'), ('tablet14', 523, 716, 'cut'), ('tablet', 513, 709, 'cut')): mount(name, u, v, room=room)
a, b = (np.array(at(p)) for p in S.SIGNAL_ROOM[:1:-1]); a, b = (a, b) if a[0] < b[0] else (b, a)
for name, k in (('plain_door', .67), ('glass_case', 1.93), ('glass_case', 3.14)): u, v = uv(*(a + (b - a) / np.linalg.norm(b - a) * k)); mount(name, u, v, room='lex_down')   # the front of the signal room
a, b = (at(S.SIGNAL_ROOM[k]) for k in (2, 1)); mount('low_door', *uv(*(a[i] + (b[i] - a[i]) * .74 for i in (0, 1))), room='lex_down')
q = min((c for c in STANDING if inside(c, RING['main'])), key=lambda c: math.dist(c, at((688, 843)))); prop(Place(mezz, *q, HIGH['main'](*q), ALONG_LEX + math.pi), 'cabinet', 0, -.15, 'main')   # steel cabinets on one of the columns

mount('lintel',320,740,room='hall'); mount('lintel',350,760,room='hall'); mount('column_help',599,789,room='lex_down'); mount('column_help',628,712,room='lex_up'); mount('round_mirror',545,676,room='bridge_n'); mount('pier_face',531,729,room='cut'); mount('pier_face',557,777,room='cut')

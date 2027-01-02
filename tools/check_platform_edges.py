"""Where every platform edge really is, read out of the plans the game loads.

A track is not floor in this game, so nobody falls anywhere: the floor simply ends, and the
slide along it is all that holding forward does. What is worth asking is where that floor
ends. For each track this finds the lip the way FloorPlan::find_edges does, then says how
far the platform's own edge runs past the train that stops there, and whether any plain
platform floor -- not a door sill, not the strip past a shared platform's edge -- lies well
past that lip, in the track. It also walks the whole plan with every door shut, because a
car and a platform meet in a cell or two beside a few sills on the curves, and
through_the_doors is then the only thing between them.

Cells a some-day thing blocks are not read, so the floor here is a little more open than
any one day's. That is the safe way round for a check about floor that should not be there.

    python3 tools/check_platform_edges.py [times_sq union_sq fulton_st]
"""
import collections, math, sys
CELL = .25

class Plan:
    """The part of FloorPlan::read that decides where floor is: zones, cells, sills, hops."""
    def __init__(s, path):
        lines = [l.split() for l in open(path) if l.split() and l[0] != '#']
        s.zones = [l[1] for l in lines if l[0] == 'zone']; s.z = {n: i for i, n in enumerate(s.zones)}
        floors = [l for l in lines if l[0] in ('floor', 'stair')]
        ax, bz = min(float(l[1]) for l in floors), max(-float(l[2]) for l in floors)
        bx, az = max(float(l[3]) for l in floors), min(-float(l[4]) for l in floors)
        s.x0, s.z0 = math.floor((ax - 3) / CELL) * CELL, math.floor((az - 3) / CELL) * CELL
        s.w, s.h = math.ceil((bx + 3 - s.x0) / CELL), math.ceil((bz + 3 - s.z0) / CELL)
        s.open, s.door, s.onto, s.hop = {}, {}, {}, {}
        s.trains, s.cars, s.car, s.hops = [], {}, [-1] * len(s.zones), [(0, 0, 0)]
        for l in lines:
            if l[0] == 'car': s.cars[l[1]] = (float(l[2]), float(l[3]))
        def cells(l):  # every cell whose middle is inside, the way FloorPlan::each has it
            ax, az, bx, bz = float(l[1]), -float(l[4]), float(l[3]), -float(l[2])
            for z in range(max(0, math.ceil((az - s.z0) / CELL - .5)), s.h):
                if s.z0 + (z + .5) * CELL >= bz: break
                for x in range(max(0, math.ceil((ax - s.x0) / CELL - .5)), s.w):
                    if s.x0 + (x + .5) * CELL >= bx: break
                    yield x, z
        def hop_of(x, z):
            v = (x, z, round(z / CELL) * s.w + round(x / CELL))
            if v not in s.hops: s.hops.append(v)
            return s.hops.index(v)
        s.train = lambda n: next(b for b in s.trains if b['name'] == n)
        for l in lines:
            if l[0] in ('floor', 'stair'):
                for c in cells(l): s.open[c] = s.z[l[8]]
            elif l[0] == 'hop':
                k = hop_of(float(l[5]), -float(l[6]))
                for c in cells(l): s.hop[c] = k
            elif l[0] == 'train':
                b = dict(name=l[1], side=float(l[2]), cars=int(l[3]), zone=s.z[l[5]], kind=l[7],
                         doors=[], path=[], before=0., shares=-1, into=0, home=(0., 0.))
                s.car[b['zone']] = len(s.trains); s.trains.append(b)
            elif l[0] == 'path':
                b = s.train(l[1]); b['before'] = float(l[2])
                b['path'] = [(float(l[i]), -float(l[i + 1])) for i in range(3, len(l) - 2, 3)]
        for l in lines:
            if l[0] == 'share':
                a, b = s.trains.index(s.train(l[1])), s.trains.index(s.train(l[2]))
                s.trains[a]['shares'], s.trains[b]['shares'] = b, a
            if l[0] == 'onto':
                t = s.trains.index(s.train(l[7]))
                s.trains[t]['into'] = hop_of(float(l[5]), -float(l[6]))
                s.trains[t]['home'] = (-float(l[5]), float(l[6]))
                for c in cells(l):
                    a = s.onto.setdefault(c, [0, 0])
                    if a[0] != t + 1: a[1 if a[0] else 0] = t + 1
            if l[0] == 'door': s.train(l[1])['doors'].append((float(l[2]), -float(l[3])))
            if l[0] == 'sill':
                t = s.trains.index(s.train(l[5]))
                for c in cells(l): s.door[c] = t + 1
    def cell(s, x, z):
        return (min(max(int((x - s.x0) / CELL), 0), s.w - 1), min(max(int((z - s.z0) / CELL), 0), s.h - 1))
    def center(s, c): return (s.x0 + (c[0] + .5) * CELL, s.z0 + (c[1] + .5) * CELL)
    def track_at(s, b, ss):  # Berth::track, without the height
        p, k, last = b['path'], (ss + b['before']) / 2, len(b['path']) - 1
        i = int(min(max(k, 0), last - .001)); t = k - i
        def way(j):
            a, bb = p[j - 1 if j else 0], p[min(j + 1, last)]; return math.atan2(a[0] - bb[0], a[1] - bb[1])
        a, bb, fr = p[i], p[i + 1], way(i)
        turn = fr + ((way(i + 1) - fr + math.pi) % (2 * math.pi) - math.pi) * min(max(t, 0), 1)
        return (a[0] + (bb[0] - a[0]) * t, a[1] + (bb[1] - a[1]) * t, turn)
    def how_far(s, b, p):
        least, dist = 1e18, 0
        for i in range(len(b['path']) - 1):
            a, bb = b['path'][i], b['path'][i + 1]; dx, dz = bb[0] - a[0], bb[1] - a[1]
            t = min(max(((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz), 0), 1)
            d = (p[0] - a[0] - dx * t) ** 2 + (p[1] - a[1] - dz * t) ** 2
            if d < least: least, dist = d, (i + t) * 2
        return dist - b['before']
    def hop_at(s, c):  # every door shut: no onto strip leads anywhere, and no sheet edge leads into a car
        if s.car[s.open.get(c, 0)] >= 0: return 0
        k = s.hop.get(c, 0)
        if k:
            idx = c[1] * s.w + c[0] + s.hops[k][2]
            if s.car[s.open.get((idx % s.w, idx // s.w), 0)] >= 0: return 0
        return k

def components(p):
    """The floor with every door shut, in pieces. A step may not change car, the way
    through_the_doors has it once the door cells themselves are not floor."""
    nodes = {c for c in p.open if not p.door.get(c) and not p.onto.get(c, [0])[0]}
    of, seen = {}, set()
    for start in nodes:
        if start in seen: continue
        q, comp = [start], []; seen.add(start)
        while q:
            c = q.pop(); comp.append(c)
            near = [(c[0] + dx, c[1] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
            if k := p.hop_at(c):
                idx = c[1] * p.w + c[0] + p.hops[k][2]; near.append((idx % p.w, idx // p.w))
            for n in near:
                if n in nodes and n not in seen and p.car[p.open[n]] == p.car[p.open[c]]:
                    seen.add(n); q.append(n)
        for c in comp: of[c] = comp[0]
    return of

def clusters(xs, gap=1.5):
    out = []
    for x in sorted(xs, key=lambda x: x[1]):
        if out and x[1] - out[-1][-1][1] <= gap: out[-1].append(x)
        else: out.append([x])
    return out

for name in sys.argv[1:] or ['times_sq', 'union_sq', 'fulton_st']:
    p = Plan(f'resources/rooms/{name}.plan'); piece = components(p)
    # Car floor touching station floor with no door cell in either: the curves do this, and
    # through_the_doors alone is what keeps a step from crossing there.
    touching = collections.Counter()
    for c in p.open:
        if p.car[p.open[c]] < 0 or p.door.get(c): continue
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (c[0] + dx, c[1] + dz)
                if (dx or dz) and n in p.open and p.car[p.open[n]] < 0 and not p.door.get(n):
                    touching[(p.zones[p.open[c]], 'corner' if dx and dz else 'side')] += 1
    pieces = collections.defaultdict(set)
    for c, k in piece.items(): pieces[k].add(p.car[p.open[c]] >= 0)
    mixed = sum(len(v) > 1 for v in pieces.values())
    print(f"\n{name}: {len(p.open)} cells of floor, {len(p.trains)} trains, and with every door shut "
          f"{mixed} pieces of floor a step can walk hold both a car and the station")
    print("  car floor touching plain station floor (through_the_doors is the only wall there): "
          + (', '.join(f"{z} {k} x{n}" for (z, k), n in sorted(touching.items())) or 'none'))
    for ti, b in enumerate(p.trains):
        if b['shares'] >= 0 and b['shares'] < ti: continue  # one track, one edge
        pitch, half = p.cars[b['kind']]; length = b['cars'] * pitch
        def across(s, r):
            a = p.track_at(b, s); o = (math.cos(a[2]) * b['side'], -math.sin(a[2]) * b['side'])
            return (a[0] + b['home'][0] + o[0] * r, a[1] + b['home'][1] + o[1] * r), o
        found, s = [], 0.
        while s <= length:  # the lip, exactly the way find_edges finds it
            r = half - .25
            while r < half + .75:
                c = p.cell(*across(s, r)[0])
                if c in p.open and not p.door.get(c) and not p.onto.get(c, [0])[0] and p.car[p.open[c]] < 0:
                    found.append(r); break
                r += .02
            s += 2
        found.sort(); lip = found[len(found) // 2]
        near, s = {}, -30.
        while s <= length + 30:
            r = -.5
            while r <= lip + 3:
                c = p.cell(*across(s, r)[0])
                if c in p.open: near.setdefault(c, None)
                r += .1
            s += .1
        cells = []
        for c in near:  # measured to the middle of the cell, so two samples agree
            cx, cz = p.center(c); q = (cx - b['home'][0], cz - b['home'][1])
            ss = p.how_far(b, q); a = p.track_at(b, ss)
            o = (math.cos(a[2]) * b['side'], -math.sin(a[2]) * b['side'])
            cells.append((c, ss, (q[0] - a[0]) * o[0] + (q[1] - a[1]) * o[1]))
        plain = [x for x in cells if p.car[p.open[x[0]]] < 0 and not p.door.get(x[0]) and not p.onto.get(x[0], [0])[0]]
        strip = [x for x in plain if lip - .35 <= x[2] <= lip + .45 and 0 <= x[1] <= length]
        zone = collections.Counter(p.open[x[0]] for x in strip).most_common(1)[0][0]
        mine = [x for x in plain if p.open[x[0]] == zone]
        edge = [x for x in mine if lip - .35 <= x[2] <= lip + .45]
        main = collections.Counter(piece[x[0]] for x in edge if x[0] in piece).most_common(1)[0][0]
        edge = [x for x in edge if piece.get(x[0]) == main]
        lo, hi = min(x[1] for x in edge), max(x[1] for x in edge)
        past = [x for x in mine if x[2] < lip - .18]  # a cell middle well past the lip, in the track
        say = []
        for c in clusters(past, 1.0):
            reach = sum(piece.get(x[0]) == main for x in c)
            say.append(f"s {min(x[1] for x in c):.1f}..{max(x[1] for x in c):.1f}, {len(c)} cells, "
                       f"{lip - min(x[2] for x in c):.2f} m past, {reach} of them reachable")
        gaps = [f"{clusters(edge)[i][-1][1]:.1f}..{clusters(edge)[i + 1][0][1]:.1f}"
                for i in range(len(clusters(edge)) - 1)]
        print(f"  {b['name']} ({p.zones[zone]}): train 0..{length:.1f} m, lip {lip:.2f} m from the middle of "
              f"the track, edge {lo:.1f}..{hi:.1f} m ({max(0., -lo):.1f} m before the train, "
              f"{max(0., hi - length):.1f} m past it)" + (f"; no edge floor at {', '.join(gaps)}" if gaps else ''))
        if say: print(f"      plain floor past the lip: {'; '.join(say)}")

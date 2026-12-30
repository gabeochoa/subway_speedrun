#!/usr/bin/env python3
"""Check underground.json and print what random trips feel like.

Standard library only. Exits non-zero on any failure.
It also times walking and door-to-door trips across the whole map.
"""
import heapq, json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path

data = json.loads((Path(__file__).parent / "underground.json").read_text())
areas, lines = data["areas"], data["lines"]
stations, tunnels = data["stations"], data["tunnels"]
errors = []
def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok: errors.append(msg)

by = {s["id"]: s for s in stations}
area_ids = {a["id"] for a in areas}
line_by = {l["id"]: l for l in lines}
check(len(stations) == 237, f"237 stations (got {len(stations)})")
check(len(by) == 237 and len(area_ids) == len(areas) and len(line_by) == len(lines), "all ids are unique")
check(len({s['name'] for s in stations}) == 237, "station names are unique")
check({s['floor'] for s in stations} == set(range(10)), "floors 0 to 9 all have stations: " +
      str(dict(sorted(Counter(s['floor'] for s in stations).items()))))
check(all(s["area"] in area_ids for s in stations), "every station area exists")
check(all(len(a["palette"]) == 5 for a in areas), "every area has 5 palette colors")
check(all(s["size"] in ("small", "medium", "big hall") for s in stations), "station sizes are valid")

# line <-> station ids must agree both ways
ok = True
for l in lines:
    if len(l["stations"]) != len(set(l["stations"])) or any(i not in by for i in l["stations"]): ok = False
    if not l.get("loop") and l["direction_names"] != [by[l["stations"][0]].get("name_en",by[l["stations"][0]]["name"]), by[l["stations"][-1]].get("name_en",by[l["stations"][-1]]["name"])]: ok = False
    for i in l["stations"]:
        if l["id"] not in by[i]["line_ids"]: ok = False
for s in stations:
    if not s["line_ids"]: ok = False
    for lid in s["line_ids"]:
        if lid not in line_by or s["id"] not in line_by[lid]["stations"]: ok = False
check(ok, "line and station ids match both ways, directions name the last stops")

KINDS = {"corridor","stairs","escalator","moving walkway","shopping arcade","old tunnel","spiral stairs","ramp"}
adj = defaultdict(list); seen_pairs = set(); bad = []
for t in tunnels:
    a, b = by.get(t["from"]), by.get(t["to"])
    if not a or not b or t["from"] == t["to"] or t["kind"] not in KINDS: bad.append(t); continue
    pair = tuple(sorted((t["from"], t["to"])))
    if pair in seen_pairs: bad.append(t)
    seen_pairs.add(pair)
    h = math.hypot(a["x"]-b["x"], a["y"]-b["y"]); df = abs(a["floor"]-b["floor"])
    # length must fit the coordinates: never shorter than the straight line,
    # never absurdly longer than a winding corridor plus stairs would be
    if t["floors_changed"] != df: bad.append(t)
    if not (60 <= t["length_m"] <= 250): bad.append(t)
    if t["length_m"] < h - 1 or t["length_m"] > max(80, h*1.35 + df*30 + 12): bad.append(t)
    adj[t["from"]].append((t["to"], t["length_m"])); adj[t["to"]].append((t["from"], t["length_m"]))
check(not bad, f"{len(tunnels)} tunnels: ids, kinds, floors and lengths all fit the coordinates")

degrees = {s["id"]: len(adj[s["id"]]) for s in stations}
# no dead ends at all in this draft, on purpose or otherwise
check(min(degrees.values()) >= 2, f"no dead ends (fewest exits: {min(degrees.values())})")
check(max(degrees.values()) <= 6, f"no station has more than 6 ways out (most: {max(degrees.values())})")

# lines like real ones: gentle turns, no backtracking, small floor changes
tunnel_pairs={tuple(sorted((t["from"],t["to"]))) for t in tunnels}
worst_turn=0; worst_changes=0; line_bad=[]
for l in lines:
    ids=l["stations"]; pts=[by[i] for i in ids]
    steps=list(zip(pts,pts[1:]))+([(pts[-1],pts[0])] if l.get("loop") else [])
    if len(set(ids))!=len(ids): line_bad.append((l["id"],"repeat"))
    vecs=[]
    for A,B in steps:
        if not l.get("express") and tuple(sorted((A["id"],B["id"]))) not in tunnel_pairs: line_bad.append((l["id"],"no tunnel"))
        if abs(A["floor"]-B["floor"])>1: line_bad.append((l["id"],"floor jump"))
        h=math.hypot(B["x"]-A["x"],B["y"]-A["y"])
        if not l.get("express") and not 66<=h<=185: line_bad.append((l["id"],f"spacing {h:.0f}"))
        vecs.append((B["x"]-A["x"],B["y"]-A["y"]))
    changes=sum(A["floor"]!=B["floor"] for A,B in steps); worst_changes=max(worst_changes,changes)
    turns=list(zip(vecs,vecs[1:]))+([(vecs[-1],vecs[0])] if l.get("loop") else [])
    for (x1,y1),(x2,y2) in turns:
        dot=(x1*x2+y1*y2)/(math.hypot(x1,y1)*math.hypot(x2,y2))
        ang=math.degrees(math.acos(max(-1,min(1,dot)))); worst_turn=max(worst_turn,ang)
        if ang>60 or dot<=0: line_bad.append((l["id"],f"turn {ang:.0f}"))
check(not line_bad, f"lines run clean: worst turn {worst_turn:.0f} degrees, no backtracking, local neighboring stops joined, at most 1 floor between stops ({line_bad[:4]})")
check(worst_changes<=6, f"lines stay on one floor for long stretches (most changes on a line: {worst_changes})")
# areas are one connected blob each, over a few neighboring floors
area_bad=[]
for a in areas:
    ids={s["id"] for s in stations if s["area"]==a["id"]}
    aadj={i:[] for i in ids}
    for t in tunnels:
        if t["from"] in ids and t["to"] in ids: aadj[t["from"]].append(t["to"]); aadj[t["to"]].append(t["from"])
    seen=set(); stack=[next(iter(ids))] if ids else []
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); stack+=aadj[u]
    floors=[by[i]["floor"] for i in ids]
    if seen!=ids or not ids: area_bad.append((a["id"],"split",len(seen),len(ids)))
    if floors and max(floors)-min(floors)>5: area_bad.append((a["id"],"floors",min(floors),max(floors)))
check(not area_bad, f"every area is one connected blob over a few neighboring floors ({area_bad})")
check(all(len({line_by[i]["symbol"]["text"] for i in s["line_ids"]})>=2 for s in stations if s["size"]=="big hall"), "big halls sit where lines with different letters cross")
check(len(areas)==12 and len({a["inspired_by"] for a in areas})==12 and all(a["escalator_side"] in ("left","right") and len(a["languages"])==2 and all(a["languages"]) for a in areas),
      "twelve areas inspired by different cities, each with an escalator side and two sign-language slots, which London fills with English twice")
pairs=[l for l in lines if l.get("service")]
def counterpart(l):
    return next((o for o in lines if o is not l and o["color"]==l["color"] and o["symbol"]["text"]==l["symbol"]["text"]), None)
check(len(pairs)==4 and sum(bool(l.get("express")) for l in pairs)==2 and all(counterpart(l) for l in pairs) and
      all(set(l["direction_names"]) != set(counterpart(l)["direction_names"]) for l in pairs if not l.get("express")),
      "four trains share a color and a letter with another, two express and two to different last stops")
check(all(l.get("skipped_stations") for l in lines if l.get("express")), "express lines mark the stops they skip")
check(all(l["symbol"].get("text") and l["symbol"].get("ring_shape") and l["symbol"].get("stripe") for l in lines),
      "every line has a letter, a ring shape and a stripe pattern")
_counts={}
for s in stations: _counts[s["area"]]=_counts.get(s["area"],0)+1
check(35<=_counts["new_york"]<=45 and _counts["new_york"]>max(n for a,n in _counts.items() if a!="new_york") and all(12<=n<=24 for a,n in _counts.items() if a!="new_york"),
      f"New York is the biggest city and the others run 12 to 24 stations ({_counts})")
check(all(set(s["facilities"])=={"lifts","moving_walkways","ticket_gates","shops","wall_map"} and
          all(isinstance(v,bool) for v in s["facilities"].values()) and isinstance(s["open_air"],bool) for s in stations) and
      any(s["floor"]==9 and s["line_ids"] for s in stations),
      f"facilities marked yes or no everywhere; {sum(s['open_air'] for s in stations)} open-air platforms, and floor 9 has served stations")

reached = set(); stack = [stations[0]["id"]]
while stack:
    u = stack.pop()
    if u in reached: continue
    reached.add(u); stack += [v for v, _ in adj[u]]
check(len(reached) == 237, f"fully connected on foot ({len(reached)}/237 reachable)")


# Trains: 22 m/s, 4 seconds a stop, 20 seconds waiting to board.
# Walking is a brisk 2.0 m/s. Door to door can mix both as often as it likes.
def dijkstra(start, graph):
    dist={start:0.0}; pq=[(0.0,0,start)]; n=0
    while pq:
        c,_,u=heapq.heappop(pq)
        if c>dist.get(u,1e18): continue
        for v,w in graph.get(u,()):
            if c+w<dist.get(v,1e18): dist[v]=c+w; n+=1; heapq.heappush(pq,(c+w,n,v))
    return dist
walk_graph=defaultdict(list)
for t in tunnels:
    if not t["hidden"]:
        walk_graph[t["from"]].append((t["to"],t["length_m"]/2.0)); walk_graph[t["to"]].append((t["from"],t["length_m"]/2.0))
walk={s["id"]:dijkstra(s["id"],walk_graph) for s in stations}
full={k:list(v) for k,v in walk_graph.items()}
ride={}
for l in lines:
    ids=l["stations"]; seq=list(zip(ids,ids[1:]))+([(ids[-1],ids[0])] if l.get("loop") else [])
    for i in ids:
        full.setdefault(i,[]).append(((i,l["id"]),20)); full.setdefault((i,l["id"]),[]).append((i,0))
    for a,b in seq:
        sec=math.hypot(by[a]["x"]-by[b]["x"],by[a]["y"]-by[b]["y"])/22+4
        full[(a,l["id"])].append(((b,l["id"]),sec)); full[(b,l["id"])].append(((a,l["id"]),sec))
    # ride times between stops on this line, for counting different ways
    lg=defaultdict(list)
    for a,b in seq:
        sec=math.hypot(by[a]["x"]-by[b]["x"],by[a]["y"]-by[b]["y"])/22+4
        lg[a].append((b,sec)); lg[b].append((a,sec))
    ride[l["id"]]={i:dijkstra(i,lg) for i in ids}
door={s["id"]:dijkstra(s["id"],full) for s in stations}
ids=[s["id"] for s in stations]
walk_pairs=[walk[a][b] for i,a in enumerate(ids) for b in ids[i+1:]]
door_pairs=[door[a][b] for i,a in enumerate(ids) for b in ids[i+1:]]
print(f"\nWalkable in 5 minutes at 2.0 m/s: {sum(v<=300 for v in walk_pairs)}/{len(walk_pairs)} pairs "
      f"({sum(v<=300 for v in walk_pairs)/len(walk_pairs):.0%}), median walk {statistics.median(walk_pairs)/60:.1f} minutes")
print(f"Door to door with trains: median {statistics.median(door_pairs)/60:.1f} minutes, "
      f"worst pair {max(door_pairs)/60:.1f}, {sum(v<=300 for v in door_pairs)/len(door_pairs):.1%} inside 5 minutes")
check(max(door_pairs)<=300, "trains put the whole map inside five minutes door to door")
# different ways: walk only, plus one way for each line used as the main train
rng=random.Random(20261225); ways=[]
for _ in range(300):
    a,b=rng.sample(ids,2); found=[]
    if walk[a][b]<=300: found.append(walk[a][b])
    for l in lines:
        best=min((walk[a][x]+20+ride[l["id"]][x][y]+door[y][b]
                  for x in l["stations"] for y in l["stations"] if x!=y),default=1e18)
        if best<=300: found.append(best)
    ways.append((len(found),min(found)/60 if found else 99,statistics.median(found)/60 if found else 99))
print(f"Different ways in time: median {statistics.median(w[0] for w in ways):.0f} "
      f"(walk only or a different first train), fastest median {statistics.median(w[1] for w in ways):.1f} minutes "
      f"against {statistics.median(w[2] for w in ways):.1f} for a typical way")
check(statistics.median(w[0] for w in ways)>=4, "usually at least four different ways make it in time, some faster")
print("\nAreas:", dict(Counter(s["area"] for s in stations)))
print("Tunnel kinds:", dict(Counter(t["kind"] for t in tunnels)),
      "| hidden:", sum(1 for t in tunnels if t["hidden"]))
sys.exit(1 if errors else 0)

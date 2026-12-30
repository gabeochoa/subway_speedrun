#!/usr/bin/env python3
"""Build subway.json from the MTA's public data.

Usage: python3 build.py DATA_DIR

DATA_DIR holds stations.csv, complexes.csv, entrances.csv and gtfs/.
The result is written next to this script. Schedule facts come from the
GTFS feed itself, not from memory: the feed knows about the F/M swap at
63 St, the northbound 7 skipping 52 St, and other things a person
writing from memory would get wrong.
"""
import csv
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

LAT0, LON0 = 40.75, -73.95  # a point in Queens; x and y are metres from it
BOROUGHS = {"M": "Manhattan", "Bk": "Brooklyn", "Q": "Queens",
            "Bx": "Bronx", "SI": "Staten Island"}
# The MTA's long names say things like "8 Avenue Local" for the E, which
# runs express in Queens. This says what the train actually does.
KIND = {"1": "local", "2": "express", "3": "express", "4": "express",
        "5": "express", "6": "local", "6X": "express", "7": "local",
        "7X": "express", "A": "express", "B": "express and local",
        "C": "local", "D": "express and local", "E": "express and local",
        "F": "express and local", "FX": "express", "G": "local",
        "J": "local", "Z": "express", "L": "local",
        "M": "local", "N": "express and local", "Q": "express and local",
        "R": "local", "W": "local", "GS": "shuttle", "FS": "shuttle",
        "H": "shuttle", "SI": "railway"}
NAMES = {"GS": "42 St Shuttle", "FS": "Franklin Av Shuttle",
         "H": "Rockaway Park Shuttle", "SI": "Staten Island Railway"}
LABELS = {"6X": "<6>", "7X": "<7>", "FX": "<F>", "SI": "SIR",
          "GS": "S", "FS": "S", "H": "S"}


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def xy(lat, lon):
    # Flat earth is fine across one city, and it keeps the game simple.
    return ((lon - LON0) * 111320.0 * math.cos(math.radians(LAT0)),
            (lat - LAT0) * 110540.0)


def place(lat, lon):
    x, y = xy(lat, lon)
    return {"lat": round(lat, 6), "lon": round(lon, 6),
            "x": round(x), "y": round(y)}


def seconds(text):
    h, m, s = (int(v) for v in text.split(":"))
    return h * 3600 + m * 60 + s


def simplify(points, tol=16.0):
    """Douglas-Peucker. Track shapes have a point every few metres."""
    if len(points) < 3:
        return list(points)
    a, b = np.array(points[0], float), np.array(points[-1], float)
    d = b - a
    n = np.hypot(*d)
    pts = np.array(points, float)
    if n == 0:
        dist = np.hypot(*(pts - a).T)
    else:
        dist = np.abs(d[0] * (pts[:, 1] - a[1]) - d[1] * (pts[:, 0] - a[0])) / n
    i = int(np.argmax(dist))
    if dist[i] <= tol:
        return [points[0], points[-1]]
    return simplify(points[:i + 1], tol)[:-1] + simplify(points[i:], tol)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python3 build.py DATA_DIR")
    data = sys.argv[1]
    stations = read(os.path.join(data, "stations.csv"))
    complexes = read(os.path.join(data, "complexes.csv"))
    entrances = read(os.path.join(data, "entrances.csv"))

    def gtfs(name):
        return read(os.path.join(data, "gtfs", name))
    routes, trips = gtfs("routes.txt"), gtfs("trips.txt")
    feed = gtfs("feed_info.txt")[0]

    parts = {r["gtfs_stop_id"]: r for r in stations}
    part_xy = {k: xy(float(r["gtfs_latitude"]), float(r["gtfs_longitude"]))
               for k, r in parts.items()}

    # --- stations, one record per complex ---
    entries = defaultdict(list)
    for r in entrances:
        e = {"kind": r["entrance_type"], "stop_id": r["gtfs_stop_id"],
             "stop_ids": [x.strip() for x in r["gtfs_stop_id"].split(";")],
             "enter": r["entry_allowed"] == "YES",
             "exit": r["exit_allowed"] == "YES"}
        e.update(place(float(r["entrance_latitude"]),
                       float(r["entrance_longitude"])))
        entries[r["complex_id"]].append(e)

    by_complex = defaultdict(list)
    for r in stations:
        by_complex[r["complex_id"]].append(r)

    out_stations = []
    for c in sorted(complexes, key=lambda r: int(r["complex_id"])):
        rec = {"id": int(c["complex_id"]), "name": c["stop_name"],
               "borough": BOROUGHS[c["borough"]],
               "routes": c["daytime_routes"].split()}
        rec.update(place(float(c["latitude"]), float(c["longitude"])))
        rec["parts"] = []
        for r in sorted(by_complex[c["complex_id"]],
                        key=lambda r: r["gtfs_stop_id"]):
            p = {"line": r["line"], "stop_id": r["gtfs_stop_id"],
                 "name": r["stop_name"],
                 "routes": r["daytime_routes"].split(),
                 "structure": r["structure"],
                 "north_label": r["north_direction_label"],
                 "south_label": r["south_direction_label"]}
            p.update(place(float(r["gtfs_latitude"]),
                           float(r["gtfs_longitude"])))
            rec["parts"].append(p)
        rec["entrances"] = entries[c["complex_id"]]
        out_stations.append(rec)
    complex_of = {r["gtfs_stop_id"]: int(r["complex_id"]) for r in stations}

    # --- the weekday schedule ---
    weekday = {r["trip_id"]: r for r in trips if r["service_id"] == "Weekday"}
    if len(weekday) < 100:
        sys.exit("the feed has %d Weekday trips, and its service ids are %s. The old subway.json is untouched."
                 % (len(weekday), ", ".join(sorted({r["service_id"] for r in trips}))))
    stop_times = defaultdict(list)
    for r in gtfs("stop_times.txt"):
        if r["trip_id"] in weekday:
            stop_times[r["trip_id"]].append(r)
    for v in stop_times.values():
        v.sort(key=lambda r: int(r["stop_sequence"]))

    # Track shapes, in metres. The shape passes through the exact point
    # of every station on its tracks, which is how we find skipped stops.
    shapes = defaultdict(list)
    for r in gtfs("shapes.txt"):
        shapes[r["shape_id"]].append(
            (int(r["shape_pt_sequence"]),
             xy(float(r["shape_pt_lat"]), float(r["shape_pt_lon"]))))
    shapes = {k: np.array([p for _, p in sorted(v)])
              for k, v in shapes.items()}
    part_ids = list(parts)
    part_pts = np.array([part_xy[k] for k in part_ids])

    tracks = {}  # (stop_a, stop_b) sorted -> [points, services, direct]

    def add_track(a, b, points, service, direct):
        if a == b:
            return
        if b < a:
            a, b, points = b, a, points[::-1]
        old = tracks.get((a, b))
        if old is None:
            tracks[(a, b)] = [points, {service}, direct]
            return
        old[1].add(service)
        # A train that stops at both ends drew this stretch on its own
        # tracks. That beats the same stretch cut out of an express run.
        if direct and not old[2]:
            old[0], old[2] = points, True

    def pattern_detail(trip_id, service):
        """Stops, skipped stops and track stretches for one trip."""
        rows = stop_times[trip_id]
        stops = [r["stop_id"][:-1] for r in rows]
        shape = shapes[weekday[trip_id]["shape_id"]]
        # Nearest shape point for each stop, never going backwards, so a
        # line that loops near itself cannot match the wrong pass.
        at, start = [], 0
        for s in stops:
            d = np.hypot(*(shape[start:] - np.array(part_xy[s])).T)
            start += int(np.argmin(d))
            at.append(start)
        skipped = []
        for i in range(len(stops) - 1):
            seg = shape[at[i]:at[i + 1] + 1]
            nodes = [(0, stops[i])]
            if len(seg) > 2:
                # A station the train runs past sits within a metre or
                # two of the shape. A station on another line upstairs
                # does not, which is why the limit is this tight.
                d = np.min(np.hypot(
                    part_pts[:, None, 0] - seg[None, :, 0],
                    part_pts[:, None, 1] - seg[None, :, 1]), axis=1)
                for j in np.nonzero(d <= 2.0)[0]:
                    pid = part_ids[j]
                    if pid in (stops[i], stops[i + 1]):
                        continue
                    k = int(np.argmin(np.hypot(
                        *(seg - np.array(part_xy[pid])).T)))
                    # Skip anything at the very ends: those are the other
                    # platforms of the station we just stopped at.
                    if (np.hypot(*(seg[k] - seg[0])) > 90 and
                            np.hypot(*(seg[k] - seg[-1])) > 90):
                        nodes.append((k, pid))
            nodes = sorted(set(nodes))
            nodes.append((len(seg) - 1, stops[i + 1]))
            skipped += [p for _, p in nodes[1:-1]]
            for (ka, a), (kb, b) in zip(nodes, nodes[1:]):
                pts = [part_xy[a]] + [tuple(p) for p in seg[ka + 1:kb]] \
                    + [part_xy[b]]
                add_track(a, b, simplify(pts), service, len(nodes) == 2)
        return stops, skipped

    # Trains an hour, counted from departures. The last stop of a trip
    # is not a train you can catch, so it does not count there.
    freq = defaultdict(lambda: {"am": Counter(), "pm": Counter()})
    for tid, rows in stop_times.items():
        t = weekday[tid]
        for r in rows[:-1]:
            s = seconds(r["departure_time"])
            window = ("am" if 8 * 3600 <= s < 9 * 3600 else
                      "pm" if 17 * 3600 <= s < 18 * 3600 else None)
            if window:
                key = (t["route_id"], t["direction_id"], r["stop_id"][:-1])
                freq[key][window][t["trip_headsign"]] += 1

    services = []
    for route in routes:
        rid = route["route_id"]
        rec = {"id": rid,
               "label": LABELS.get(rid, route["route_short_name"]),
               "name": NAMES.get(rid, route["route_short_name"]),
               "long_name": route["route_long_name"],
               "color": "#" + route["route_color"],
               "text_color": "#" + route["route_text_color"],
               "kind": KIND[rid], "ends": [], "directions": []}
        ends = []
        for direction in "01":
            mine = [(tid, stop_times[tid]) for tid in stop_times
                    if weekday[tid]["route_id"] == rid
                    and weekday[tid]["direction_id"] == direction]
            if not mine:
                continue
            # A normal weekday is the middle of the day, not the rush
            # and not 3am. Trips starting 10:30 to 14:00 cover the
            # <6>, which only runs from mid-morning on.
            midday = [tid for tid, rows in mine
                      if 10.5 * 3600 <= seconds(rows[0]["departure_time"])
                      < 14 * 3600]
            rush_only = not midday
            pool = [tid for tid, _ in mine] if rush_only else midday
            patterns = Counter()
            example = {}
            for tid in pool:
                p = tuple(r["stop_id"] for r in stop_times[tid])
                patterns[p] += 1
                example.setdefault(p, tid)
            # The full run wins over a short turn, so the 6 goes to
            # Pelham Bay Park even though more trains end at Parkchester.
            ranked = sorted(patterns.items(),
                            key=lambda kv: (-len(kv[0]), -kv[1]))
            main_p, _ = ranked[0]
            stops, skipped = pattern_detail(example[main_p], rid)
            d = {"direction_id": int(direction),
                 "bound": ("northbound" if main_p[0].endswith("N")
                           else "southbound"),
                 "when": "rush hours only" if rush_only
                         else "weekday midday",
                 "destination": weekday[example[main_p]]["trip_headsign"],
                 "stops": stops,
                 "stations": [complex_of[s] for s in stops],
                 "skipped": skipped, "variants": [], "trains": {}}
            for p, count in ranked[1:]:
                if count < 3 or rush_only:
                    continue  # a yard move or a one-off, not a pattern
                vs, vk = pattern_detail(example[p], rid)
                d["variants"].append({
                    "destination": weekday[example[p]]["trip_headsign"],
                    "from": parts[vs[0]]["stop_name"],
                    "trips": count, "stops": vs,
                    "stations": [complex_of[s] for s in vs], "skipped": vk})
            # The ends of the line: the full run, plus real branches like
            # Lefferts Blvd. A short turn ends in the middle, so it is out.
            for s in (stops[0], stops[-1]):
                ends.append(parts[s]["stop_name"])
            for v in d["variants"]:
                for s in (v["stops"][0], v["stops"][-1]):
                    if s not in stops:
                        ends.append(parts[s]["stop_name"])
            for (r2, dir2, stop), windows in sorted(freq.items()):
                if r2 != rid or dir2 != direction:
                    continue
                d["trains"][stop] = {
                    "station": complex_of[stop],
                    "am": sum(windows["am"].values()),
                    "pm": sum(windows["pm"].values()),
                    "am_to": dict(windows["am"].most_common()),
                    "pm_to": dict(windows["pm"].most_common())}
            rec["directions"].append(d)
        rec["ends"] = sorted(set(ends))
        services.append(rec)

    # --- transfers ---
    # GTFS lists every free transfer. Pairs inside one complex stay
    # under fare control. The rest put you out on the street, and there
    # are only two of those in the whole system.
    def street_distance(a, b):
        # Closest pair of entrances, walked as a grid rather than as
        # the crow flies, because you cannot walk through buildings.
        ea = [xy(float(r["entrance_latitude"]), float(r["entrance_longitude"]))
              for r in entrances if r["gtfs_stop_id"] == a]
        eb = [xy(float(r["entrance_latitude"]), float(r["entrance_longitude"]))
              for r in entrances if r["gtfs_stop_id"] == b]
        if not ea or not eb:
            ea, eb = [part_xy[a]], [part_xy[b]]
        return round(min(abs(p[0] - q[0]) + abs(p[1] - q[1])
                         for p in ea for q in eb))

    pairs = {}
    for r in gtfs("transfers.txt"):
        a, b = r["from_stop_id"], r["to_stop_id"]
        if a != b:
            pairs[tuple(sorted((a, b)))] = int(r["min_transfer_time"])
    transfers = []
    outside = {}
    for (a, b), secs in sorted(pairs.items()):
        if complex_of[a] == complex_of[b]:
            transfers.append({
                "inside": True, "from_stop": a, "to_stop": b,
                "from_station": complex_of[a], "to_station": complex_of[b],
                "distance_m": round(math.hypot(
                    part_xy[a][0] - part_xy[b][0],
                    part_xy[a][1] - part_xy[b][1])),
                "min_seconds": secs})
        else:
            # Lexington Av/63 St connects to both platform sets at
            # 59 St. That is one walk, not two transfers.
            key = tuple(sorted((complex_of[a], complex_of[b])))
            outside.setdefault(key, []).append((a, b, secs))
    for (ca, cb), group in sorted(outside.items()):
        a, b, secs = min(group, key=lambda g: street_distance(g[0], g[1]))
        transfers.append({
            "inside": False, "from_stop": a, "to_stop": b,
            "stops": sorted({s for g in group for s in g[:2]}),
            "from_station": complex_of[a], "to_station": complex_of[b],
            "distance_m": street_distance(a, b), "min_seconds": secs})

    doc = {
        "meta": {
            "source": "MTA public data: GTFS static schedule, subway "
                      "stations, station complexes and entrances",
            "gtfs_version": feed["feed_version"],
            "gtfs_dates": [feed["feed_start_date"], feed["feed_end_date"]],
            "origin": {"lat": LAT0, "lon": LON0},
            "units": "x is metres east of the origin, y is metres north",
            "trains": "trains counts departures from 8 to 9 am and from "
                      "5 to 6 pm on a normal weekday, with the "
                      "destination on the train",
            "skipped": "skipped lists stations the train runs past "
                       "without stopping, in order",
            "note": "The Staten Island Railway does not connect to the "
                    "subway. You reach St George by ferry.",
        },
        "stations": out_stations,
        "services": services,
        "transfers": transfers,
        "tracks": [{"from_stop": a, "to_stop": b,
                    "services": sorted(s),
                    "points": [[round(x), round(y)] for x, y in pts]}
                   for (a, b), (pts, s, _) in sorted(tracks.items())],
    }
    if (len(out_stations) < 400 or len(services) < 25 or len(tracks) < 400
            or not transfers or any(len(s["directions"]) != 2 or
            any(not d["stops"] for d in s["directions"]) for s in services)):
        sys.exit("the feed built only %d stations, %d services, %d tracks and %d transfers. "
                 "That is not the subway, so the old subway.json is untouched."
                 % (len(out_stations), len(services), len(tracks), len(transfers)))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "subway.json")
    with open(out + ".part", "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    os.rename(out + ".part", out)
    print("%s: %d stations, %d services, %d transfers (%d outside), "
          "%d track stretches, %.2f MB"
          % (out, len(out_stations), len(services), len(transfers),
             sum(1 for t in transfers if not t["inside"]), len(tracks),
             os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Check subway.json against facts from outside it.

The facts below were read on the web on 2026-12-25, from the MTA's
subway facts page (mta.info/agency/new-york-city-transit/
subway-bus-facts-2019) and from Wikipedia's list of subway services,
its list of transfer stations, and its New York City Subway article.
They are written out here in full on purpose. A check that reads the
same numbers it is checking would pass no matter what went wrong.
"""
from collections import defaultdict, deque
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "subway.json")))
STATIONS = {s["id"]: s for s in D["stations"]}
PARTS = {p["stop_id"]: (s, p) for s in D["stations"] for p in s["parts"]}
SERVICES = {s["id"]: s for s in D["services"]}
failures = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


# The MTA says 472 stations, seven numbered routes, fifteen lettered
# routes and three shuttles. The station dataset splits three places
# the MTA counts once: a train needs a stop id for each set of
# platforms even where the public sees one station.
subway = [s for s in D["stations"] if s["borough"] != "Staten Island"]
island = [s for s in D["stations"] if s["borough"] == "Staten Island"]
platforms = [p for s in subway for p in s["parts"]]
check(len(platforms) == 472 + 3,
      "472 MTA stations plus 3 extra platform sets (%d)" % len(platforms))
check(len(subway) == 424, "424 subway stations counting complexes once")
check(len(island) == 21, "21 Staten Island Railway stations")
numbered = [s for s in SERVICES if s.isdigit()]
lettered = [s for s, r in SERVICES.items()
            if len(s) == 1 and s.isalpha() and r["kind"] != "shuttle"]
shuttles = [s for s, r in SERVICES.items() if r["kind"] == "shuttle"]
check(len(numbered) == 7, "7 numbered routes: %s" % " ".join(sorted(numbered)))
check(len(lettered) == 15, "15 lettered routes: %s" % " ".join(sorted(lettered)))
check(len(shuttles) == 3, "3 shuttles (42 St, Franklin Av, Rockaway Park)")
check(len(SERVICES) == 29,
      "29 records in all, counting <6> <7> <F> and Staten Island")

ENDS = {
    "1": ["South Ferry", "Van Cortlandt Park-242 St"],
    "2": ["Flatbush Av-Brooklyn College", "Wakefield-241 St"],
    "3": ["Harlem-148 St", "New Lots Av"],
    "4": ["Crown Hts-Utica Av", "Woodlawn"],
    "5": ["Eastchester-Dyre Av", "Flatbush Av-Brooklyn College"],
    "6": ["Brooklyn Bridge-City Hall", "Pelham Bay Park"],
    "6X": ["Brooklyn Bridge-City Hall", "Pelham Bay Park"],
    "7": ["34 St-Hudson Yards", "Flushing-Main St"],
    "7X": ["34 St-Hudson Yards", "Flushing-Main St"],
    "A": ["Far Rockaway-Mott Av", "Inwood-207 St", "Ozone Park-Lefferts Blvd"],
    "B": ["Bedford Park Blvd", "Brighton Beach"],
    "C": ["168 St", "Euclid Av"],
    "D": ["Coney Island-Stillwell Av", "Norwood-205 St"],
    "E": ["Jamaica Center-Parsons/Archer", "World Trade Center"],
    "F": ["Coney Island-Stillwell Av", "Jamaica-179 St"],
    "FX": ["Coney Island-Stillwell Av", "Jamaica-179 St"],
    "G": ["Church Av", "Court Sq"],
    "J": ["Broad St", "Jamaica Center-Parsons/Archer"],
    "Z": ["Broad St", "Jamaica Center-Parsons/Archer"],
    "L": ["8 Av", "Canarsie-Rockaway Pkwy"],
    "M": ["Forest Hills-71 Av", "Middle Village-Metropolitan Av"],
    "N": ["Astoria-Ditmars Blvd", "Coney Island-Stillwell Av"],
    "Q": ["96 St", "Coney Island-Stillwell Av"],
    "R": ["Bay Ridge-95 St", "Forest Hills-71 Av"],
    "W": ["Astoria-Ditmars Blvd", "Whitehall St-South Ferry"],
    "GS": ["Grand Central-42 St", "Times Sq-42 St"],
    "FS": ["Franklin Av", "Prospect Park"],
    "H": ["Broad Channel", "Rockaway Park-Beach 116 St"],
    "SI": ["St George", "Tottenville"],
}
for service, ends in ENDS.items():
    got = SERVICES[service]["ends"]
    check(got == ends, "%s ends at %s%s" % (
        SERVICES[service]["label"], " and ".join(ends),
        "" if got == ends else " (got %s)" % got))

# The stations where a mistake would show at once.
ROUTES = {
    611: "1 2 3 7 A C E N Q R W S",     # Times Sq-42 St
    602: "4 5 6 L N Q R W",             # 14 St-Union Sq
    628: "2 3 4 5 A C J Z",             # Fulton St, Manhattan
    617: "2 3 4 5 B D N Q R",           # Atlantic Av-Barclays Center
    610: "4 5 6 7 S",                   # Grand Central-42 St
    606: "7 E F G",                     # Court Sq-23 St
    616: "7 E F M R",                   # Jackson Heights-Roosevelt Av
    621: "A C J Z L",                   # Broadway Junction
    58: "D F N Q",                      # Coney Island-Stillwell Av
    223: "M Q",                         # Lexington Av/63 St, after the F/M swap
    222: "M",                           # Roosevelt Island
    461: "7 N W",                       # Queensboro Plaza
    292: "G",                           # Fulton St, Brooklyn, is only the G
}
for sid, routes in ROUTES.items():
    s = STATIONS[sid]
    check(s["routes"] == routes.split(),
          "%s has %s" % (s["name"], routes))

check(all(
    stop in PARTS
    for s in D["services"] for d in s["directions"]
    for stop in d["stops"] + d["skipped"] + list(d["trains"])
    + [x for v in d["variants"] for x in v["stops"] + v["skipped"]]),
    "every stop on every service exists")
check(all(len(d["stops"]) == len(d["stations"]) and
          all(PARTS[stop][0]["id"] == sid for stop, sid in zip(d["stops"], d["stations"]))
          for s in D["services"] for d in s["directions"]),
      "every stop points at the right station, with none left over")
check(all(len(s["directions"]) == 2 and
          {d["bound"] for d in s["directions"]} == {"northbound", "southbound"}
          for s in D["services"]),
      "every service runs in exactly two directions")
check(all(len(v["stops"]) == len(v["stations"]) and
          all(PARTS[stop][0]["id"] == sid for stop, sid in zip(v["stops"], v["stations"]))
          for s in D["services"] for d in s["directions"] for v in d["variants"]),
      "every variant stop points at the right station")
check(all(t["from_stop"] in PARTS and t["to_stop"] in PARTS and
          t["services"] and set(t["services"]) <= set(SERVICES) and len(t["points"]) >= 2
          for t in D["tracks"]),
      "every track joins real platforms for real services")
neighbours = defaultdict(list)
for t in D["tracks"]:
    neighbours[t["from_stop"]].append((t["to_stop"], t["services"]))
    neighbours[t["to_stop"]].append((t["from_stop"], t["services"]))
def connected(a, b, service):
    seen, queue = {a}, deque([a])
    while queue:
        here = queue.popleft()
        if here == b:
            return True
        for nxt, services in neighbours[here]:
            if service in services and nxt not in seen:
                seen.add(nxt); queue.append(nxt)
    return False
check(all(connected(a, b, s["id"])
          for s in D["services"] for d in s["directions"]
          for run in [d] + d["variants"]
          for a, b in zip(run["stops"], run["stops"][1:])),
      "track connects every pair of stops every train runs between")
check(all(len(d["stops"]) == len(set(d["stops"]))
          for s in D["services"] for d in s["directions"]),
      "no train stops at the same platforms twice")
check(all(not set(d["stops"]) & set(d["skipped"])
          for s in D["services"] for d in s["directions"]),
      "a train never both stops at and skips a station")
check(len(PARTS) == sum(len(s["parts"]) for s in D["stations"]),
      "platform ids are unique")


def stops(service, bound="southbound"):
    return next(d for d in SERVICES[service]["directions"]
                if d["bound"] == bound)


def names(ids):
    return [PARTS[i][1]["name"] for i in ids]


# Local means local. The 7 is left out: this schedule has northbound
# trains skipping 52 St and 69 St while those platforms are shut.
for service in "1 C G J L M R W 6".split():
    check(all(not d["skipped"] for d in SERVICES[service]["directions"]),
          "the %s makes every stop" % service)
check(names(stops("7", "northbound")["skipped"]) == ["52 St", "69 St"],
      "northbound 7 trains skip the shut 52 St and 69 St platforms")
check("51 St" in names(stops("4")["skipped"]),
      "the 4 runs past 51 St, which only the 6 serves")
check("23 St" in names(stops("A")["skipped"]) and
      "Spring St" in names(stops("A")["skipped"]),
      "the A runs past 23 St and Spring St")
check("65 St" in names(stops("E")["skipped"]),
      "the E runs express in Queens, past 65 St")
check("66 St-Lincoln Center" in names(stops("2")["skipped"]),
      "the 2 runs past 66 St-Lincoln Center")
check(stops("A")["stations"].count(199) == 1 and
      any("Ozone Park-Lefferts Blvd" == v["destination"]
          for v in stops("A")["variants"]),
      "the A forks to Far Rockaway and to Lefferts Boulevard")
check(all(d["when"] == "rush hours only"
          for s in ("7X", "Z", "FX") for d in SERVICES[s]["directions"]),
      "the <7>, Z and <F> are rush hour trains, with no midday trip")
a = stops("A")["trains"]["A51"]
check(a["am"] > 0 and a["pm"] > a["am"] and
      set(a["pm_to"]) >= {"Far Rockaway-Mott Av", "Ozone Park-Lefferts Blvd"},
      "evening A trains at Broadway Junction show both branch destinations")
check(stops("L", "northbound")["trains"]["L03"]["am"] >= 15,
      "the L at Union Sq runs at least 15 trains in the morning hour")
check(stops("GS")["trains"]["902"]["am"] >= 15,
      "the 42 St Shuttle leaves Times Sq at least 15 times an hour")
check(all(0 <= t["am"] <= 40 and 0 <= t["pm"] <= 40
          for s in D["services"] for d in s["directions"]
          for t in d["trains"].values()),
      "trains an hour stays in a range a railroad can run")

outside = [t for t in D["transfers"] if not t["inside"]]
pairs = {tuple(sorted((STATIONS[t["from_station"]]["name"],
                        STATIONS[t["to_station"]]["name"]))) for t in outside}
check(len(outside) == 2,
      "exactly two transfers go out on the street")
check(("Lexington Av/59 St", "Lexington Av/63 St") in pairs,
      "Lexington Av/63 St to 59 St is a walk outside")
check(("Junius St", "Livonia Av") in pairs,
      "Junius St to Livonia Av is a walk outside")
check(all(100 < t["distance_m"] < 600 for t in outside),
      "both street walks have a walking distance")
check(all(t["from_station"] == t["to_station"]
          for t in D["transfers"] if t["inside"]),
      "every inside transfer stays in one station")
check(not any(STATIONS[t["from_station"]]["borough"] == "Staten Island"
              or STATIONS[t["to_station"]]["borough"] == "Staten Island"
              for t in D["transfers"]),
      "Staten Island has no transfer to the subway")
check(not any("SI" in t["services"] and len(t["services"]) > 1
              for t in D["tracks"]),
      "no subway train shares Staten Island tracks")

check(all(s["entrances"] for s in D["stations"]),
      "every station has at least one street entrance")
check(sum(len(s["entrances"]) for s in D["stations"]) > 2000,
      "more than 2000 entrances in all")
check(all(stop.strip() in PARTS
          for s in D["stations"] for e in s["entrances"]
          for stop in e.get("stop_ids", e["stop_id"].split(";"))),
      "every entrance names real platforms, including the ones with several")
check(any(not e["enter"] for s in D["stations"] for e in s["entrances"]),
      "exit-only stairs are marked as exit-only")
check(PARTS["R01"][1]["north_label"] == "Last Stop" and
      PARTS["R01"][1]["south_label"] == "Manhattan",
      "Astoria-Ditmars Blvd keeps its real direction signs")
check(len(STATIONS[611]["parts"]) == 5,
      "Times Sq has five sets of platforms")
check(all(-26000 < s["x"] < 17000 and -27000 < s["y"] < 17500
          for s in D["stations"]),
      "every station lands inside the city, in metres")
check(os.path.getsize(os.path.join(HERE, "subway.json")) < 1500000,
      "subway.json stays under 1.5 MB")

print()
print("%d failures" % len(failures))
sys.exit(1 if failures else 0)

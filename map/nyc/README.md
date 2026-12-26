# The real New York City subway

Stations, platforms, entrances, trains, transfers and track shapes come
from the MTA's public data: its static GTFS schedule (the fall 2026 pick,
good from November 2026 to May 2027) and its subway stations, station
complexes and entrances files. The shoreline and the parks come from NYC
Open Data, the borough boundaries and parks properties datasets. All of it
was downloaded on 25 December 2026.

The pictures are our own drawing from those numbers. Nothing traces the
MTA's map, and the badges are plain squares holding the letter and color
that came in the data. Manhattan gets more room than geography allows, so
neither picture is to scale.

To rebuild everything, with Python 3, numpy and Pillow:

    python3 build.py DATA_DIR
    python3 check.py
    python3 draw.py

DATA_DIR is the folder holding `stations.csv`, `complexes.csv`,
`entrances.csv` and `gtfs/`. `shore.json` is the trimmed shoreline, kept
here so the pictures do not need a download.

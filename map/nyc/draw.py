#!/usr/bin/env python3
"""Draw map.png and wall.png from subway.json and shore.json.

This is our own drawing from the numbers. Nothing here traces the MTA's
map, and the route badges are plain squares holding the letter and the
color that came in the data.

Manhattan gets more room than geography allows. Each axis is stretched
where stations are thick on the ground and squeezed where they are
thin, which keeps every station in its true order and keeps the shape
of the city readable. It is not to scale, and the map says so.
"""
import json
import math
import os
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "subway.json")))
SHORE = json.load(open(os.path.join(HERE, "shore.json")))
STATIONS = DATA["stations"]
BY_ID = {s["id"]: s for s in STATIONS}
PART = {p["stop_id"]: (s, p) for s in STATIONS for p in s["parts"]}
SERVICES = {s["id"]: s for s in DATA["services"]}
# A fixed order for trains that share tracks, so a bundle keeps the same
# order from one end of a trunk to the other instead of braiding.
ORDER = ["1", "2", "3", "4", "5", "6", "6X", "7", "7X", "A", "C", "E",
         "B", "D", "F", "FX", "M", "G", "J", "Z", "L", "N", "Q", "R",
         "W", "GS", "FS", "H", "SI"]
RUSH = {"6X", "7X", "FX", "Z"}

WATER = (198, 219, 228)
LAND = (247, 243, 234)
ELSEWHERE = (233, 229, 219)
PARK = (205, 220, 190)
INK = (28, 30, 34)
FAINT = (112, 118, 124)

SHORT = {
    611: "Times Sq-42 St", 624: "Chambers St / WTC / Cortlandt St",
    601: "14 St / 6 Av", 618: "14 St / 8 Av", 602: "14 St-Union Sq",
    616: "Jackson Hts-Roosevelt Av", 622: "Brooklyn Bridge-City Hall",
    620: "Borough Hall / Court St", 626: "Franklin Av / Botanic Garden",
    619: "Broadway-Lafayette St", 606: "Court Sq-23 St",
    609: "42 St-Bryant Park", 612: "Lexington Av/51-53 Sts",
    617: "Atlantic Av-Barclays Center", 359: "Flatbush Av-Brooklyn College",
    605: "168 St-Washington Heights", 629: "Metropolitan Av / Lorimer St",
    278: "Jamaica Center-Parsons/Archer",
}
# The wall poster names the stations a rider steers by, and no more.
WALL_NAMES = [611, 610, 602, 628, 622, 635, 607, 614, 618,
              617, 620, 636, 621, 606, 616, 461, 605, 604, 143,
              293, 475, 471, 447, 1, 254, 278, 261, 58, 39, 138, 352, 345,
              359, 199, 360, 416, 378, 442, 195, 108]


def font(size, bold=False):
    # Pillow finds a font by name, so no path here depends on one machine.
    for name, index in (("Helvetica.ttc", 1 if bold else 0),
                        ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", 0)):
        try:
            return ImageFont.truetype(name, size, index=index)
        except OSError:
            continue
    return ImageFont.load_default()


def hexrgb(text):
    return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))


# ---------------- geometry ----------------

def axis_warp(values, weights, lo, hi, plain, reach=700.0):
    """Mix plain geography with how thick the stations are.

    The second half is a smoothed count of stations below a point, so a
    crowded band of the city takes room from an empty one.
    """
    values = np.asarray(values, float)

    def raw(v):
        v = np.asarray(v, float)
        share = np.sum(weights / (1 + np.exp(-(v[..., None] - values) / reach)),
                       axis=-1) / weights.sum()
        return plain * (v - lo) / (hi - lo) + (1 - plain) * share
    a, b = raw(np.array([lo]))[0], raw(np.array([hi]))[0]
    return lambda v: (raw(v) - a) / (b - a)


def city_transform(box, x_plain=0.55, y_plain=0.28, domain=None):
    x0, y0, x1, y1 = box
    city = [s for s in STATIONS if s["borough"] != "Staten Island"]
    w = np.array([2.5 if s["borough"] == "Manhattan" else 1.0 for s in city])
    lo_x, hi_x, lo_y, hi_y = domain or (-10200, 18800, -21200, 18300)
    fx = axis_warp([s["x"] for s in city], w, lo_x, hi_x, x_plain)
    fy = axis_warp([s["y"] for s in city], w, lo_y, hi_y, y_plain)

    def T(points):
        p = np.asarray(points, float).reshape(-1, 2)
        return np.column_stack([x0 + fx(p[:, 0]) * (x1 - x0),
                                y1 - fy(p[:, 1]) * (y1 - y0)])
    return T


def flat_transform(box, domain):
    """True scale, for the insets. Downtown at true scale is the point."""
    x0, y0, x1, y1 = box
    lo_x, hi_x, lo_y, hi_y = domain
    scale = min((x1 - x0) / (hi_x - lo_x), (y1 - y0) / (hi_y - lo_y))
    cx = (x0 + x1) / 2 - (lo_x + hi_x) / 2 * scale
    cy = (y0 + y1) / 2 + (lo_y + hi_y) / 2 * scale
    return lambda points: np.column_stack([
        cx + np.asarray(points, float).reshape(-1, 2)[:, 0] * scale,
        cy - np.asarray(points, float).reshape(-1, 2)[:, 1] * scale])


# ---------------- paths through the track graph ----------------

EDGES = {}
for t in DATA["tracks"]:
    EDGES[tuple(sorted((t["from_stop"], t["to_stop"])))] = t
NEIGHBOURS = {}
for (a, b), t in EDGES.items():
    NEIGHBOURS.setdefault(a, []).append(b)
    NEIGHBOURS.setdefault(b, []).append(a)


def route_between(a, b, service):
    """The stretches of track a train covers between two of its stops."""
    seen = {a: None}
    queue = deque([a])
    while queue:
        node = queue.popleft()
        if node == b:
            break
        for nxt in NEIGHBOURS.get(node, []):
            if nxt not in seen and service in EDGES[tuple(sorted((node, nxt)))]["services"]:
                seen[nxt] = node
                queue.append(nxt)
    if b not in seen:
        raise SystemExit(f"the {service} has no track from {a} to {b}")
    path = [b]
    while path[-1] != a:
        path.append(seen[path[-1]])
    return path[::-1]


def service_paths(service):
    """Node sequences for a service: its full run, plus its branches.

    One direction is enough to draw the railroad. The other direction
    covers the same tracks, and drawing it too only thickens lines.
    """
    paths = []
    rec = SERVICES[service]
    chosen = rec["directions"][:1]
    for d in chosen:
        runs = [d] + [v for v in d["variants"]
                      if set(v["stops"]) - set(d["stops"])]
        for run in runs:
            nodes = []
            for a, b in zip(run["stops"], run["stops"][1:]):
                leg = route_between(a, b, service)
                nodes += leg[:-1]
            nodes.append(run["stops"][-1])
            paths.append(nodes)
    return paths


PATHS = {s: service_paths(s) for s in ORDER}
# Give every stretch one direction for good. Without this a bundle
# would flip its order wherever the stop ids happen to sort the other way.
CANONICAL = {}
for s in ORDER:
    for nodes in PATHS[s]:
        for a, b in zip(nodes, nodes[1:]):
            CANONICAL.setdefault(tuple(sorted((a, b))), (a, b))


def densify(points, step=220.0):
    out = [np.array(points[0], float)]
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        n = max(1, int(np.hypot(*(b - a)) // step) + 1)
        out += [a + (b - a) * i / n for i in range(1, n + 1)]
    return np.array(out)


def smooth(values, sigma):
    if sigma <= 0 or len(values) < 5:
        return values
    r = int(sigma * 3)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    padded = np.pad(values, ((r, r), (0, 0)) if values.ndim == 2 else (r, r),
                    mode="edge")
    if values.ndim == 2:
        return np.column_stack([np.convolve(padded[:, i], k, "valid")
                                for i in range(2)])
    return np.convolve(padded, k, "valid")


def offset_path(nodes, service, included, transform, gap):
    """One train's line, pushed sideways to its place in each bundle."""
    points, offsets = [], []
    for a, b in zip(nodes, nodes[1:]):
        key = tuple(sorted((a, b)))
        edge = EDGES.get(key)
        if edge is None:
            raw = np.array([[PART[a][1]["x"], PART[a][1]["y"]],
                            [PART[b][1]["x"], PART[b][1]["y"]]], float)
            here = [service]
        else:
            raw = np.array(edge["points"], float)
            if (edge["from_stop"], edge["to_stop"]) != (a, b):
                raw = raw[::-1]
            here = [s for s in ORDER if s in included and s in edge["services"]]
        raw = densify(raw)
        place = (here.index(service) - (len(here) - 1) / 2) * gap
        if CANONICAL.get(key, (a, b)) != (a, b):
            place = -place
        drawn = transform(raw)
        points += list(drawn[:-1])
        offsets += [place] * (len(drawn) - 1)
    last = PART[nodes[-1]][1]
    points.append(transform([[last["x"], last["y"]]])[0])
    offsets.append(offsets[-1] if offsets else 0)
    points, offsets = np.array(points, float), np.array(offsets, float)

    # Resample every few pixels, then ease both the track and the
    # sideways push. That is what turns a kink at a junction into a
    # train swinging onto its own tracks.
    steps = np.hypot(*np.diff(points, axis=0).T)
    total = np.concatenate([[0], np.cumsum(steps)])
    if total[-1] < 10:
        return points
    at = np.arange(0, total[-1], 5.0)
    at = np.append(at, total[-1])
    xy = np.column_stack([np.interp(at, total, points[:, i]) for i in range(2)])
    off = np.interp(at, total, offsets)
    ends = xy[[0, -1]].copy()
    xy = smooth(xy, 1.6)
    xy[0], xy[-1] = ends
    off = smooth(off, 5.0)
    tangent = np.gradient(xy, axis=0)
    length = np.hypot(*tangent.T)
    length[length == 0] = 1
    normal = np.column_stack([-tangent[:, 1], tangent[:, 0]]) / length[:, None]
    return xy + normal * off[:, None]


# ---------------- drawing ----------------

# Land that is not New York City, rough on purpose and drawn faintly.
# The city shoreline itself is real, from shore.json.
NEIGHBOUR_LAND = [
    # New Jersey and the Hudson's west bank, then up and across the top
    [[-15000, -26000], [-7600, -26000], [-7200, -15000], [-8200, -11500],
     [-7600, -9500], [-8600, -7600], [-8300, -5200], [-7200, -3000],
     [-6500, -600], [-5600, 1800], [-4600, 4200], [-3400, 7000],
     [-2600, 10000], [-1800, 13500], [-900, 17000], [-200, 21000],
     [4000, 21000], [9000, 20500], [14000, 20000], [18500, 18500],
     [21500, 16000], [21500, 21000], [-15000, 21000]],
    # Nassau, east of Queens
    [[14200, 9000], [15600, 7600], [17600, 6500], [20000, 5600],
     [21500, 5200], [21500, -6000], [19500, -7600], [17600, -9000],
     [16800, -12000], [16000, -9000], [15000, -4000], [14300, 1000],
     [14000, 5000]],
]


def draw_land(draw, transform, parks=True):
    for poly in NEIGHBOUR_LAND:
        draw.polygon([tuple(p) for p in transform(densify(poly + [poly[0]]))],
                     fill=ELSEWHERE)
    for name, polys in SHORE.items():
        if name == "Parks":
            continue
        for poly in polys:
            draw.polygon([tuple(p) for p in transform(densify(poly + [poly[0]], 400))],
                         fill=LAND)
    if parks:
        for poly in SHORE["Parks"]:
            pts = transform(densify(poly + [poly[0]], 400))
            if np.ptp(pts[:, 0]) > 4 and np.ptp(pts[:, 1]) > 4:
                draw.polygon([tuple(p) for p in pts], fill=PARK)


class Canvas:
    """An image plus a record of where lines and words already are."""

    def __init__(self, size, background=WATER):
        self.image = Image.new("RGB", size, background)
        self.draw = ImageDraw.Draw(self.image)
        self.lines = np.zeros((size[1], size[0]), bool)
        self.taken = np.zeros((size[1], size[0]), bool)
        self._mask = Image.new("L", size, 0)
        self._mdraw = ImageDraw.Draw(self._mask)

    def note_line(self, points, width):
        self._mdraw.line([tuple(p) for p in points], fill=255,
                         width=int(width), joint="curve")

    def finish_lines(self):
        self.lines = np.asarray(self._mask) > 0

    def reserve(self, box, pad=3):
        x0, y0, x1, y1 = [int(v) for v in box]
        self.taken[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = True

    def cost(self, box):
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        h, w = self.taken.shape
        if x0 < 4 or y0 < 4 or x1 > w - 4 or y1 > h - 4:
            return None
        if self.taken[y0:y1, x0:x1].any():
            return None
        return float(self.lines[y0:y1, x0:x1].mean())


def draw_lines(canvas, transform, included, width, gap):
    drawn = []
    for service in ORDER:
        if service not in included:
            continue
        for nodes in PATHS[service]:
            drawn.append((service, offset_path(nodes, service, included,
                                               transform, gap)))
    # A pale casing under everything first. Done line by line, it would
    # eat into the train running next to it.
    for _, pts in drawn:
        canvas.draw.line([tuple(p) for p in pts], fill=(252, 250, 244),
                         width=width + 3, joint="curve")
    for service, pts in drawn:
        color = hexrgb(SERVICES[service]["color"])
        canvas.draw.line([tuple(p) for p in pts], fill=color,
                         width=width, joint="curve")
        for p in (pts[0], pts[-1]):
            r = width / 2
            canvas.draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r],
                                fill=color)
        canvas.note_line(pts, width + 5)
    canvas.finish_lines()
    return drawn


def station_point(transform, station):
    return transform([[p["x"], p["y"]] for p in station["parts"]])


def draw_stations(canvas, transform, stations, radius=6.0, transfers=True):
    outside = [t for t in DATA["transfers"] if not t["inside"]]
    inside = {}
    for t in DATA["transfers"]:
        if t["inside"]:
            inside.setdefault(t["from_station"], []).append(t)
    # The two walks out on the street, dashed so nobody reads them as
    # a passageway.
    given = {s["id"] for s in stations}
    for t in outside:
        if t["from_station"] not in given or t["to_station"] not in given:
            continue
        a = transform([[PART[t["from_stop"]][1]["x"], PART[t["from_stop"]][1]["y"]]])[0]
        b = transform([[PART[t["to_stop"]][1]["x"], PART[t["to_stop"]][1]["y"]]])[0]
        n = max(2, int(np.hypot(*(b - a)) // 14))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 0.55) / n
            canvas.draw.line([tuple(p), tuple(q)], fill=(70, 74, 80), width=3)
    for s in stations:
        pts = station_point(transform, s)
        links = inside.get(s["id"], []) if transfers else []
        if links and len(pts) > 1:
            index = {p["stop_id"]: i for i, p in enumerate(s["parts"])}
            options = sorted(
                ((float(np.hypot(*(pts[index[t["from_stop"]]] -
                                   pts[index[t["to_stop"]]]))),
                  index[t["from_stop"]], index[t["to_stop"]])
                 for t in links
                 if t["from_stop"] in index and t["to_stop"] in index))
            joined, pairs = {0}, []
            while len(joined) < len(pts):
                step = next((o for o in options
                             if (o[1] in joined) != (o[2] in joined)), None)
                if step is None:
                    break
                pairs.append((pts[step[1]], pts[step[2]]))
                joined |= {step[1], step[2]}
            # A white bar with a dark edge joins the platforms you can
            # walk between without going outside. Only the shortest
            # links are drawn, or Times Sq becomes a white blob.
            for width, color in ((radius * 2 + 4, INK), (radius * 1.5, (255, 255, 255))):
                for a, b in pairs:
                    canvas.draw.line([tuple(a), tuple(b)], fill=color,
                                     width=int(width))
                    for p in (a, b):
                        r = radius + (2 if color == INK else 0)
                        canvas.draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r],
                                            fill=color)
        else:
            for p in pts:
                r = radius if len(s["routes"]) >= 3 else radius * 0.78
                canvas.draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r],
                                    fill=(255, 255, 255), outline=INK, width=2)


def wrap(text, limit=24):
    if len(text) <= limit:
        return text
    for mark in (" / ", "-"):
        if mark in text:
            a, _, b = text.partition(mark)
            if 5 < len(a) and len(b) > 3:
                return a + (" /" if mark == " / " else "-") + "\n" + b
    words, lines, now = text.split(), [], ""
    for word in words:
        if now and len(now) + len(word) + 1 > limit:
            lines.append(now)
            now = word
        else:
            now = (now + " " + word).strip()
    return "\n".join(lines + [now])


def place(canvas, anchor, size, reach=(14, 24, 38, 58, 84)):
    """Best spot for a box near a station: no other words, fewest lines."""
    w, h = size
    best = None
    for r in reach:
        for angle in (0, 180, -45, 45, -135, 135, -90, 90, -20, 20, -160, 160,
                      -70, 70, -110, 110):
            a = math.radians(angle)
            cx = anchor[0] + math.cos(a) * (r + w / 2 * abs(math.cos(a)) ** 0.7)
            cy = anchor[1] + math.sin(a) * (r * 0.8 + h / 2)
            box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            cost = canvas.cost(box)
            if cost is None:
                continue
            score = cost * 320 + r * 2.2 + (0 if angle in (0, 180) else 6)
            if best is None or score < best[0]:
                best = (score, box, cost)
        if best and best[2] < 0.012:
            break
    return best


def draw_badge(canvas, at, service, height=30):
    text = SERVICES[service]["label"].strip("<>")
    rush = service in RUSH
    f = font(int(height * 0.62), bold=True)
    box = canvas.draw.textbbox((0, 0), text, font=f)
    w = max(height, box[2] - box[0] + 14)
    x, y = at
    color = hexrgb(SERVICES[service]["color"])
    if rush:  # rush hour trains get a squared-off diamond, our own mark
        canvas.draw.polygon([(x + w / 2, y), (x + w + 6, y + height / 2),
                             (x + w / 2, y + height), (x - 6, y + height / 2)],
                            fill=color)
    else:
        canvas.draw.rounded_rectangle([x, y, x + w, y + height], 7, fill=color)
    canvas.draw.text((x + w / 2, y + height / 2 - 1), text, font=f,
                     fill=hexrgb(SERVICES[service]["text_color"]), anchor="mm")
    return w


def badge_row(canvas, anchor, services, height=30, reach=(16, 30, 48, 72, 104)):
    widths = []
    for s in services:
        f = font(int(height * 0.62), bold=True)
        box = canvas.draw.textbbox((0, 0), SERVICES[s]["label"].strip("<>"), font=f)
        widths.append(max(height, box[2] - box[0] + 14) + (12 if s in RUSH else 0))
    total = sum(widths) + 5 * (len(services) - 1)
    found = place(canvas, anchor, (total, height), reach=reach)
    if not found:
        return False
    _, box, _ = found
    x = box[0]
    for s, w in zip(services, widths):
        draw_badge(canvas, (x + (6 if s in RUSH else 0), box[1]), s, height)
        x += w + 5
    canvas.reserve(box, 4)
    return True


def draw_names(canvas, transform, stations, size=18, must=(), limit=0.10,
               bold_ids=()):
    placed = 0
    for s in stations:
        pts = station_point(transform, s)
        anchor = pts.mean(axis=0)
        text = wrap(SHORT.get(s["id"], s["name"]))
        bold = s["id"] in bold_ids or len(s["parts"]) > 1
        f = font(size + 2 if bold else size, bold=bold)
        box = canvas.draw.multiline_textbbox((0, 0), text, font=f, spacing=1)
        w, h = box[2] - box[0] + 6, box[3] - box[1] + 4
        found = place(canvas, anchor, (w, h),
                      reach=(13, 20, 30, 44, 62, 86) if s["id"] in must
                      else (12, 19, 28, 40))
        if not found and s["id"] in must:
            raise SystemExit(f"nowhere to put the required name {s['name']}")
        if not found or (found[2] > limit and s["id"] not in must):
            continue
        _, spot, _ = found
        canvas.draw.multiline_text((spot[0] + 3 - box[0], spot[1] + 2 - box[1]),
                                   text, font=f, fill=INK, spacing=1,
                                   stroke_width=3, stroke_fill=(250, 247, 238))
        canvas.reserve(spot, 2)
        placed += 1
    return placed


def faint_words(canvas, at, text, size=34, angle=0, color=(150, 152, 145),
                spacing=6):
    f = font(size, bold=True)
    spread = (" " * 1).join(text) if spacing else text
    layer = Image.new("RGBA", (900, 120), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((450, 60), spread, font=f, fill=color + (255,),
                               anchor="mm")
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas.image.paste(layer, (int(at[0] - layer.width / 2),
                               int(at[1] - layer.height / 2)), layer)


def terminals(included):
    """Where each train ends, for the badges. Short turns do not count."""
    ends = {}
    for s in ORDER:
        if s not in included or s in ("GS",):
            continue
        d = SERVICES[s]["directions"][0]
        stops = [d["stops"][0], d["stops"][-1]]
        for v in d["variants"]:
            for e in (v["stops"][0], v["stops"][-1]):
                if e not in d["stops"]:
                    stops.append(e)
        for e in stops:
            ends.setdefault(PART[e][0]["id"], [])
            if s not in ends[PART[e][0]["id"]]:
                ends[PART[e][0]["id"]].append(s)
    return ends


def render_inset(size, domain, included, width=6, gap=7.5, names=True,
                 name_size=17, badges=True, must=(), park=True, only=None, named=None):
    canvas = Canvas(size)
    T = flat_transform((0, 0, size[0], size[1]), domain)
    draw_land(canvas.draw, T, parks=park)
    lo_x, hi_x, lo_y, hi_y = domain
    inside = [s for s in STATIONS
              if lo_x - 300 < s["x"] < hi_x + 300 and lo_y - 300 < s["y"] < hi_y + 300
              and (only is None or s["id"] in only)]
    draw_lines(canvas, T, included, width, gap)
    draw_stations(canvas, T, inside, radius=6)
    if names:
        ranked = sorted([s for s in inside if named is None or s["id"] in named],
                        key=lambda s: (s["id"] not in must,
                                               -len(s["parts"]), -len(s["routes"])))
        draw_names(canvas, T, ranked, size=name_size, must=set(must), limit=0.16)
    if badges:
        for sid, services in terminals(included).items():
            s = BY_ID[sid]
            if s in inside:
                badge_row(canvas, station_point(T, s).mean(axis=0), services, 27)
    return canvas.image


def paste_inset(canvas, image, at, title, note=""):
    x, y = at
    canvas.draw.rectangle([x - 2, y - 2, x + image.width + 2, y + image.height + 2],
                          fill=(255, 255, 255), outline=(90, 94, 100), width=2)
    canvas.image.paste(image, (x, y))
    canvas.draw.rectangle([x, y, x + image.width - 1, y + image.height - 1],
                          outline=(90, 94, 100), width=2)
    f = font(25, bold=True)
    box = canvas.draw.textbbox((0, 0), title, font=f)
    canvas.draw.rectangle([x, y, x + box[2] + 26, y + 42], fill=(28, 30, 34))
    canvas.draw.text((x + 13, y + 21), title, font=f, fill=(255, 255, 255), anchor="lm")
    if note:
        canvas.draw.text((x + 4, y + image.height + 10), note, font=font(17),
                         fill=(70, 74, 80))
    canvas.reserve((x - 4, y - 4, x + image.width + 4, y + image.height + 34), 0)


def main_map():
    canvas = Canvas((2400, 3000))
    T = city_transform((0, 0, 2400, 3000))
    draw_land(canvas.draw, T)
    included = set(ORDER) - {"SI"}
    city = [s for s in STATIONS if s["borough"] != "Staten Island"]

    # Borough and water names go under the lines, faint enough to ignore.
    at = lambda x, y: T([[x, y]])[0]
    faint_words(canvas, at(10500, -2500), "QUEENS", 40)
    faint_words(canvas, at(3500, -13500), "BROOKLYN", 40)
    faint_words(canvas, at(14500, 16500), "THE BRONX", 30)
    faint_words(canvas, at(-5200, 2500), "HUDSON RIVER", 20, angle=72,
                color=(126, 155, 170))
    faint_words(canvas, at(11500, -15500), "JAMAICA BAY", 20,
                color=(126, 155, 170))
    faint_words(canvas, at(12000, 12500), "LONG ISLAND SOUND", 18,
                color=(126, 155, 170))
    faint_words(canvas, at(-3500, -17500), "THE NARROWS", 17, angle=55,
                color=(126, 155, 170))

    draw_lines(canvas, T, included, width=6, gap=8)
    draw_stations(canvas, T, city, radius=6)

    # Title block in the empty northwest, over New Jersey.
    canvas.draw.rectangle([0, 0, 760, 205], fill=(24, 26, 31))
    canvas.draw.text((44, 38), "New York City", font=font(58, bold=True),
                     fill=(255, 255, 255))
    canvas.draw.text((44, 100), "Subway", font=font(58, bold=True),
                     fill=(255, 255, 255))
    canvas.draw.text((46, 168), "Weekday service  ·  not to scale",
                     font=font(21), fill=(190, 196, 204))
    canvas.reserve((0, 0, 770, 215), 0)

    # Downtown cannot carry its names at city size, so it gets its own
    # true-scale inset. This is the part riders change trains in.
    downtown = render_inset(
        (660, 820), (-6100, -1400, -6000, -100), included, width=6, gap=8,
        name_size=18, must=[628, 624, 622, 623, 635, 602, 601, 618, 167, 619])
    paste_inset(canvas, downtown, (36, 240), "Lower Manhattan")

    # Staten Island stays apart, because it is apart. The ferry is the
    # only way there and the inset says so.
    si = [s for s in STATIONS if s["borough"] == "Staten Island"]
    xs = [s["x"] for s in si]
    ys = [s["y"] for s in si]
    island = render_inset((800, 300), (min(xs) - 2500, max(xs) + 3500,
                                        min(ys) - 2500, max(ys) + 2500),
                          {"SI"}, width=6, gap=8, name_size=15, badges=False,
                          must=[s["id"] for s in si], only={s["id"] for s in si})
    paste_inset(canvas, island, (1010, 2640), "Staten Island Railway",
                "No subway connection. St George is reached by ferry.")

    big = [s for s in city if len(s["parts"]) > 1 or len(s["routes"]) >= 4]
    ends = [BY_ID[i] for i in terminals(included)]
    must = {s["id"] for s in big + ends}
    ranked = sorted(city, key=lambda s: (s["id"] not in must, -len(s["parts"]),
                                         -len(s["routes"]), s["name"]))
    placed = draw_names(canvas, T, ranked, size=18, must=must, limit=0.09)
    for sid, services in terminals(included).items():
        s = BY_ID[sid]
        badge_row(canvas, station_point(T, s).mean(axis=0), services, 30)

    # The legend sits over northeast Queens, where no train goes.
    lx, ly = 1840, 660
    canvas.draw.rounded_rectangle([lx, ly, lx + 520, ly + 438], 10,
                                  fill=(252, 250, 244), outline=(170, 174, 178),
                                  width=2)
    canvas.reserve((lx - 6, ly - 6, lx + 526, ly + 444), 0)
    canvas.draw.text((lx + 28, ly + 24), "How to read it",
                     font=font(27, bold=True), fill=INK)
    rows = [
        ("station", "Station"),
        ("transfer", "Change trains here, inside"),
        ("walk", "Walk out on the street"),
        ("rush", "Rush hour train"),
        ("shuttle", "Shuttle"),
    ]
    y = ly + 86
    for kind, word in rows:
        cx = lx + 58
        if kind == "station":
            canvas.draw.line([cx - 30, y + 12, cx + 30, y + 12],
                             fill=(0, 98, 207), width=6)
            canvas.draw.ellipse([cx - 6, y + 6, cx + 6, y + 18],
                                fill=(255, 255, 255), outline=INK, width=2)
        elif kind == "transfer":
            canvas.draw.line([cx - 18, y + 12, cx + 18, y + 12],
                             fill=INK, width=17)
            canvas.draw.line([cx - 18, y + 12, cx + 18, y + 12],
                             fill=(255, 255, 255), width=10)
            for ex in (cx - 18, cx + 18):
                canvas.draw.ellipse([ex - 8, y + 4, ex + 8, y + 20],
                                    fill=(255, 255, 255), outline=INK, width=2)
        elif kind == "walk":
            for i in range(4):
                canvas.draw.line([cx - 30 + i * 17, y + 12,
                                  cx - 21 + i * 17, y + 12],
                                 fill=(70, 74, 80), width=3)
        elif kind == "rush":
            draw_badge(canvas, (cx - 13, y - 3), "7X", 30)
        else:
            draw_badge(canvas, (cx - 15, y - 3), "GS", 30)
        canvas.draw.text((lx + 118, y + 12), word, font=font(20), fill=INK,
                         anchor="lm")
        y += 42
    canvas.draw.multiline_text(
        (lx + 28, y + 8),
        "Only two walks go outside:\n"
        "Lexington Av/63 St to 59 St, and\n"
        "Junius St to Livonia Av. A few rush\n"
        "hour trains run past the ends shown.",
        font=font(19), fill=(80, 84, 90), spacing=5)
    canvas.image.save(os.path.join(HERE, "map.png"))
    print("map.png, %d names placed" % placed)


def wall_poster():
    canvas = Canvas((2048, 2048))
    canvas.draw.rectangle([0, 0, 2048, 2048], fill=(24, 26, 31))
    panel = 430
    inner = Canvas((2048 - panel, 2048))
    T = city_transform((0, 10, 2048 - panel, 2038))
    draw_land(inner.draw, T)
    included = set(ORDER) - RUSH - {"SI"}
    city = [s for s in STATIONS if s["borough"] != "Staten Island"]
    at = lambda x, y: T([[x, y]])[0]
    faint_words(inner, at(9000, 2500), "QUEENS", 34)
    faint_words(inner, at(3500, -13500), "BROOKLYN", 34)
    faint_words(inner, at(14500, 16500), "THE BRONX", 26)
    faint_words(inner, at(-5200, 2500), "HUDSON RIVER", 16, angle=72,
                color=(126, 155, 170))
    draw_lines(inner, T, included, width=8, gap=10)
    draw_stations(inner, T, city, radius=7)
    named = [BY_ID[i] for i in WALL_NAMES]
    placed = draw_names(inner, T, named, size=25, must=set(WALL_NAMES),
                        limit=1.0, bold_ids=set(WALL_NAMES))
    for sid, services in terminals(included).items():
        badge_row(inner, station_point(T, BY_ID[sid]).mean(axis=0), services, 36)
    canvas.image.paste(inner.image, (0, 0))

    x = 2048 - panel + 44
    canvas.draw.text((x, 56), "New York", font=font(58, bold=True),
                     fill=(255, 255, 255))
    canvas.draw.text((x, 118), "City Subway", font=font(58, bold=True),
                     fill=(255, 255, 255))
    canvas.draw.text((x + 2, 196), "Weekday service", font=font(24),
                     fill=(180, 186, 194))
    canvas.draw.text((x + 2, 228), "Not to scale", font=font(24),
                     fill=(180, 186, 194))
    y = 310
    rows = [["1", "2", "3"], ["4", "5", "6"], ["7"], ["A", "C", "E"],
            ["B", "D", "F", "M"], ["G"], ["J"], ["L"],
            ["N", "Q", "R", "W"], ["GS", "FS", "H"]]
    words = ["Broadway and 7 Av", "Lexington Av", "Flushing", "8 Av",
             "6 Av", "Crosstown", "Nassau St", "14 St and Canarsie",
             "Broadway", "Shuttles"]
    for services, word in zip(rows, words):
        bx = x
        for s in services:
            bx += draw_badge(canvas, (bx, y), s, 42) + 7
        canvas.draw.text((x + 2, y + 52), word, font=font(23),
                         fill=(205, 210, 218))
        y += 112
    canvas.draw.multiline_text(
        (x + 2, y + 12),
        "Rush hour express trains\nare not shown.",
        font=font(23), fill=(170, 176, 184), spacing=6)
    si = [s for s in STATIONS if s["borough"] == "Staten Island"]
    xs = [s["x"] for s in si]
    ys = [s["y"] for s in si]
    island = render_inset((340, 252), (min(xs) - 1800, max(xs) + 2600,
                                        min(ys) - 1800, max(ys) + 1800),
                          {"SI"}, width=5, gap=8, name_size=17, badges=False,
                          must=[501, 522], only={s["id"] for s in si}, named={501, 522})
    by = y + 108
    canvas.draw.text((x + 2, by - 8), "Staten Island Railway",
                     font=font(25, bold=True), fill=(255, 255, 255))
    canvas.image.paste(island, (x, by + 34))
    canvas.draw.rectangle([x, by + 34, x + 339, by + 285],
                          outline=(90, 94, 100), width=2)
    canvas.draw.multiline_text(
        (x + 2, by + 300),
        "It does not connect to the\nsubway. Take the ferry.",
        font=font(23), fill=(170, 176, 184), spacing=6)
    canvas.image.save(os.path.join(HERE, "wall.png"))
    print("wall.png, %d names placed" % placed)


if __name__ == "__main__":
    main_map()
    wall_poster()

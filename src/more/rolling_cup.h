#pragma once
// A coffee cup that rolls the length of the aisle when the train brakes, and back when it starts.
namespace rollingcup {
struct CarAt {
  size_t train = 0;
  int car = 0;
  const Berth *berth = nullptr;
  const Car *kind = nullptr;
  const Train::Visit *visit = nullptr;
  Stand now, stopped;
  Spot shift{0, 0};
  uint32_t dice = 0, visit_dice = 0;
};
// Every car in sight, where it is at this moment in its own visit.
template <class F> void each_car(Game &g, const View &v, const Zones &seen, F fn) {
  if (!g.riding()) return;
  for (size_t t = 0; t < g.floor->trains.size(); t++) {
    const Berth &b = g.floor->trains[t];
    const Train::Visit *visit = g.trip.trains[t].visit(g.trip.clock);
    if (!visit || std::fabs(g.gone[t]) > 400 || !seen[static_cast<size_t>(b.zone)] || g.crowd.doors.showing[t] < 0) continue;
    const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    const uint32_t visit_dice = Crowd::scramble(g.options.seed.number() * 104729 + static_cast<uint32_t>(t * 64 + static_cast<size_t>(visit - g.trip.trains[t].visits.data())));
    for (int k = 0; k < b.cars; k++) {
      const Stand now = b.car_at(k, car, g.gone[t]);
      const Spot middle = now.at.at(0, car.pitch / 2);
      if (std::hypot(middle.x + shift.x - v.cam.position.x, middle.z + shift.z - v.cam.position.z) > 90) continue;
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 80996), visit_dice});
    }
  }
}
// A piece in a car: right across it, ahead along it from the back, up off its floor.
void put(Game &g, const std::string &name, const CarAt &c, float right, float ahead, float up = 0, float turn = 0, raylib::Vector3 dye = {1, 1, 1}) {
  const Spot p = c.now.at.at(right, ahead), stopped = c.stopped.at.at(right, ahead);
  Placed q{p.x + c.shift.x, c.now.y + c.now.tilt * ahead + up, p.z + c.shift.z, c.now.at.turn + turn};
  q.sx = p.x + c.shift.x - stopped.x, q.sz = p.z + c.shift.z - stopped.z, q.floor = c.now.y + c.now.tilt * ahead;
  q.r = dye.x, q.g = dye.y, q.b = dye.z, q.own = static_cast<float>(c.berth->zone + 1), q.lean_x = -std::sin(c.now.at.turn) * c.now.tilt, q.lean_z = -std::cos(c.now.at.turn) * c.now.tilt;
  Piece &piece = g.station->rooms.piece(name);
  piece.reach = std::max(piece.reach, 26.f), piece.placed.push_back(q);
}
void clear(Game &g, std::initializer_list<std::string> names) { for (const std::string &n : names) g.station->rooms.piece(n).placed.clear(); }
// How fast this train is going along its cars, and how hard it is braking or starting. Positive is toward the front of the cars.
float speed(Game &g, const CarAt &c) {
  const Train &train = g.trip.trains[c.train];
  const float a = train.along(g.trip.clock), b = train.along(g.trip.clock - .1f);
  return a > 1e5f || b > 1e5f ? 0.f : (a - b) / .1f * c.berth->drives;
}

// The same dice the sitters use, so a thing on a seat never lands under somebody.
bool taken(const CarAt &c, size_t chair) {
  return Crowd::share(Crowd::scramble(c.visit_dice + static_cast<uint32_t>(c.car) * 512 + static_cast<uint32_t>(chair)), 0) < .85f;
}

// How far the cup has rolled from where it started: forward as the train brakes, back as it starts.
inline float rolled(Game &g, const CarAt &c) {
  auto go = [](float x, float distance) {
    if (x <= 0) return 0.f;
    const float hit = 2.6f;
    if (x < hit) { const float t = x / hit; return distance * t * t * (2 - t) * .96f; }
    const float t = x - hit;
    return distance * (.96f + .04f * (1 - std::exp(-t * 3)) - .05f * std::exp(-t * 2.2f) * std::sin(t * 7));
  };
  const float braking = go(g.trip.clock - (c.visit->due - 6.4f), 2.35f);
  const float starting = go(g.trip.clock - (c.visit->leaves + .4f), 2.0f);
  return (braking - starting) * c.berth->drives;
}

}  // namespace rollingcup

static Idea rolling_cup({.name = "rolling_cup",
                         .about = "A coffee cup rolls when the train brakes",
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           for (int i = 0; i < 12; i++) g.station->rooms.piece(std::format("rolling_cup_{}", i)).placed.clear();
                           rollingcup::each_car(g, v, seen, [&](const rollingcup::CarAt &c) {
                             if (Crowd::share(c.dice, 61) > .42f) return;
                             const float distance = rollingcup::rolled(g, c);
                             const float home = c.kind->doors[1] - c.berth->drives * 1.5f + (Crowd::share(c.dice, 62) - .5f);
                             const int pose = static_cast<int>(std::floor(std::fabs(distance) / .045f / 6.2831853f * 12)) % 12;
                             rollingcup::put(g, std::format("rolling_cup_{}", pose), c, (Crowd::share(c.dice, 63) - .5f) * .55f + distance * .05f, home + distance, .002f, (Crowd::share(c.dice, 64) - .5f) * .25f);
                           });
                         },
                         .sound = [](Game &g, Sounds &s, float dt) {
                           const int t = g.inside();
                           if (t < 0 || !g.riding()) return;
                           const Train::Visit *v = g.trip.trains[static_cast<size_t>(t)].visit(g.trip.clock);
                           if (!v) return;
                           for (const float when : {v->due - 5.7f, v->leaves + .4f})
                             if (g.trip.clock >= when && g.trip.clock - dt < when) s.once("rolling_cup", .32f);
                         }});

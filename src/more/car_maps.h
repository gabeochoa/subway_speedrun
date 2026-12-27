#pragma once
// Maps, a poem and notices in frames beside the doors of the newer cars.
namespace carmaps {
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
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 60220), visit_dice});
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

}  // namespace carmaps

static Idea car_maps({.name = "car_maps",
                      .about = "Maps and poem cards beside the doors",
                      .things = [](Game &g, const View &v, const Zones &seen) {
                        for (int i = 0; i < 4; i++) g.station->rooms.piece(std::format("car_maps_{}", i)).placed.clear();
                        carmaps::each_car(g, v, seen, [&](const carmaps::CarAt &c) {
                          if (c.kind->name == "r68" || c.kind->name.starts_with("r62")) return;  // the older car has its own frames and windows
                          const float inn = c.kind->half - .09f;
                          // The blank panel before each window, alternating what it holds.
                          for (size_t i = 0; i + 1 < c.kind->doors.size(); i++) {
                            const float at = c.kind->doors[i + 1] - 1.05f;
                            const int first = static_cast<int>(Crowd::share(c.dice, 43) * 4);
                            carmaps::put(g, std::format("car_maps_{}", (first + static_cast<int>(i) * 2) % 4), c, inn, at, .92f, -PI_F / 2);
                            if (i + 2 < c.kind->doors.size()) carmaps::put(g, std::format("car_maps_{}", (first + static_cast<int>(i) * 2 + 1) % 4), c, -inn, at, .92f, PI_F / 2);
                          }
                        });
                      }});

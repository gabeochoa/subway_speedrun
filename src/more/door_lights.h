#pragma once
// The red lamp over every open doorway. It blinks while the chime sounds, so a train tells you it's going.
namespace doorlamps {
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
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 12454), visit_dice});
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

}  // namespace doorlamps

static Idea door_lights({.name = "door_lights",
                         .about = "Red lamps over the open doors",
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           doorlamps::each_car(g, v, seen, [&](const doorlamps::CarAt &c) {
                             const float now = g.trip.clock;
                             if (now < c.visit->due + .3f || now > c.visit->leaves - .6f) return;
                             const bool closing = now > c.visit->leaves - 4.2f;
                             const float lit = closing && std::fmod(now, .62f) > .34f ? .18f : 1.f;
                             for (const float door : c.kind->doors)
                             for (const float d : {door - .72f, door + .72f})
                               for (const float side : {c.berth->side, -c.berth->side}) {
                                 // Only the platform side opens. The same lamp shows from inside the car, though.
                                 const bool out = side == c.berth->side;
                                 const Spot p = c.now.at.at(c.berth->side * (c.kind->half + (out ? .035f : -.115f)), d);
                                 const raylib::Vector3 at{p.x + c.shift.x, c.now.y + c.now.tilt * d + 1.92f, p.z + c.shift.z};
                                 g.sprites.add(at, .24f, {1.45f * lit, .015f * lit, .01f * lit, .42f * lit, 1}, Sprites::SOFT, .62f);
                                 g.sprites.add(at, .065f, {2.6f * lit, .04f * lit, .03f * lit, 1, 1}, Sprites::DISC, .72f);
                               }
                           });
                         }});

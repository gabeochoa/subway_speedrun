#pragma once
// The cards over the windows, in a different order in every car. The strip maps keep their places.
namespace carcards {
struct CarAt {
  size_t train = 0;
  int car = 0;
  const Berth *berth = nullptr;
  const Car *kind = nullptr;
  const Train::Visit *visit = nullptr;
  Stand now, stopped;
  Spot shift{0, 0};
  uint32_t dice = 0, visit_dice = 0;
  float far = 0;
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
      const float far = std::hypot(middle.x + shift.x - v.cam.position.x, middle.z + shift.z - v.cam.position.z);
      if (far > 50) continue;  // the cards are inside, over the windows, so a car at the far end shows you none of them
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 4366), visit_dice, far});
    }
  }
}
// A piece in a car: right across it, ahead along it from the back, up off its floor.
void put(Piece &piece, const CarAt &c, float right, float ahead, float up = 0, float turn = 0) {
  const Spot p = c.now.at.at(right, ahead), stopped = c.stopped.at.at(right, ahead);
  Placed q{p.x + c.shift.x, c.now.y + c.now.tilt * ahead + up, p.z + c.shift.z, c.now.at.turn + turn};
  q.sx = p.x + c.shift.x - stopped.x, q.sz = p.z + c.shift.z - stopped.z, q.floor = c.now.y + c.now.tilt * ahead;
  q.own = static_cast<float>(c.berth->zone + 1), q.lean_x = -std::sin(c.now.at.turn) * c.now.tilt, q.lean_z = -std::cos(c.now.at.turn) * c.now.tilt;
  piece.placed.push_back(q);
}
// How fast this train is going along its cars, and how hard it is braking or starting. Positive is toward the front of the cars.
float speed(Game &g, const CarAt &c) {
  const Train &train = g.trip.trains[c.train];
  const float a = train.along(g.trip.clock), b = train.along(g.trip.clock - .1f);
  return a > 1e5f || b > 1e5f ? 0.f : (a - b) / .1f * c.berth->drives;
}


// The pieces, found by name once for each station rather than for every car of every frame. The one
// that covers a car really does run its whole length, so it keeps a reach that says so.
struct Pieces { Rooms *rooms = nullptr; Piece *car[3][4]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    const char *kinds[] = {"r160", "r68", "r142"};
    for (int k = 0; k < 3; k++)
      for (int i = 0; i < 4; i++) p.car[k][i] = &p.rooms->piece(std::format("car_cards_{}_{}", kinds[k], i)), p.car[k][i]->reach = 26;
  }
  return p;
}
int kind_of(const CarAt &c) { return c.kind->half > 1.4f && c.kind->name != "r68" ? 0 : c.kind->name == "r68" ? 1 : 2; }
void clear(Pieces &p) {
  for (auto &k : p.car)
    for (Piece *q : k) q->placed.clear();
}

}  // namespace carcards

static Idea car_cards({.name = "car_cards",
                       .about = "Different ads over the windows in every car",
                       .things = [](Game &g, const View &v, const Zones &seen) {
                         carcards::Pieces &p = carcards::pieces(g);
                         carcards::clear(p);
                         carcards::each_car(g, v, seen, [&](const carcards::CarAt &c) {
                           if (c.kind->name == "r211") return;  // its ads are screens
                           const int first = static_cast<int>(Crowd::share(c.visit_dice, 41) * 4);
                           carcards::put(*p.car[carcards::kind_of(c)][(first + c.car) % 4], c, 0, 0);
                         });
                       }});

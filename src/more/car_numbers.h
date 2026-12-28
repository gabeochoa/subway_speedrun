#pragma once
// Every car has its own number, in the range its kind really carries and in order along the train.
namespace carnumbers {
struct CarAt {
  size_t train = 0;
  int car = 0;
  const Berth *berth = nullptr;
  const Car *kind = nullptr;
  const Train::Visit *visit = nullptr;
  Stand now, stopped;
  Spot shift{0, 0};
  uint32_t dice = 0, visit_dice = 0;
  float distance = 0;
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
      const float distance = std::hypot(middle.x + shift.x - v.cam.position.x, middle.z + shift.z - v.cam.position.z);
      if (distance > 90) continue;  // a number plate still reads as one a long way down the platform
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 30563), visit_dice, distance});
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

// The plates and digits, found by name once for each station rather than for every digit of every
// car of every frame. A plate is small, so its reach says so, and the renderer can skip the ones
// behind you. They all used to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *wide, *narrow, *inside, *digit[10], *small[10]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    p.wide = &p.rooms->piece("car_numbers_wide"), p.narrow = &p.rooms->piece("car_numbers_narrow"), p.inside = &p.rooms->piece("car_numbers_inside");
    for (int i = 0; i < 10; i++) p.digit[i] = &p.rooms->piece(std::format("car_numbers_{}", i)), p.small[i] = &p.rooms->piece(std::format("car_numbers_small_{}", i));
    for (Piece *q : {p.wide, p.narrow, p.inside}) q->reach = 2;
    for (int i = 0; i < 10; i++) p.digit[i]->reach = p.small[i]->reach = 2;
  }
  return p;
}

// Four digits on a plate whose middle is here, turned to face the way the plate does.
void numbered(Pieces &p, const CarAt &c, Piece &plate, int number, float right, float ahead, float up, float turn, float spacing, float lift, bool small = false) {
  put(plate, c, right, ahead, up, turn);
  const float out = .010f, co = std::cos(turn), si = std::sin(turn);
  int place = 1000;
  for (int i = 0; i < 4; i++, place /= 10) {
    // In the plate's own frame the digits run along its d, which the turn carries into the car.
    const float along = (static_cast<float>(i) - 1.5f) * spacing;
    put(*(small ? p.small : p.digit)[number / place % 10], c, right + co * out - si * along, ahead + si * out + co * along, up + lift, turn);
  }
}

}  // namespace carnumbers

static Idea car_numbers({.name = "car_numbers",
                         .about = "A number of its own on every car",
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           carnumbers::Pieces &p = carnumbers::pieces(g);
                           for (Piece *q : {p.wide, p.narrow, p.inside}) q->placed.clear();
                           for (int i = 0; i < 10; i++) p.digit[i]->placed.clear(), p.small[i]->placed.clear();
                           carnumbers::each_car(g, v, seen, [&](const carnumbers::CarAt &c) {
                             const std::string &letter = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])].letter;
                             const auto [lo, hi] = letter == "L" ? std::pair{8101, 8304} : letter == "R" ? std::pair{8658, 9790} : letter == "6" ? std::pair{7211, 7720} : letter == "4" || letter == "5" ? std::pair{7101, 7170} : std::pair{5001, 5190};
                             const int number = lo + static_cast<int>(Crowd::share(c.visit_dice, 73) * static_cast<float>(hi - lo)) / 5 * 5 + c.car;
                             const float length = c.kind->pitch - Berth::BETWEEN;
                             const bool wide = c.kind->name == "r160";
                             const auto [a, b] = wide ? std::pair{.20f, .78f} : c.kind->name == "r68" ? std::pair{1.24f, 1.72f} : std::pair{1.02f, 1.50f};
                             for (float side : {1.f, -1.f})
                               for (float middle : {(a + b) / 2, length - (a + b) / 2})
                                 carnumbers::numbered(p, c, wide ? *p.wide : *p.narrow, number, side * (c.kind->half + .006f), middle, 1.675f, side > 0 ? 0.f : PI_F, wide ? .125f : .105f, .018f);
                             // And over the doors at the ends, where you read it from inside, so only on a car you could be in.
                             if (c.distance > 35) return;
                             carnumbers::numbered(p, c, *p.inside, number, 0, .13f, 2.005f, PI_F / 2, .072f, .012f, true);
                             carnumbers::numbered(p, c, *p.inside, number, 0, length - .13f, 2.005f, -PI_F / 2, .072f, .012f, true);
                           });
                         }});

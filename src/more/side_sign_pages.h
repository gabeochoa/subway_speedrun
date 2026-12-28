#pragma once
// The side sign turns its pages: where it is going, the next stop, and the way it goes.
namespace sidesign {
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
      if (distance > 70) continue;  // the sign you look for down a platform, though not from another one
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 55205), visit_dice, distance});
    }
  }
}
// A piece in a car: right across it, ahead along it from the back, up off its floor.
void put(Piece &piece, const CarAt &c, float right, float ahead, float up = 0, float turn = 0, raylib::Vector3 dye = {1, 1, 1}) {
  const Spot p = c.now.at.at(right, ahead), stopped = c.stopped.at.at(right, ahead);
  Placed q{p.x + c.shift.x, c.now.y + c.now.tilt * ahead + up, p.z + c.shift.z, c.now.at.turn + turn};
  q.sx = p.x + c.shift.x - stopped.x, q.sz = p.z + c.shift.z - stopped.z, q.floor = c.now.y + c.now.tilt * ahead;
  q.r = dye.x, q.g = dye.y, q.b = dye.z, q.own = static_cast<float>(c.berth->zone + 1), q.lean_x = -std::sin(c.now.at.turn) * c.now.tilt, q.lean_z = -std::cos(c.now.at.turn) * c.now.tilt;
  piece.placed.push_back(q);
}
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


// The pages, found by name once for each station rather than for every car of every frame. A sign
// is small, so its reach says so, and the renderer can skip the ones behind you. They all used
// to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *page[24] = {}; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    for (Piece *&q : p.page) q = nullptr;
    for (int i : {0, 1, 2, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21}) p.page[i] = &p.rooms->piece(std::format("side_sign_pages_{}", i)), p.page[i]->reach = 3;
  }
  return p;
}
Piece &page(Pieces &p, int i) {  // another station may have a row this one does not
  if (!p.page[i]) return *p.page[17]; if (false) p.page[i]->reach = 3;
  return *p.page[i];
}
void clear(Pieces &p) {
  for (Piece *q : p.page)
    if (q) q->placed.clear();
}

}  // namespace sidesign

static Idea side_sign_pages({.name = "side_sign_pages",
                             .about = "The side sign changes pages",
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               sidesign::Pieces &p = sidesign::pieces(g);
                               sidesign::clear(p);
                               if (g.station->name != "union_sq") return;  // these pages say 14 St; other stations keep the sign their own sheet drew
                               sidesign::each_car(g, v, seen, [&](const sidesign::CarAt &c) {
                                 if (c.kind->name == "r68") return;
                                 const Service &service = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])];
                                 const int via = service.letter == "L" ? 19 : service.letter == "R" ? 20 : 21;
                                 const int stop = g.trip.clock < c.visit->due ? 17 : 18;
                                 const int page = std::array{service.row, service.row, stop, via}[static_cast<size_t>(std::fmod(g.trip.clock + 80.f, 10.f) / 2.5f)];
                                 const auto &doors = c.kind->doors;
                                 for (size_t i = 0; i + 1 < doors.size(); i++) {
                                   if (c.kind->name == "r160" && i == 1) continue;
                                   const float middle = (doors[i] + doors[i + 1]) / 2;
                                   for (float side : {-1.f, 1.f}) sidesign::put(sidesign::page(p, page), c, side * (c.kind->half - .011f), middle, 1.43f, side > 0 ? 0.f : PI_F);
                                 }
                               });
                             }});

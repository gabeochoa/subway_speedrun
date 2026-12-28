#pragma once
// The hanging sign says where the train is going, then where it is, then to stand clear.
namespace nextstop {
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
      if (distance > 45) continue;  // a sign hanging inside a car, which nobody reads from the far end of a train
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 6463), visit_dice, distance});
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


// The pages, found by name once for each station rather than for every car of every frame. A sign
// is small, so its reach says so, and the renderer can skip the ones behind you. They all used
// to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *page[36] = {}; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    for (Piece *&q : p.page) q = nullptr;
    for (int i : {0, 1, 2, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32}) p.page[i] = &p.rooms->piece(std::format("next_stop_screen_{}", i)), p.page[i]->reach = 2;
  }
  return p;
}
Piece &page(Pieces &p, int i) {  // another station may have a row this one does not
  if (!p.page[i]) return *p.page[18]; if (false) p.page[i]->reach = 2;
  return *p.page[i];
}
void clear(Pieces &p) {
  for (Piece *q : p.page)
    if (q) q->placed.clear();
}

}  // namespace nextstop

static Idea next_stop_screen({.name = "next_stop_screen",
                              .about = "The hanging sign changes as the train comes in",
                              .things = [](Game &g, const View &v, const Zones &seen) {
                                nextstop::Pieces &p = nextstop::pieces(g);
                                nextstop::clear(p);
                                nextstop::each_car(g, v, seen, [&](const nextstop::CarAt &c) {
                                  const Service &service = c.berth->services[static_cast<size_t>(g.crowd.doors.showing[c.train])];
                                  const std::string &kind = g.floor->cars[static_cast<size_t>(service.car >= 0 ? service.car : c.berth->car)].name;
                                  if (kind == "r68" || kind == "r46" || kind.starts_with("r62")) return;  // the old cars have a roll sign and a conductor, even on a track they share
                                  const bool times = g.station->name == "times_sq";
                                  if (!times && g.station->name != "union_sq") return;  // a station with no pages of its own keeps its painted sign
                                  // Where this train is going, what this stop is, and what you can change to, true at this station for this line.
                                  const int going = !times ? service.row : service.letter == "2" ? (service.bound == "Downtown" ? 24 : 25) : service.letter == "7" ? (service.ring == "diamond" ? 28 : service.bound == "Queens" ? 26 : 27) : service.bound == "Downtown" ? 2 : 6;
                                  const int here = times ? 29 : 18;
                                  const int transfer = times ? (service.letter == "7" ? 30 : service.letter == "2" ? 31 : 32) : service.letter == "L" ? 21 : service.letter == "R" ? 22 : 23;
                                  const float t = g.trip.clock;
                                  int page = going;
                                  if (t < c.visit->due) page = std::array{going, 17, here}[static_cast<size_t>(std::fmod(t - c.visit->due + 66.f, 6.6f) / 2.2f)];
                                  else if (t < c.visit->leaves - 4.2f) page = std::array{19, here, transfer}[static_cast<size_t>(std::fmod(t - c.visit->due, 6.6f) / 2.2f)];
                                  else if (t < c.visit->leaves + 1.5f) page = 20;
                                  for (float at : {c.kind->doors.front() + 1.25f, c.kind->doors.back() - 1.25f}) nextstop::put(nextstop::page(p, page), c, 0, at, 2.018f);
                                });
                              }});

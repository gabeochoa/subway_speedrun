#pragma once
// What sitting people had with them, on the floor between their feet.
namespace bagsfeet {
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
      if (distance > 35) continue;  // a bag on the floor of a car, seen through a window or not at all
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + 64069), visit_dice, distance});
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


// The bags themselves, found by name once for each station. They belong to the walkers too, so
// nothing here touches their reach: asking for 26 metres used to draw every backpack in the
// station, including the ones well behind you.
struct Pieces { Rooms *rooms = nullptr; Piece *bag[5]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    const char *names[] = {"backpack", "tote", "thank_you", "paper_bag", "messenger"};
    for (int i = 0; i < 5; i++) p.bag[i] = &p.rooms->piece(names[i]);
  }
  return p;
}

}  // namespace bagsfeet

static Idea bags_at_feet({.name = "bags_at_feet",
                          .about = "Bags on the floor between sitting people's feet",
                          .things = [](Game &g, const View &v, const Zones &seen) {
                            // hand_out_bags has just cleared these and given the walkers theirs, so these go on the same lists.
                            struct Kind { float up, share; };
                            static constexpr Kind KINDS[] = {{.315f, .16f}, {.555f, .07f}, {.475f, .05f}, {.465f, .04f}, {.565f, .05f}};
                            static constexpr raylib::Vector3 DYES[] = {{.055f, .055f, .06f}, {.05f, .06f, .10f}, {.10f, .105f, .11f}, {.055f, .055f, .06f}, {.16f, .05f, .05f}, {.10f, .12f, .07f}, {.13f, .08f, .045f}, {.30f, .29f, .27f}};
                            bagsfeet::Pieces &p = bagsfeet::pieces(g);
                            bagsfeet::each_car(g, v, seen, [&](const bagsfeet::CarAt &c) {
                              for (size_t i = 0; i < c.kind->chairs.size(); i++) {
                                if (!bagsfeet::taken(c, i)) continue;
                                const uint32_t dice = Crowd::scramble(c.dice + static_cast<uint32_t>(i) * 131);
                                float pick = Crowd::share(dice, 3);
                                for (int k = 0; k < 5; k++) {
                                  if ((pick -= KINDS[k].share) > 0) continue;
                                  const Chair &chair = c.kind->chairs[i];
                                  const float out = .30f + Crowd::share(dice, 4) * .10f, over = (Crowd::share(dice, 5) - .5f) * .24f;
                                  const float turn = std::atan2(-chair.to_x, chair.to_z) + (Crowd::share(dice, 6) - .5f) * .8f;
                                  bagsfeet::put(*p.bag[k], c, chair.x + chair.to_x * out + chair.to_z * over, chair.z + chair.to_z * out - chair.to_x * over, KINDS[k].up, turn, DYES[Crowd::scramble(dice) % std::size(DYES)]);
                                  break;
                                }
                              }
                            });
                          }});

#pragma once
// Scratches in the window film, on the side windows and the doors.
namespace scratched {
using cars::CarAt;
using cars::put;

// The pieces, found by name once for each station rather than for every car of every frame. The one
// that covers a car really does run its whole length, so it keeps a reach that says so.
struct Pieces { Rooms *rooms = nullptr; Piece *car[3][3], *door[4]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    const char *kinds[] = {"r160", "r68", "r142"};
    for (int k = 0; k < 3; k++)
      for (int i = 0; i < 3; i++) p.car[k][i] = &p.rooms->piece(std::format("scratched_windows_{}_{}", kinds[k], i)), p.car[k][i]->reach = 26;
    for (int i = 0; i < 4; i++) p.door[i] = &p.rooms->piece(std::format("scratched_windows_door_{}", i)), p.door[i]->reach = 2;
  }
  return p;
}
int kind_of(const CarAt &c) { return c.kind->pitch > 20.f ? 1 : c.kind->half > 1.4f ? 0 : 2; }
void clear(Pieces &p) {
  for (auto &k : p.car)
    for (Piece *q : k) q->placed.clear();
  for (Piece *q : p.door) q->placed.clear();
}

}  // namespace scratched

static Idea scratched_windows({.name = "scratched_windows",
                               .about = "Names scratched into the windows", .part = true,
                               .things = [](Game &g, const View &v, const Zones &seen) {
                                 scratched::Pieces &p = scratched::pieces(g);
                                 scratched::clear(p);
                                 cars::each_car(g, v, seen, 40, 36787, [&](const scratched::CarAt &c) {
                                   scratched::put(*p.car[scratched::kind_of(c)][static_cast<int>(Crowd::share(c.dice, 23) * 3)], c, 0, 0);
                                   const float open = g.trip.trains[c.train].doors(g.trip.clock) * .63f;
                                   int door = 0;
                                   for (float d : c.kind->doors)
                                     for (float side : {-1.f, 1.f}) {
                                       const float o = side == c.berth->side ? open : 0.f;
                                       for (float middle : {d - .325f - o, d + .325f + o}) scratched::put(*p.door[static_cast<int>(Crowd::share(c.dice, 40 + door++) * 4)], c, side * (c.kind->half - .045f), middle, 0, side > 0 ? 0.f : PI_F);
                                     }
                                 });
                               }});

#pragma once
// The cards over the windows, in a different order in every car. The strip maps keep their places.
namespace carcards {
using cars::CarAt;
using cars::put;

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
int kind_of(const CarAt &c) { return c.kind->pitch > 20.f ? 1 : c.kind->half > 1.4f ? 0 : 2; }
void clear(Pieces &p) {
  for (auto &k : p.car)
    for (Piece *q : k) q->placed.clear();
}

}  // namespace carcards

static Idea car_cards({.name = "car_cards",
                       .about = "Different ads over the windows in every car", .part = true,
                       .things = [](Game &g, const View &v, const Zones &seen) {
                         carcards::Pieces &p = carcards::pieces(g);
                         carcards::clear(p);
                         cars::each_car(g, v, seen, 50, 4366, [&](const carcards::CarAt &c) {
                           const int first = static_cast<int>(Crowd::share(c.visit_dice, 41) * 4);
                           carcards::put(*p.car[carcards::kind_of(c)][(first + c.car) % 4], c, 0, 0);
                         });
                       }});

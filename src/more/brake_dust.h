#pragma once
// Brake dust low on the sides. The door leaves carry theirs with them as they slide.
namespace brakedust {
using cars::CarAt;
using cars::put;

// The pieces, found by name once for each station rather than for every car of every frame. The one
// that covers a car really does run its whole length, so it keeps a reach that says so.
struct Pieces { Rooms *rooms = nullptr; Piece *car[3][3]; Piece *leaf; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    const char *kinds[] = {"r160", "r68", "r142"};
    for (int k = 0; k < 3; k++)
      for (int i = 0; i < 3; i++) p.car[k][i] = &p.rooms->piece(std::format("brake_dust_{}_{}", kinds[k], i)), p.car[k][i]->reach = 26;
    p.leaf = &p.rooms->piece("brake_dust_leaf"), p.leaf->reach = 2;
  }
  return p;
}
int kind_of(const CarAt &c) { return c.kind->name == "r160" ? 0 : c.kind->name == "r68" ? 1 : 2; }
void clear(Pieces &p) {
  for (auto &k : p.car)
    for (Piece *q : k) q->placed.clear();
  p.leaf->placed.clear();
}

}  // namespace brakedust

static Idea brake_dust({.name = "brake_dust",
                        .about = "Dirt low on the sides of the cars", .part = true,
                        .things = [](Game &g, const View &v, const Zones &seen) {
                          brakedust::Pieces &p = brakedust::pieces(g);
                          brakedust::clear(p);
                          cars::each_car(g, v, seen, 70, 65180, [&](const brakedust::CarAt &c) {
                            brakedust::put(*p.car[brakedust::kind_of(c)][static_cast<int>(Crowd::share(c.dice, 17) * 3)], c, 0, 0);
                            const float open = g.trip.trains[c.train].doors(g.trip.clock) * .63f;
                            for (float d : c.kind->doors)
                              for (float side : {-1.f, 1.f}) {
                                const float o = side == c.berth->side ? open : 0.f;
                                for (float middle : {d - .325f - o, d + .325f + o}) brakedust::put(*p.leaf, c, side * (c.kind->half - .022f), middle, 0, side > 0 ? 0.f : PI_F);
                              }
                          });
                        }});

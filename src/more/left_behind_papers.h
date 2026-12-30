#pragma once
// Papers on the empty seats, never under somebody who sat down.
namespace leftpapers {
using cars::CarAt;
using cars::put;
using cars::taken;

// The papers, found by name once for each station rather than for every seat of every car. A
// newspaper is small, so its reach says so, and the renderer can skip the ones behind you. They
// all used to ask for 26 metres, which is a whole car.
struct Pieces { Rooms *rooms = nullptr; Piece *paper[3]; };
Pieces &pieces(Game &g) {
  static Pieces p;
  if (p.rooms != &g.station->rooms) {
    p.rooms = &g.station->rooms;
    const char *names[] = {"left_behind_papers_tabloid", "left_behind_papers_broad", "left_behind_papers_mag"};
    for (int i = 0; i < 3; i++) p.paper[i] = &p.rooms->piece(names[i]), p.paper[i]->reach = 2;
  }
  return p;
}

}  // namespace leftpapers

static Idea left_behind_papers({.name = "left_behind_papers",
                                .about = "Newspapers left on empty seats", .part = true,
                                .things = [](Game &g, const View &v, const Zones &seen) {
                                  leftpapers::Pieces &p = leftpapers::pieces(g);
                                  for (Piece *q : p.paper) q->placed.clear();
                                  cars::each_car(g, v, seen, 35, 21481, [&](const leftpapers::CarAt &c) {
                                    for (size_t i = 0; i < c.kind->chairs.size(); i++) {
                                      const uint32_t dice = Crowd::scramble(c.dice + static_cast<uint32_t>(i) * 271);
                                      if (leftpapers::taken(c, i) || Crowd::share(dice, 3) > .45f) continue;
                                      const Chair &chair = c.kind->chairs[i];
                                      const float pick = Crowd::share(dice, 4);
                                      const float turn = std::atan2(-chair.to_z, -chair.to_x) + (Crowd::share(dice, 5) - .5f) * .9f;
                                      leftpapers::put(*p.paper[pick < .5f ? 0 : pick < .82f ? 1 : 2], c, chair.x + chair.to_x * .03f, chair.z + chair.to_z * .03f, .455f, turn);
                                    }
                                  });
                                }});

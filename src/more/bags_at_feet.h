#pragma once
// What sitting people had with them, on the floor between their feet.
namespace bagsfeet {
using cars::CarAt;
using cars::put;
using cars::taken;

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
                          .about = "Bags on the floor between sitting people's feet", .part = true,
                          .things = [](Game &g, const View &v, const Zones &seen) {
                            // hand_out_bags has just cleared these and given the walkers theirs, so these go on the same lists.
                            struct Kind { float up, share; };
                            static constexpr Kind KINDS[] = {{.315f, .16f}, {.555f, .07f}, {.475f, .05f}, {.465f, .04f}, {.565f, .05f}};
                            static constexpr raylib::Vector3 DYES[] = {{.055f, .055f, .06f}, {.05f, .06f, .10f}, {.10f, .105f, .11f}, {.055f, .055f, .06f}, {.16f, .05f, .05f}, {.10f, .12f, .07f}, {.13f, .08f, .045f}, {.30f, .29f, .27f}};
                            bagsfeet::Pieces &p = bagsfeet::pieces(g);
                            cars::each_car(g, v, seen, 35, 64069, [&](const bagsfeet::CarAt &c) {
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

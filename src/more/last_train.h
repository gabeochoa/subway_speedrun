#pragma once
// The train you want leaves much sooner than it should. Everything else is the same seed.
static Idea last_train({.name = "last_train",
                        .about = "Your train leaves much sooner",
                        .start = [](Game &g) {
                          g.by_hand = false;
                          const float cut = g.trip.leaves * .38f;
                          g.trip.leaves -= cut;
                          if (g.trip.boards >= 0)
                            for (Train::Visit &v : g.trip.trains[static_cast<size_t>(g.trip.boards)].visits)
                              if (v.service == g.trip.want && v.leaves > 0) { v.leaves -= cut; break; }
                        },
                        .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = std::format("Last train   it goes in {:.0f}s", std::max(0.f, g.trip.next_leaves() - g.trip.clock));
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                        .usual = 0});

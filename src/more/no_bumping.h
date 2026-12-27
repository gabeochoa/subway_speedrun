#pragma once
// One shoulder and the run is over. The sign keeps how long you stayed clean.
namespace clean_mode { inline float &best() { static float b = 0; return b; } inline bool &done() { static bool d = false; return d; } }
static Idea no_bumping({.name = "no_bumping",
                        .about = "The run ends when you walk into somebody",
                        .start = [](Game &g) { g.by_hand = false, clean_mode::done() = false; },
                        .step = [](Game &g) {
                          g.by_hand = false;
                          if (clean_mode::done()) { g.you.vx = g.you.vz = 0; return; }
                          if (g.you.hits && !clean_mode::done()) {
                            clean_mode::done() = true, clean_mode::best() = std::max(clean_mode::best(), g.trip.lasted());
                            g.trip.time = g.trip.lasted(), g.over = true;
                          }
                        },
                        .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = clean_mode::done() ? std::format("You bumped somebody   clean for {:.2f}s", g.trip.time) : std::format("No bumping   clean for {:.2f}s", std::max(0.f, g.trip.lasted()));
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                        .usual = 0});

#pragma once
// Your last try, as a pale line of footprints on the floor. Pressing R keeps it.
namespace ghost_mode {
struct State { std::vector<std::array<float, 4>> last, now; float at = -9; };
inline State &state() { static State s; return s; }
}
static Idea ghost_line({.name = "ghost_line",
                        .about = "Your last try as footprints on the floor",
                        .start = [](Game &g) {
                          g.by_hand = false;
                          ghost_mode::State &s = ghost_mode::state();
                          if (s.now.size() > 20) s.last = s.now;
                          s.now.clear(), s.at = -9;
                        },
                        .step = [](Game &g) {
                          ghost_mode::State &s = ghost_mode::state();
                          if (g.trip.clock - s.at < .18f || g.trip.state != Trip::WALKING) return;
                          s.at = g.trip.clock;
                          const Berth::Moved real = g.where();
                          s.now.push_back({g.you.x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up + .03f, g.you.z + real.at.z, g.you.yaw});
                        },
                        .things = [](Game &g, const View &v, const Zones &) {
                          for (size_t i = 0; i < ghost_mode::state().last.size(); i++) {
                            const auto &p = ghost_mode::state().last[i];
                            if (std::hypot(p[0] - v.cam.position.x, p[2] - v.cam.position.z) > 30) continue;
                            g.sprites.add({p[0] + std::cos(p[3]) * (i % 2 ? .11f : -.11f), p[1], p[2] - std::sin(p[3]) * (i % 2 ? .11f : -.11f)}, .10f, {.55f, .75f, 1.0f, .55f, 1}, Sprites::DISC, .35f, p[3]);
                          }
                        },
                        .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = ghost_mode::state().last.empty() ? "Your last try   run it once first" : "Your last try, on the floor";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                        .usual = 0});

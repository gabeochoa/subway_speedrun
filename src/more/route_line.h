#pragma once
// A line on the floor along the quickest way, for learning a seed. It only shows the next
// stretch, so you still have to look up.
static Idea route_line({.name = "route_line",
                        .about = "A line on the floor along the quickest way",
                        .start = [](Game &g) { g.by_hand = false; },
                        .things = [](Game &g, const View &v, const Zones &) {
                          if (!g.riding() || g.trip.state != Trip::WALKING) return;
                          const FloorPlan &f = *g.floor;
                          float x = g.you.x, z = g.you.z;
                          const size_t route = g.trip.to * f.tastes;
                          for (int i = 0; i < 90; i++) {
                            const size_t c = static_cast<size_t>(f.cell(x, z));
                            if (f.left(route, c) < 1.0f) break;
                            const uint8_t way = f.way(route, c);
                            if (way == FloorPlan::STUCK) break;
                            if (const uint8_t hop = f.hop[c]) { x += f.hops[hop].x, z += f.hops[hop].z; continue; }
                            const float a = static_cast<float>(way) / 254 * 2 * PI_F;
                            x += std::sin(a) * .45f, z += std::cos(a) * .45f;
                            if (!f.walkable(x, z)) continue;
                            const size_t here = static_cast<size_t>(f.cell(x, z));
                            const Spot shift = f.shift[f.zone[here]];
                            const raylib::Vector3 at{x + shift.x, f.height(x, z) + .035f, z + shift.z};
                            if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 34) continue;
                            const float fade = 1 - i / 95.f;
                            g.sprites.add(at, .13f, {1.2f * fade, .82f * fade, .10f * fade, .85f * fade, 1}, Sprites::DISC, .32f);
                          }
                        },
                        .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = "The way, on the floor";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                        .usual = 0});

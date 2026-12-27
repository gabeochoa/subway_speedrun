#pragma once
// You get the way from above for four seconds before the doors open, and then you never
// see it again. What stays is what you remember.
static Idea memory({.name = "memory",
                    .about = "See the route for four seconds, then never again",
                    .start = [](Game &g) { g.by_hand = false; },
                    .hud = [](Game &g, Hud &h, float wide, float tall) {
                      const std::string words = g.trip.clock < -2.5f ? "Remember this" : "Memory";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                      if (g.trip.clock >= -2.5f || !g.riding()) return;
                      const FloorPlan &f = *g.floor;
                      const float x0 = wide * .18f, y0 = 70, mw = wide * .64f, mh = tall - 190;
                      h.box(x0 - 24, y0 - 24, mw + 48, mh + 48, {10, 11, 13, 242}), h.box(x0 - 24, y0 - 24, mw + 48, 4, Hud::CHALK);
                      static float lo_x = 1e9f, hi_x = -1e9f, lo_z = 1e9f, hi_z = -1e9f;
                      if (lo_x > hi_x) for (int z = 0; z < f.h; z++) for (int x = 0; x < f.w; x++) if (const size_t c = static_cast<size_t>(z * f.w + x); f.open[c]) { const Spot sh = f.shift[f.zone[c]]; lo_x = std::min(lo_x, f.x0 + x * FloorPlan::CELL + sh.x), hi_x = std::max(hi_x, f.x0 + x * FloorPlan::CELL + sh.x), lo_z = std::min(lo_z, f.z0 + z * FloorPlan::CELL + sh.z), hi_z = std::max(hi_z, f.z0 + z * FloorPlan::CELL + sh.z); }
                      const float k = std::min(mw / (hi_x - lo_x), mh / (hi_z - lo_z));
                      auto at = [&](float x, float z) { return raylib::Vector2{x0 + (x - lo_x) * k, y0 + (z - lo_z) * k}; };
                      for (int z = 0; z < f.h; z += 2)
                        for (int x = 0; x < f.w; x += 2) {
                          const size_t c = static_cast<size_t>(z * f.w + x);
                          if (!f.open[c]) continue;
                          const Spot sh = f.shift[f.zone[c]];
                          const auto p = at(f.x0 + x * FloorPlan::CELL + sh.x, f.z0 + z * FloorPlan::CELL + sh.z);
                          h.box(p.x, p.y, std::max(1.4f, 2 * FloorPlan::CELL * k), std::max(1.4f, 2 * FloorPlan::CELL * k), f.steep[c] ? raylib::Color{150, 160, 178, 255} : raylib::Color{92, 100, 114, 255});
                        }
                      // The quickest way, followed the way the crowd follows it.
                      float x = g.you.x, z = g.you.z;
                      const size_t route = g.trip.to * f.tastes;
                      for (int i = 0; i < 1600; i++) {
                        const size_t c = static_cast<size_t>(f.cell(x, z));
                        if (f.left(route, c) < 1.2f) break;
                        const Spot sh = f.shift[f.zone[c]];
                        const auto p = at(x + sh.x, z + sh.z);
                        h.box(p.x - 3, p.y - 3, 7, 7, {238, 190, 54, 255});
                        Doors open; open.shut.fill(false), open.showing.fill(0);
                        if (const uint8_t hop = f.hop_at(c, open)) { x += f.hops[hop].x, z += f.hops[hop].z; continue; }
                        const uint8_t way = f.way(route, c);
                        if (way == FloorPlan::STUCK) break;
                        const float a = static_cast<float>(way) / 254 * 2 * PI_F;
                        x += std::sin(a) * .35f, z += std::cos(a) * .35f;
                        if (!f.walkable(x, z)) x -= std::sin(a) * .2f, z -= std::cos(a) * .2f;
                      }
                      const Spot my_shift = f.shift[f.zone[g.here()]];
                      const auto me = at(g.you.x + my_shift.x, g.you.z + my_shift.z);
                      h.box(me.x - 8, me.y - 8, 16, 16, Hud::CHALK);
                      h.write(h.bold, std::format("{:.0f}", std::ceil(std::max(0.f, -2.5f - g.trip.clock))), x0 + mw - 30, y0 + 8, 64, Hud::CHALK);
                    },
                    .usual = 0});

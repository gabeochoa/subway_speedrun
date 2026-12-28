#pragma once
// A crosstown bus goes past every so often, long enough to block the shops for a moment.
struct BusStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr BusStreet BUSSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static float city_bus_at(float time, int lane) {
  float x = std::fmod(time * 6.4f + (lane ? 70.0f : 0.0f), 150.0f) - 75.0f;
  return lane ? -x : x;
}
static float city_bus_heard = -100;  // a bus takes nine seconds to go by, and the streets all keep the same time
static Idea city_bus_passing({.name = "city_bus_passing",
                              .about = "A city bus drives past with its windows lit", .part = true,
                              .start = [](Game &) { city_bus_heard = -100; },
                              .things =
                                  [](Game &g, const View &, const Zones &seen) {
                                    if (!g.riding()) return;
                                    g.station->rooms.piece("city_bus_passing").placed.clear(), g.station->rooms.piece("bus_wheel").placed.clear();
                                    for (const BusStreet &s : BUSSTREETS) {
                                      const Game::Place base = g.place(s.zone, s.x, s.d);
                                      if (!seen[base.zone]) continue;
                                      const bool park = std::string_view(s.zone) == "up_pk" || std::string_view(s.zone) == "up_pw";
                                      for (int lane = 0; lane < 2; lane++) {
                                        const float x = city_bus_at(g.crowd.time(), lane);
                                        if (std::abs(x) > 26) continue;
                                        const float l = (park ? 11.4f : 6.3f) + static_cast<float>(lane) * 3.1f, go = lane ? -1.0f : 1.0f;
                                        Game::Place at = base;
                                        at.at = {s.x + x * s.ux + l * s.vx, s.y - .16f, -(s.d + x * s.ud + l * s.vd)};
                                        const Placed q = Game::stands(at, std::atan2(go * s.ux, go * s.ud) * 180 / PI_F);
                                        g.station->rooms.piece("city_bus_passing").placed.push_back(q);
                                        for (float wx : {-1.18f, 1.18f})
                                          for (float d : {-4.05f, 3.55f}) {
                                            Placed w = q;
                                            const float c = std::cos(q.turn), sn = std::sin(q.turn);
                                            w.x += c * wx - sn * d, w.z += -sn * wx - c * d, w.y += .52f, w.lean_x = -x / .51f, w.lean_z = 0;
                                            g.station->rooms.piece("bus_wheel").placed.push_back(w);
                                          }
                                        for (float side : {-.92f, .92f}) {
                                          const float px = x + go * 6.15f, pl = l - go * side;
                                          g.sprites.add({s.x + px * s.ux + pl * s.vx, s.y + .76f, -(s.d + px * s.ud + pl * s.vd)}, .42f, {3.4f, 3.1f, 2.4f, .6f, 1}, Sprites::SOFT);
                                        }
                                      }
                                    }
                                  },
                              .sound = [](Game &g, Sounds &snd, float dt) {
                                if (!g.riding()) return;
                                for (const BusStreet &s : BUSSTREETS) {
                                  for (int lane = 0; lane < 2; lane++) {
                                    const float x = city_bus_at(g.crowd.time(), lane), was = city_bus_at(g.crowd.time() - dt, lane);
                                    if (std::abs(x) > 30 || ((x < -14) == (was < -14) && (x > 14) == (was > 14))) continue;
                                    const size_t zone = g.place(s.zone, s.x, s.d).zone, here = g.floor->zone[g.here()];
                                    if (here != zone && !g.floor->sees[here][zone]) continue;
                                    const Game::Ear ear = g.ear(s.x, -s.d, zone, 10);
                                    if (ear.volume > .02f && g.crowd.time() - city_bus_heard > 20) city_bus_heard = g.crowd.time(), snd.once("city_bus", .50f * ear.volume, 1, ear.pan);
                                  }
                                }
                              }});

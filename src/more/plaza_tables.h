#pragma once
// People at the plaza tables, eating and watching everybody go past.
struct PlazaStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr PlazaStreet PLAZASTREETS[] = {{"up_40_bway_e", 39.76f, -127.71f, -0.707f, -0.707f, 0.707f, -0.707f, 18.30f}};
static Idea plaza_tables({.name = "plaza_tables",
                          .about = "People sit at the plaza tables",
                          .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                            if (g.station->name != "times_sq") return;
                            static constexpr float TABLES[][2] = {{-4.0f, -1.2f}, {-2.1f, .9f}, {-.3f, -1.1f}, {1.5f, .8f}, {3.4f, -1.0f}, {4.3f, 1.0f}};
                            for (const PlazaStreet &s : PLAZASTREETS) {
                              const Game::Place base = g.place(s.zone, s.x, s.d);
                              for (int i = 0; i < 11; i++) {
                                const float x = TABLES[i % 6][0] + (i % 2 ? .82f : -.82f), l = 7.2f - TABLES[i % 6][1];
                                Game::Place at = base;
                                at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                                const float way = i % 2 ? -1.0f : 1.0f;
                                out.push_back(g.somebody(at, std::atan2(way * s.ux, way * s.ud) * 180 / PI_F, static_cast<float>((i * 13) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 17 + 3)), 3), CrowdView::SITTING));
                              }
                            }
                          }});

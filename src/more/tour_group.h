#pragma once
// A guide crosses the main hall with a red umbrella up and about twenty people behind it. The guide waits at each end, the front of the group catches up, and the back never quite does.
static Idea tour_group({.name = "tour_group",
                    .about = "A tour group follows the red umbrella",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      const float t = g.crowd.time(), pi = 3.14159265f;
                      // The guide walks the hall and waits at each end. Everybody else is the same walk, a few seconds late.
                      auto walk = [&](float late, float side, float who) {
                        const float u = 2 * pi * (t - late) / 96.f, x = 27.f + 16.f * std::sin(u), going = std::cos(u);
                        const float d = 59.f + .5f * std::sin(u * 2) + side;
                        const float rest = std::fabs(going) < .16f ? 1.f : 0.f;
                        out.push_back(g.somebody(g.place("hall42", x, d), going >= 0 ? 90 : 270, who, rest, (t - late) * 1.5f));
                      };
                      walk(0, 0, 20.302192f);
                      const float who[] = {4.13f, 11.27f, 23.61f, 7.84f, 30.19f, 15.52f, 2.36f, 19.71f, 27.08f, 9.44f, 33.87f, 13.65f, 6.22f, 24.93f, 17.38f, 31.56f, 0.79f, 21.14f, 12.47f, 28.82f};
                      for (int i = 0; i < 20; i++) walk(2.2f + i * .85f + (i % 4 == 3 ? 1.6f : 0), .6f * std::sin(i * 2.39f), who[i]);
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"tour_group"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "tour_group";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

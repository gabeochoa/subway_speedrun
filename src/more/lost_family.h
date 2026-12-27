#pragma once
// A family has stopped with their suitcases and a paper map between the adults. The map is upside down, which explains a lot, and the child on shoulders has the only clear view of the signs.
static Idea lost_family({.name = "lost_family",
                    .about = "A family reads the map upside down",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("hall42", 5.5f, 71.f), 195, 20.302192f));
                      out.push_back(g.somebody(g.place("hall42", 6.2f, 71.3f), 175, 10.301918f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"child_shoulders"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "child_shoulders";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

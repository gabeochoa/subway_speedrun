#pragma once
// Three costume animals have come downstairs on a break, against the wall of the main hall. They are animals of our own and they have seen some street: an orange cat, a grey pigeon, and a turtle with the head off and under one arm.
static Idea costume_heads({.name = "costume_heads",
                    .about = "Costume animals take a break in the hall",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("hall42", 38.5f, 68.2f), 205, 10.301918f));
                      out.push_back(g.somebody(g.place("hall42", 39.7f, 68.4f), 185, 20.302192f));
                      out.push_back(g.somebody(g.place("hall42", 40.9f, 68.2f), 165, 27.306987f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"costume_heads", "costume_pigeon", "costume_turtle"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 10.301918f) < .00001f) piece = "costume_heads";
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "costume_pigeon";
                                 if (std::fabs(s.who - 27.306987f) < .00001f) piece = "costume_turtle";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

#pragma once
// A folding table in the hall with paperwork, a thermos, and two officers in navy with radios and peaked caps. Their dog is asleep under the table with its chin on its paws, ears up anyway.
static Idea police_post({.name = "police_post",
                    .about = "Two officers and a dog under the table",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("hall42", 47.2f, 58.5f), 5, 3.304795f));
                      out.push_back(g.somebody(g.place("hall42", 48.8f, 58.8f), 350, 5.303836f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"police_officer", "police_officer"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 3.304795f) < .00001f) piece = "police_officer";
                                 if (std::fabs(s.who - 5.303836f) < .00001f) piece = "police_officer";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

#pragma once
// A camera on a tripod, a reporter with a microphone, and one person who agreed to answer a question. Everybody else gives the shot exactly as much room as New Yorkers do.
static Idea interview_crew({.name = "interview_crew",
                    .about = "A camera crew interviews the hall",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("hall42",18.f,72.5f),190,3.304795f));
                      out.push_back(g.somebody(g.place("hall42",17.2f,70.8f),15,10.301918f));
                      out.push_back(g.somebody(g.place("hall42",18.8f,70.5f),350,20.302192f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"interview_mic"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 3.304795f) < .00001f) piece = "interview_mic";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

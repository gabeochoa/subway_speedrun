#pragma once
// It is always five minutes to eight upstairs. Couples in their good clothes stand in the north entrance with folded programs, deciding which stairs are the right ones.
static Idea theater_crowd({.name = "theater_crowd",
                    .about = "The theater crowd is five minutes early",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("north_ent", 48.f, 77.f), 190, 0.300822f));
                      out.push_back(g.somebody(g.place("north_ent", 48.7f, 77.3f), 175, 3.304795f));
                      out.push_back(g.somebody(g.place("north_ent", 50.2f, 76.5f), 200, 1.301918f));
                      out.push_back(g.somebody(g.place("north_ent", 50.9f, 76.8f), 180, 4.302192f));
                      out.push_back(g.somebody(g.place("north_ent", 46.2f, 75.5f), 160, 2.303014f));
                      out.push_back(g.somebody(g.place("north_ent", 46.9f, 75.2f), 195, 5.303836f));
                      out.push_back(g.somebody(g.place("north_ent", 52.5f, 78.f), 185, 6.301918f));
                      out.push_back(g.somebody(g.place("north_ent", 53.2f, 78.3f), 170, 0.304795f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"theater_crowd", "theater_navy", "theater_camel", "theater_grey", "theater_crowd", "theater_navy", "theater_camel", "theater_grey"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 0.300822f) < .00001f) piece = "theater_crowd";
                                 if (std::fabs(s.who - 3.304795f) < .00001f) piece = "theater_navy";
                                 if (std::fabs(s.who - 1.301918f) < .00001f) piece = "theater_camel";
                                 if (std::fabs(s.who - 4.302192f) < .00001f) piece = "theater_grey";
                                 if (std::fabs(s.who - 2.303014f) < .00001f) piece = "theater_crowd";
                                 if (std::fabs(s.who - 5.303836f) < .00001f) piece = "theater_navy";
                                 if (std::fabs(s.who - 6.301918f) < .00001f) piece = "theater_camel";
                                 if (std::fabs(s.who - 0.304795f) < .00001f) piece = "theater_grey";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             }});

#pragma once
// A saxophone player has the wall in the hall over Broadway, case open in front of him. His tune carries a long way in tile.
static Idea sax_player({.name = "sax_player",
                        .about = "A saxophone player plays in the hall",
                        .people =
                            [](Game &g, std::vector<CrowdView::Seat> &out) {
                              if (g.riding()) out.push_back(g.somebody(g.place("hall", -9.49f, 57.81f), 246, 20.303836f));
                            },
                        .things =
                            [](Game &g, const View &, const Zones &) {
                              g.station->rooms.piece("sax_player").placed.clear();
                              if (!g.riding()) return;
                              for (const CrowdView::Seat &s : g.view.close_up()) {
                                if (std::fabs(s.who - 20.303836f) > .00001f) continue;
                                const CrowdView::Hold h = g.view.hold(s, false);
                                const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                g.station->rooms.piece("sax_player").placed.push_back(p);
                              }
                            },
                        .sound = [](Game &g, Sounds &s, float) {
                          const Game::Place at = g.place("hall", -9.49f, 57.81f);
                          const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
                          if (ear.volume > .003f) s.loop("sax_tune", .28f * ear.volume, ear.pan);
                        }});

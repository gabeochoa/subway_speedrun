#pragma once
// A red electric violin through a small amp on the Port Authority passage, reverb and all, with the case open at the player feet. The tune is an original slow line that carries a long way down the passage.
static Idea electric_violin({.name = "electric_violin",
                    .about = "An electric violin on the Port Authority passage",
                    .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                      if (!g.riding() || g.station->name != "times_sq") return;
                      out.push_back(g.somebody(g.place("pa_passage", -127.f, 53.4f), 209, 20.302192f));
                    },
                             .things = [](Game &g, const View &, const Zones &) {
                               static constexpr const char *WHAT[] = {"violin_held"};
                               for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding() || g.station->name != "times_sq") return;
                               for (const CrowdView::Seat &s : g.view.close_up()) {
                                 const char *piece = nullptr;
                                 if (std::fabs(s.who - 20.302192f) < .00001f) piece = "violin_held";
                                 if (!piece) continue;
                                 const CrowdView::Hold h = g.view.hold(s, false);
                                 const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                 Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                 p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                 g.station->rooms.piece(piece).placed.push_back(p);
                               }
                             },
                             .sound = [](Game &g, Sounds &s, float) {
                               if (g.station->name != "times_sq") return;
                               const Game::Place at = g.place("pa_passage", -127.f, 53.4f);
                               const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
                               if (ear.volume > .003f) s.loop("electric_violin", .9f * ear.volume, ear.pan);
                             }});

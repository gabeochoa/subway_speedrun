#pragma once
// A cleaner in an orange vest works the mezzanine over the 4 5 6, broom in hand and a full bag tied off beside him.
static Idea cleaner_with_broom({.name = "cleaner_with_broom",
                                .about = "A cleaner in an orange vest works the mezzanine",
                                .people =
                                    [](Game &g, std::vector<CrowdView::Seat> &out) {
                                      if (g.riding()) out.push_back(g.somebody(g.place("main", 65.20f, 10.20f), 205, 7.303836f));
                                    },
                                .things = [](Game &g, const View &, const Zones &) {
                                  g.station->rooms.piece("cleaner_with_broom").placed.clear();
                                  if (!g.riding()) return;
                                  for (const CrowdView::Seat &s : g.view.close_up()) {
                                    if (std::fabs(s.who - 7.303836f) > .00001f) continue;
                                    const CrowdView::Hold h = g.view.hold(s, false);
                                    const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                                    Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                                    p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                                    g.station->rooms.piece("cleaner_with_broom").placed.push_back(p);
                                  }
                                }});

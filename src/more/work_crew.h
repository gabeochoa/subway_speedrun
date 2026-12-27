#pragma once
// A crew of three has the east end of the L platform coned off, with a work lamp on and a floor hatch open.
static Idea work_crew({.name = "work_crew",
                       .about = "A work crew has the end of the L platform coned off",
                       .people =
                           [](Game &g, std::vector<CrowdView::Seat> &out) {
                             if (!g.riding()) return;
                             out.push_back(g.somebody(g.place("l", 72.60f, 1.55f), 255, 20.302192f));
                             out.push_back(g.somebody(g.place("l", 73.55f, 0.75f), 190, 24.303014f));
                             out.push_back(g.somebody(g.place("l", 74.30f, 2.05f), 285, 29.304795f));
                           },
                       .things = [](Game &g, const View &, const Zones &) {
                         g.station->rooms.piece("work_crew").placed.clear();
                         if (!g.riding()) return;
                         for (const CrowdView::Seat &s : g.view.close_up()) {
                           if (std::fabs(s.who - 20.302192f) > .00001f && std::fabs(s.who - 24.303014f) > .00001f && std::fabs(s.who - 29.304795f) > .00001f) continue;
                           const CrowdView::Hold h = g.view.hold(s, false);
                           const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                           Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                           p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                           g.station->rooms.piece("work_crew").placed.push_back(p);
                         }
                       }});

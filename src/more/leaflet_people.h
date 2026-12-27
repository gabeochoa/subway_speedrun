#pragma once
// Three people work the hall with comedy leaflets, a box of them at their feet and one ready in the hand.
static Idea leaflet_people(
    {.name = "leaflet_people",
     .about = "Leaflets go out to everybody passing",
     .people =
         [](Game &g, std::vector<CrowdView::Seat> &out) {
           if (!g.riding() || g.station->name != "times_sq") return;
           const struct { float x, d, faces, who; } at[] = {{18, 66, 180, 22.302192f}, {27, 60, 10, 17.303014f}, {36, 66, 190, 27.306987f}};
           for (int i = 0; i < 3; i++) {
             CrowdView::Seat s = g.somebody(g.place("hall42", at[i].x, at[i].d), at[i].faces, at[i].who, CrowdView::BUSY + 1);
             s.idle = CrowdView::eyes_down(g.crowd.time() / 7.f + i * .37f);  // the arm comes up, waits, and goes back down
             out.push_back(s);
           }
         },
     .things =
         [](Game &g, const View &, const Zones &) {
           Piece &paper = g.station->rooms.piece("leaflet_people");
           paper.placed.clear();
           if (!g.riding() || g.station->name != "times_sq") return;
           for (const CrowdView::Seat &s : g.view.close_up()) {
             if (std::fabs(s.who - 22.302192f) > .00001f && std::fabs(s.who - 17.303014f) > .00001f && std::fabs(s.who - 27.306987f) > .00001f) continue;
             const auto hold = g.view.phone(s);
             if (!hold) continue;
             const float si = std::sin(s.yaw), co = std::cos(s.yaw);
             Placed p{s.x + s.sx + hold->at.x * co + hold->at.z * si, s.y + hold->at.y - .02f, s.z + s.sz - hold->at.x * si + hold->at.z * co, s.yaw + hold->twist};
             p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
             paper.placed.push_back(p);
           }
         }});

#pragma once
// A rolled mat diagonal across somebody's back is part of the evening crowd here. A few people with nothing on their back have one now, in a strap.
static Idea yoga_mats({.name = "yoga_mats",
                    .about = "People are carrying yoga mats", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"yoga_mats", "yoga_mat_teal", "yoga_mat_plum"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 58) > .18f) continue;
                        const CrowdView::Hold h = g.view.hold(s, false);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 67) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

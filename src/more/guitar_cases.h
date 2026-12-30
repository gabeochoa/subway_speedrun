#pragma once
// Somebody in every crowd here is taking a guitar somewhere, neck up over one shoulder. Only people with nothing on their back already get one.
static Idea guitar_cases({.name = "guitar_cases",
                    .about = "People are carrying guitars on their backs", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"guitar_cases"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 45) > .16f) continue;
                        const CrowdView::Hold h = g.view.hold(s, false);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 31) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

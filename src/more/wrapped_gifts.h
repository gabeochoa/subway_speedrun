#pragma once
// It is the 27th, so the gifts going through the station now are the late ones and the ones for people you see after Christmas. Boxes with ribbons, and the long tube that is always a poster.
static Idea wrapped_gifts({.name = "wrapped_gifts",
                    .about = "People are carrying wrapped gifts",
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"wrapped_gifts", "gift_green", "gift_gold", "gift_tube"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (s.rest > 1 && s.rest < CrowdView::BUSY) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if ((Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) || Crowd::share(dice, 49) > .07f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 47) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

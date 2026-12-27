#pragma once
// Cyclists who gave up and took the train still have the helmet. Some backpacks have one clipped to a strap now, swinging at their owner's side.
static Idea bike_helmets({.name = "bike_helmets",
                    .about = "Bike helmets hang from backpack straps",
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"bike_helmets"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (s.rest > 1 && s.rest < CrowdView::BUSY) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (Crowd::share(dice, 0) >= .30f || Crowd::share(dice, 60) > .20f) continue;
                        const CrowdView::Hold h = g.view.hold(s, false);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 73) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

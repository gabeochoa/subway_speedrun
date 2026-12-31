#pragma once
// It is the end of December and Union Sq is a shopping station. People who were carrying nothing else may have a big store bag now.
static Idea shopping_bags({.name = "shopping_bags",
                    .about = "People are carrying big shopping bags", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"shopping_bags", "shopping_bag_green", "shopping_bag_cream", "shopping_bag_red"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;  // carrying is past this too, so full hands stay full of pizza
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (Crowd::share(dice, 0) < .67f || Crowd::share(dice, 44) > .42f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 29) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

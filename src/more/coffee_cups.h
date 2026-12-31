#pragma once
// This is New York at the end of the day, so a lot of free hands have a coffee in them. Anybody already carrying a bag in that hand keeps it instead.
static Idea coffee_cups({.name = "coffee_cups",
                    .about = "People are carrying coffee", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"coffee_cups", "coffee_cup_navy", "coffee_cup_kraft"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;  // carrying is past this too, so full hands stay full of pizza
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if ((Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) || Crowd::share(dice, 43) > .20f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 17) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

#pragma once
// This is New York at the end of the day, so a lot of free hands have a coffee in them. Anybody already carrying a bag in that hand keeps it instead.
static Idea coffee_cups({.name = "coffee_cups",
                    .about = "People are carrying coffee", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"coffee_cups", "coffee_cup_navy", "coffee_cup_kraft"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || (s.rest >= CrowdView::PLAYING && !CrowdView::carries_coffee(s))) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (!CrowdView::carries_coffee(s)) continue;
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw), k = .95f + .1f * (s.who - std::floor(s.who));
                        Placed p{s.x + s.sx + (-.155f * co + .285f * si) * k, s.y + 1.135f * k, s.z + s.sz + (.155f * si + .285f * co) * k, s.yaw};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz, p.fade = g.view.fade_of(s);
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 17) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

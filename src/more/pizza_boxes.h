#pragma once
// Somebody is always taking a whole pizza home on the train, flat on one hand like a tray. A few free hands have one now, and some have two.
static Idea pizza_boxes({.name = "pizza_boxes",
                    .about = "People are carrying pizzas home", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"pizza_boxes", "pizza_box_red", "pizza_boxes_two"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if ((Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) || Crowd::share(dice, 48) > .06f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 43) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

#pragma once
// Somebody is always taking a whole pizza home on the train, with both hands under it. A few people have one now, and some have two.
static Idea pizza_boxes({.name = "pizza_boxes",
                    .about = "People are carrying pizzas home", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"pizza_boxes", "pizza_box_red", "pizza_boxes_two"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s)) continue;
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if (!CrowdView::carries_pizza(s)) continue;
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw), k = .95f + .1f * (s.who - std::floor(s.who));
                        // The middle of the two palms, level and turned with the body. The baked
                        // arms do not swing, so the box has nothing to jitter with.
                        Placed p{s.x + s.sx + .34f * k * si, s.y + 1.005f * k, s.z + s.sz + .34f * k * co, s.yaw};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz, p.fade = g.view.fade_of(s);
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 43) % std::size(WHAT)]).placed.push_back(p);
                      }
                    }});

#pragma once
// It has been raining up on the street. Folded umbrellas hang from free hands now, beaded with water; the clear dome kind is in there too.
static Idea wet_umbrellas({.name = "wet_umbrellas",
                    .about = "People are carrying wet folded umbrellas", .part = true,
                    .things = [](Game &g, const View &, const Zones &) {
                      static constexpr const char *WHAT[] = {"wet_umbrellas", "umbrella_navy", "umbrella_red", "umbrella_clear"};
                      for (const char *c : WHAT) g.station->rooms.piece(c).placed.clear();
                      if (!g.riding()) return;
                      for (const CrowdView::Seat &s : g.view.close_up()) {
                        if (g.view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;  // carrying is past this too, so full hands stay full of pizza
                        const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
                        if ((Crowd::share(dice, 0) >= .46f && Crowd::share(dice, 0) < .67f) || Crowd::share(dice, 46) > .22f) continue;
                        const CrowdView::Hold h = g.view.hold(s, true);
                        const float si = std::sin(s.yaw), co = std::cos(s.yaw);
                        
                        Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist};
                        p.sx = s.sx, p.floor = s.y, p.sz = s.sz, p.fade = g.view.fade_of(s);
                        g.station->rooms.piece(WHAT[Crowd::scramble(dice + 37) % std::size(WHAT)]).placed.push_back(p);
                        const float drip = std::fmod(g.crowd.time() + Crowd::share(dice, 71) * 2.3f, 2.3f);
                        if (drip < .22f) g.sprites.add({p.x, std::max(s.y + .015f, p.y - .76f - 4.9f * drip * drip), p.z}, .007f, {1.0f, 1.05f, 1.15f, .85f}, Sprites::SOFT, 2.4f);
                      }
                    }});

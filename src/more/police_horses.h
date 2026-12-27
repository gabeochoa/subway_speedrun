#pragma once
// Two riders, high enough to see over the crowd.
struct HorseStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr HorseStreet HORSESTREETS[] = {{"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}};
static Idea police_horses({.name = "police_horses",
                           .about = "Mounted police wait at the corner",
                           .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                             if (g.station->name != "times_sq") return;
                             for (const HorseStreet &s : HORSESTREETS) {
                               const Game::Place base = g.place(s.zone, s.x, s.d);
                               for (int i = 0; i < 2; i++) {
                                 const float x = i ? 6.35f : 3.75f, l = 6.2f;
                                 Game::Place at = base;
                                 at.at = {s.x + x * s.ux + l * s.vx, s.y + 1.35f, -(s.d + x * s.ud + l * s.vd)};
                                 out.push_back(g.somebody(at, std::atan2(s.vx, s.vd) * 180 / PI_F, 4.0f + static_cast<float>(i * 13) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i + 5)), 3), CrowdView::SITTING));
                               }
                             }
                           }});

#pragma once
// A drummer and the half circle of people who stopped.
struct DrumStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr DrumStreet DRUMSTREETS[] = {{"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}};
static Idea street_performers({.name = "street_performers",
                               .about = "Bucket drums draw a crowd in the plaza",
                               .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                 if (g.station->name != "times_sq") return;
                                 for (const DrumStreet &s : DRUMSTREETS) {
                                   const Game::Place base = g.place(s.zone, s.x, s.d);
                                   Game::Place drummer = base;
                                   drummer.at = {s.x - 1.5f * s.ux + 6.8f * s.vx, s.y - .15f, -(s.d - 1.5f * s.ud + 6.8f * s.vd)};
                                   out.push_back(g.somebody(drummer, std::atan2(-s.vx, -s.vd) * 180 / PI_F, 9.0f + Crowd::share(Crowd::scramble(44), 3), CrowdView::SITTING));
                                   for (int i = 0; i < 14; i++) {
                                     const float a = -.9f + static_cast<float>(i) * .145f, x = std::sin(a) * 3.1f, l = 7.4f - std::cos(a) * 2.2f;
                                     Game::Place at = base;
                                     at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                                     out.push_back(g.somebody(at, std::atan2(s.vx - x * s.ux * .2f, s.vd - x * s.ud * .2f) * 180 / PI_F, static_cast<float>((i * 7) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 13 + 8)), 3)));
                                   }
                                 }
                               }});

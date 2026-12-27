#pragma once
// The line itself: people in the straps, shuffling toward the windows.
struct BoothStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr BoothStreet BOOTHSTREETS[] = {{"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}};
static Idea ticket_booth_line({.name = "ticket_booth_line",
                               .about = "People line up for cheap theater tickets",
                               .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                 if (g.station->name != "times_sq") return;
                                 for (const BoothStreet &s : BOOTHSTREETS) {
                                   const Game::Place base = g.place(s.zone, s.x, s.d);
                                   for (int i = 0; i < 22; i++) {
                                     const int row = i / 8, k = i % 8;
                                     const float x = (row % 2 ? 2.3f - static_cast<float>(k) * .66f : -2.3f + static_cast<float>(k) * .66f);
                                     const float l = 5.2f + static_cast<float>(row) * 1.6f;
                                     Game::Place at = base;
                                     at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                                     const float way = row % 2 ? -1.0f : 1.0f;
                                     out.push_back(g.somebody(at, std::atan2(way * s.ux, way * s.ud) * 180 / PI_F, static_cast<float>((i * 11) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 37 + 11)), 3)));
                                   }
                                 }
                               }});

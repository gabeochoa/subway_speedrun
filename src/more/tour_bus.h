#pragma once
// The top deck, full of people looking up.
struct TourStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr TourStreet TOURSTREETS[] = {{"up_40_bway_w", -10.84f, -98.80f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}};
static Idea tour_bus({.name = "tour_bus",
                      .about = "An open-top tour bus sits in the traffic", .part = true,
                      .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                        if (g.station->name != "times_sq") return;
                        for (const TourStreet &s : TOURSTREETS) {
                          const Game::Place base = g.place(s.zone, s.x, s.d);
                          for (int i = 0; i < 16; i++) {
                            const float x = -4.6f + static_cast<float>(i % 9) * 1.08f, l = 8.6f + (i / 9 ? .68f : -.68f);
                            Game::Place at = base;
                            at.at = {s.x + x * s.ux + l * s.vx, s.y + 2.35f, -(s.d + x * s.ud + l * s.vd)};
                            out.push_back(g.somebody(at, std::atan2(-s.ux, -s.ud) * 180 / PI_F, static_cast<float>((i * 11) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 19 + 2)), 3), CrowdView::SITTING));
                          }
                        }
                      }});

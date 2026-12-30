#pragma once
// People sit on the red steps, the way they do all day, facing the lights.
struct StepsStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr StepsStreet STEPSSTREETS[] = {{"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}};
static Idea red_steps({.name = "red_steps",
                       .about = "People sit on the glowing red steps", .part = true,
                       .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                         if (g.station->name != "times_sq") return;
                         for (const StepsStreet &s : STEPSSTREETS) {
                           const Game::Place base = g.place(s.zone, s.x, s.d);
                           for (int i = 0; i < 26; i++) {
                             const int row = i % 9 + 1;
                             const float x = -3.8f + static_cast<float>((i * 37) % 76) / 10, l = 7.0f + static_cast<float>(row) * .52f;
                             Game::Place at = base;
                             at.at = {s.x + x * s.ux + l * s.vx, s.y + .42f + static_cast<float>(row) * .38f, -(s.d + x * s.ud + l * s.vd)};
                             out.push_back(g.somebody(at, std::atan2(-s.vx, -s.vd) * 180 / PI_F, static_cast<float>((i * 7) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 31 + 7)), 3), CrowdView::SITTING));
                           }
                         }
                       }});

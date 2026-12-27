#pragma once
// The ball throws its own light at the pole.
struct BallStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr BallStreet BALLSTREETS[] = {{"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}};
static Idea ball_pole({.name = "ball_pole",
                       .about = "The ball waits over the street",
                       .things = [](Game &g, const View &, const Zones &seen) {
                         if (g.station->name != "times_sq") return;
                         for (const BallStreet &s : BALLSTREETS) {
                           if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                           const float x = -2.0f, l = 12.2f, pulse = .82f + .18f * std::sin(g.crowd.time() * 1.7f);
                           g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 14.8f, -(s.d + x * s.ud + l * s.vd)}, 2.0f, {2.4f * pulse, 2.0f * pulse, 2.8f * pulse, .38f, 1}, Sprites::SOFT, 1.4f);
                         }
                       }});

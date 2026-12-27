#pragma once
// Somebody is testing the confetti, a little at a time, high over the plaza.
struct ConfettiStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr ConfettiStreet CONFETTISTREETS[] = {{"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}, {"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}};
static Idea confetti_test({.name = "confetti_test",
                           .about = "Confetti drifts down over Times Square",
                           .things = [](Game &g, const View &, const Zones &seen) {
                             if (g.station->name != "times_sq") return;
                             static constexpr float COLORS[][3] = {{2.6f, .5f, .8f}, {.4f, 1.4f, 2.8f}, {2.8f, 2.0f, .4f}, {.5f, 2.4f, 1.2f}, {2.6f, 2.6f, 2.6f}};
                             for (const ConfettiStreet &s : CONFETTISTREETS) {
                               if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                               for (int i = 0; i < 360; i++) {
                                 const float life = 9.0f, age = std::fmod(g.crowd.time() + static_cast<float>(i) * life / 360, life) / life;
                                 const float base = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 31 + 7)), 0), base2 = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 17 + 3)), 1);
                                 const float x = -11.0f + base * 22.0f + std::sin(g.crowd.time() * 2.2f + i) * .7f;
                                 const float l = 3.0f + base2 * 10.0f + std::cos(g.crowd.time() * 1.8f + i * 2) * .5f;
                                 const float *c = COLORS[i % 5];
                                 g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 13.0f * (1 - age) + .2f, -(s.d + x * s.ud + l * s.vd)}, .11f,
                                               {c[0], c[1], c[2], .9f * std::min(1.0f, (1 - age) * 8)}, Sprites::SQUARE, .45f, g.crowd.time() * (2.0f + (i % 5)) + i);
                               }
                             }
                           }});

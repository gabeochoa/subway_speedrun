#pragma once
// Steam off three carts at once, lit by everything around it.
struct DogStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr DogStreet DOGSTREETS[] = {{"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}, {"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}};
static Idea hot_dog_row({.name = "hot_dog_row",
                         .about = "Steam rises off the hot dog carts",
                         .things = [](Game &g, const View &, const Zones &seen) {
                           if (g.station->name != "times_sq") return;
                           for (const DogStreet &s : DOGSTREETS) {
                             if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                             for (float cart : {-3.1f, 0.0f, 3.1f})
                               for (int i = 0; i < 24; i++) {
                                 const float age = std::fmod(g.crowd.time() * .30f + static_cast<float>(i) / 24 + cart, 1.0f);
                                 const float x = cart + std::sin(i * 2.7f + age * 8) * (.08f + age * .5f), l = 1.7f + age * .8f;
                                 g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 1.30f + age * 2.8f, -(s.d + x * s.ud + l * s.vd)}, .13f + age * .65f,
                                               {2.3f, 2.0f, 2.2f, .28f * std::min(1.0f, age * 7) * (1 - age * age)}, Sprites::PUFF, 1.15f, i * .8f + age * 2);
                               }
                           }
                         }});

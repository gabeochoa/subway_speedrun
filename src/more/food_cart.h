#pragma once
// Smoke off the grill, thin and warm, bending away under the umbrella.
struct FoodCartAt { const char *zone; float x, d, y; };
static constexpr FoodCartAt FOOD_CARTS[] = {{"up_4e", 64.19f, -3.79f, 11.40f}, {"up_lw", -40.13f, -9.37f, 11.30f}};
static Idea food_cart({.name = "food_cart",
                       .about = "Smoke rises off the grill of the rice carts",
                       .things = [](Game &g, const View &, const Zones &seen) {
                         if (!g.riding()) return;
                         for (const FoodCartAt &s : FOOD_CARTS) {
                           if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                           for (int i = 0; i < 30; i++) {
                             const float age = std::fmod(g.crowd.time() * .28f + static_cast<float>(i) / 30, 1.f);
                             g.sprites.add({s.x + std::sin(static_cast<float>(i) * 2.7f + age * 8) * (.06f + age * .4f) + age * age * 1.2f, s.y + 1.28f + age * 2.1f,
                                            -s.d + std::cos(static_cast<float>(i) * 1.9f + age * 6) * (.05f + age * .3f)},
                                           .10f + age * .55f, {1.9f, 1.75f, 1.55f, .17f * std::min(1.f, age * 7) * (1 - age * age)}, Sprites::PUFF, 1.15f, static_cast<float>(i) * .8f + age * 2);
                           }
                         }
                       }});

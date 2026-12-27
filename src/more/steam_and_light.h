#pragma once
// The steam takes every color around it as it climbs.
struct TsSteamAt { const char *zone; float x, d, y; };
static constexpr TsSteamAt TS_STEAMS[] = {{"up_42_7w", -49.98f, 97.13f, 18.15f}, {"up_40_bway_w", -14.38f, -91.02f, 18.15f}};
static Idea steam_and_light({.name = "steam_and_light",
                             .about = "Steam climbs through the lights of the square",
                             .things = [](Game &g, const View &, const Zones &seen) {
                               if (g.station->name != "times_sq") return;
                               static constexpr float COLORS[][3] = {{2.8f, .7f, 1.0f}, {.5f, 1.4f, 3.0f}, {3.0f, 1.9f, .5f}, {.5f, 2.6f, 2.0f}, {2.4f, .7f, 2.8f}};
                               for (const TsSteamAt &s : TS_STEAMS) {
                                 if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                                 for (int i = 0; i < 64; i++) {
                                   const float life = 5.6f, age = std::fmod(g.crowd.time() + static_cast<float>(i) * life / 64, life) / life;
                                   const float *c = COLORS[(i + static_cast<int>(age * 5)) % 5];
                                   const float fade = std::min(1.0f, age * 9) * (1 - age * age);
                                   g.sprites.add({s.x + std::sin(i * 2.39f + age * 7) * (.08f + age * .7f) + age * age * 3.0f, s.y + 3.35f + 7.2f * (1 - (1 - age) * (1 - age)),
                                                  -s.d + std::cos(i * 1.71f + age * 5.2f) * (.06f + age * .55f)},
                                                 .34f + age * 2.5f, {c[0], c[1], c[2], .22f * fade}, Sprites::PUFF, 1.08f, i * .7f + age * 1.4f);
                                 }
                               }
                             }});

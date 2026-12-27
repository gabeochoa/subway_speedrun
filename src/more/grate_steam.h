#pragma once
// Steam out of the grates, warm where the light from below catches it, gone by head height.
struct GrateSteamAt { const char *zone; float x, d, y; };
static constexpr GrateSteamAt GRATE_STEAMS[] = {{"up_sw", -11.63f, -10.13f, 11.30f}, {"up_sw", -11.47f, -16.53f, 11.30f}, {"up_4w", 52.21f, -11.56f, 11.40f}, {"up_zk", 117.06f, 22.38f, 12.10f}, {"up_16", -62.86f, 183.43f, 16.40f}, {"up_se", 112.30f, -13.85f, 11.40f}, {"up_lw", -40.70f, -11.58f, 11.30f}};
static Idea grate_steam({.name = "grate_steam",
                         .about = "Steam rises out of the sidewalk grates",
                         .things = [](Game &g, const View &, const Zones &seen) {
                           if (!g.riding()) return;
                           for (const GrateSteamAt &s : GRATE_STEAMS) {
                             if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                             for (int i = 0; i < 26; i++) {
                               const float age = std::fmod(g.crowd.time() * (.16f + .05f * std::sin(g.crowd.time() * .3f + s.x)) + static_cast<float>(i) / 26, 1.f);
                               const float spread = std::sin(static_cast<float>(i) * 12.9f) * .62f, deep = std::cos(static_cast<float>(i) * 7.7f) * .34f;
                               g.sprites.add({s.x + spread + std::sin(static_cast<float>(i) * 2.3f + age * 7) * age * .5f + age * age * .9f, s.y + .06f + age * 1.9f,
                                              -s.d + deep + std::cos(static_cast<float>(i) * 1.7f + age * 5) * age * .35f},
                                             .16f + age * .62f, {1.35f - age * .4f, 1.20f - age * .25f, 1.05f, .11f * std::min(1.f, age * 6) * (1 - age * age)}, Sprites::PUFF, 1.1f, static_cast<float>(i) * .9f + age * 2);
                             }
                           }
                         }});

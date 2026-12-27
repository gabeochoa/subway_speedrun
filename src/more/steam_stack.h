#pragma once
// Steam out of the stacks in the road: a fast white jet at the mouth that slows, spreads and drifts down the street.
struct SteamStackAt { const char *zone; float x, d, y; };
static constexpr SteamStackAt STEAM_STACKS[] = {{"up_sw", -4.73f, -9.96f, 11.14f}, {"up_16", -61.63f, 190.33f, 16.24f}, {"up_zk", 123.84f, 24.52f, 11.94f}};

static Idea steam_stack({.name = "steam_stack",
                         .about = "Steam pours out of orange stacks in the road",
                         .things = [](Game &g, const View &, const Zones &seen) {
                           if (!g.riding()) return;
                           for (const SteamStackAt &s : STEAM_STACKS) {
                             const Game::Place at = g.place(s.zone, s.x, s.d);
                             if (!seen[at.zone]) continue;
                             for (int i = 0; i < 36; i++) {
                               const float life = 5.2f, age = std::fmod(g.crowd.time() + static_cast<float>(i) * life / 36, life) / life;
                               const float sway = std::sin(static_cast<float>(i) * 2.39f + age * 7) * (.08f + age * .55f);
                               const float curl = std::cos(static_cast<float>(i) * 1.71f + age * 5.2f) * (.06f + age * .45f);
                               const float rise = 6.2f * (1 - (1 - age) * (1 - age));
                               const float fade = std::min(1.f, age * 9) * (1 - age * age);
                               // lit warm from the street lamps low down, cooler as it gets up into the dark
                               g.sprites.add({s.x + sway + age * age * 3.4f, s.y + 3.35f + rise, -s.d + curl + age * age * 1.1f}, .34f + age * 2.4f,
                                             {1.45f - age * .35f, 1.40f - age * .25f, 1.35f, .28f * fade}, Sprites::PUFF, 1.08f, static_cast<float>(i) * .7f + age * 1.4f);
                             }
                           }
                         }});

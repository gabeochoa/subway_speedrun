#pragma once
// The clock still runs, but steps are the score. Short cuts that weave through people stop paying.
namespace steps_mode { inline float &best() { static float b = 0; return b; } }
static Idea count_the_steps({.name = "count_the_steps",
                             .about = "Fewest steps instead of shortest time",
                             .start = [](Game &g) { g.by_hand = false; },
                             .step = [](Game &g) {
                               g.by_hand = false;
                               if (g.trip.state == Trip::MADE_IT && (!steps_mode::best() || g.you.steps < steps_mode::best())) steps_mode::best() = g.you.steps;
                             },
                             .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = std::format("Steps   {}{}", static_cast<int>(g.you.steps), steps_mode::best() ? std::format("    best {}", static_cast<int>(steps_mode::best())) : "");
                      const float w = h.wide(h.bold, words, 54) + 48;
                      h.box(36, tall - 122, w, 86, Hud::BOARD), h.box(36, tall - 122, 6, 86, Hud::CHALK), h.write(h.bold, words, 62, tall - 104, 54, Hud::CHALK);
                    },
                             .usual = 0});

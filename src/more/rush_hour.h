#pragma once
// Five thirty on a weekday. About three times as many people, none of them stopping to look
// at anything, and the run doesn't count because the crowd is the whole point. The crowd
// itself is the run's business (modifiers.h), so the computer solves this station and not
// the ordinary one.
static Idea rush_hour({.name = "rush_hour",
                       .about = "Three times as many people, all in a hurry",
                       .start = [](Game &g) { g.by_hand = false; },
                       .step = [](Game &g) { g.by_hand = false; },
                       .hud = [](Game &g, Hud &h, float, float tall) {
                         const std::string words = std::format("Rush hour   {} people", g.crowd.count());
                         const float w = h.wide(h.bold, words, 30) + 40;
                         h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::ALERT), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                       },
                       .usual = 0});

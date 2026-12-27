#pragma once
// Five thirty on a weekday. About three times as many people, none of them stopping to look
// at anything, and the run doesn't count because the crowd is the whole point.
static Idea rush_hour({.name = "rush_hour",
                       .about = "Three times as many people, all in a hurry",
                       .start = [](Game &g) {
                         g.by_hand = false;
                         const int was = g.crowd.count();
                         g.crowd.seed ^= 0x51ab3u;
                         g.crowd.add(was * 2);
                         g.crowd.seed ^= 0x51ab3u;
                         for (size_t i = 0; i < g.crowd.x.size(); i++) {
                           g.crowd.pace[i] = std::max(g.crowd.pace[i] * 1.18f, 1.55f), g.crowd.pause[i] = 0;
                           if (g.crowd.who[i] == TOURIST || g.crowd.who[i] == VISITOR) g.crowd.who[i] = HURRIED;
                         }
                       },
                       .step = [](Game &g) {
                         g.by_hand = false;
                         if (g.beat % 120) return;
                         for (size_t i = 0; i < g.crowd.x.size(); i++) g.crowd.pace[i] = std::max(g.crowd.pace[i], 1.55f), g.crowd.pause[i] = 0;
                       },
                       .hud = [](Game &g, Hud &h, float, float tall) {
                         const std::string words = std::format("Rush hour   {} people", g.crowd.count());
                         const float w = h.wide(h.bold, words, 30) + 40;
                         h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::ALERT), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                       },
                       .usual = 0});

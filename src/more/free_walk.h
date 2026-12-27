#pragma once
// No clock and nowhere to be. Trains come and go for as long as you stay, and boarding one
// does not end anything.
static Idea free_walk({.name = "free_walk",
                       .about = "Walk around with no clock and no train to catch",
                       .start = [](Game &g) {
                         g.by_hand = false, g.options.words = true;
                         for (Train &train : g.trip.trains) {
                           if (train.visits.empty()) continue;
                           const std::vector<Train::Visit> first = train.visits;
                           const float span = std::max(300.f, first.back().leaves - first.front().due + 70);
                           for (int k = 1; k <= 8; k++)
                             for (Train::Visit v : first) v.due += span * static_cast<float>(k), v.leaves += span * static_cast<float>(k), train.visits.push_back(v);
                         }
                       },
                       .step = [](Game &g) {
                         if (g.trip.clock < 0) return;
                         g.trip.state = Trip::WALKING, g.trip.missed = false, g.over = false, g.by_hand = false;
                         if (g.trip.clock > 4) g.options.words = false;
                       },
                       .hud = [](Game &, Hud &h, float, float tall) {
                         const std::string words = "Free walk   no clock, nowhere to be";
                         const float w = h.wide(h.bold, words, 30) + 40;
                         h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                       },
                       .usual = 0});

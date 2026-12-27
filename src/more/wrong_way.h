#pragma once
// One quiet word when the station has been getting longer for eight seconds. It does not say
// which way to go, because reading the signs is the game.

namespace wrong_way {

std::vector<std::pair<float, float>> trail;  // when, and how far it still was

inline Idea idea{{
    .name = "wrong_way",
    .about = "a quiet word when you keep getting further away",
    .start = [](Game &) { trail.clear(); },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::WALKING || g.splits.left > 1200) return;
          const float now = g.trip.lasted();
          if (trail.empty() || now >= trail.back().first + .25f) trail.push_back({now, g.splits.left});
          std::erase_if(trail, [&](const auto &m) { return m.first < now - 8; });
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::WALKING || g.watching || trail.size() < 28) return;
          if (trail.back().second < trail.front().second + 7) return;
          const std::string words = "This is getting longer";
          const float wide = h.wide(h.plain, words, 32) + 52, x = w / 2 - wide / 2, y = high - 132;
          h.box(x, y, wide, 72, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::FAR);
          h.write(h.plain, words, x + 26, y + 21, 32, Hud::SOFT);
        },
    .usual = 0,
}};

}  // namespace wrong_way

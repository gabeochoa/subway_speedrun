#pragma once
// How fast you are really going, and how much of the last ten seconds you spent standing still.
// Off unless asked for, because the game decided against a speed number for everybody.

namespace how_fast {

std::vector<std::pair<float, float>> trail;

inline Idea idea{{
    .name = "how_fast",
    .about = "your speed, and the standing still",
    .start = [](Game &) { trail.clear(); },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::WALKING) return;
          const float now = g.trip.lasted();
          if (trail.empty() || now >= trail.back().first + .1f) trail.push_back({now, std::hypot(g.you.vx, g.you.vz)});
          std::erase_if(trail, [&](const auto &m) { return m.first < now - 10; });
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::WALKING || trail.empty()) return;
          const float still = 100.f * std::ranges::count_if(trail, [](const auto &m) { return m.second < .3f; }) / static_cast<float>(trail.size());
          (void)w;
          const float x = 36, y = high - 150;
          h.box(x, y, 300, 112, Hud::BOARD), h.box(x, y + 6, 300, 3, Hud::CHALK);
          h.write(h.bold, std::format("{:.1f} m/s", std::hypot(g.you.vx, g.you.vz)), x + 20, y + 16, 48, Hud::CHALK);
          h.write(h.plain, std::format("still {:.0f}% lately", still), x + 20, y + 76, 25, still > 25 ? Hud::ALERT : Hud::SOFT);
        },
    .usual = 0,
}};

}  // namespace how_fast

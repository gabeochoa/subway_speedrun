#pragma once
#include <unordered_set>
// What the trip actually asked of you, beside the card at the end: how far, how many steps, how
// much climbing, and how many people you got past.

namespace trip_in_numbers {

float metres = 0, climbed = 0, hurried = 0, last_x = 0, last_z = 0, last_y = 0, look = 0;
std::unordered_set<float> passed;
bool first = true;

inline Idea idea{{
    .name = "trip_in_numbers",
    .about = "the trip you just made, in numbers",
    .start = [](Game &) { metres = climbed = hurried = look = 0, passed.clear(), first = true; },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::WALKING) return;
          const float y = g.floor->height(g.you.x, g.you.z);
          if (!first) {
            const float went = std::hypot(g.you.x - last_x, g.you.z - last_z);
            if (went < .2f) metres += went, climbed += std::max(0.f, y - last_y);  // further than that is a hop to another sheet, not walking
          }
          first = false, last_x = g.you.x, last_z = g.you.z, last_y = y;
          hurried += g.you.keys.hurry && !g.you.winded ? Player::STEP : 0.f;
          if (g.trip.lasted() < look) return;
          look = g.trip.lasted() + .25f;
          for (size_t i = 0; i < g.crowd.x.size(); i++)
            if (std::hypot(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z) < 1.6f) passed.insert(g.crowd.luck[i]);
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state < Trip::MADE_IT || metres < 5) return;
          (void)w, (void)high;
          const auto at = h.board(396);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          h.write(h.bold, "The trip", x + 22, y + 24, 38, Hud::CHALK);
          const std::vector<std::pair<std::string, std::string>> rows{
              {"Walked", std::format("{:.0f} m", metres)},
              {"Steps", std::format("{:.0f}", g.you.steps)},
              {"Climbed", std::format("{:.0f} m", climbed)},
              {"People passed", std::format("{}", passed.size())},
              {"Bumps", std::format("{}", g.you.hits)},
              {"Hurrying", std::format("{:.0f} s", hurried)},
          };
          float row = y + 92;
          for (const auto &[what, much] : rows) {
            h.write(h.plain, what, x + 22, row, 30, Hud::SOFT);
            h.write(h.bold, much, x + wide - 22 - h.wide(h.bold, much, 34), row - 3, 34, Hud::CHALK);
            row += 50;
          }
        },
}};

}  // namespace trip_in_numbers

#pragma once
#include <numeric>
// What the bumps cost. A hit stops you nearly dead and leaves you shaken for a while, so the game
// adds up the walking those seconds took away and tells you at the end.

namespace bumps_cost_you {

std::vector<float> each;
int hits = 0;

inline Idea idea{{
    .name = "bumps_cost_you",
    .about = "the seconds the bumps took, told at the end",
    .start = [](Game &) { each.clear(), hits = 0; },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::WALKING) return;
          while (hits < g.you.hits) hits++, each.push_back(0);
          // The legs you do not have while you recover, counted only while you are trying to use them.
          if (!each.empty() && g.you.since_hit < 6 && (std::hypot(g.you.vx, g.you.vz) > .3f || g.you.alone || g.you.keys.forward != 0 || g.you.keys.right != 0)) each.back() += (1 - g.you.legs()) * Player::STEP;
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::MADE_IT) return;
          (void)w, (void)high;
          const auto at = h.board(each.empty() ? 170 : 300);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          const float gone = std::accumulate(each.begin(), each.end(), 0.f);
          if (each.empty()) {
            h.write(h.bold, "Nobody", x + 22, y + 28, 52, Hud::CHALK);
            h.write(h.plain, "touched you the whole way", x + 22, y + 98, 30, Hud::SOFT);
            return;
          }
          h.write(h.bold, std::format("{} {}", each.size(), each.size() == 1 ? "bump" : "bumps"), x + 22, y + 24, 52, Hud::CHALK);
          h.write(h.plain, std::format("about {:.1f} seconds gone", gone), x + 22, y + 92, 32, Hud::ALERT);
          const float room = wide - 44, slot = room / static_cast<float>(each.size()), foot = y + 252, most = std::max(.2f, *std::max_element(each.begin(), each.end()));
          for (size_t i = 0; i < each.size(); i++) {
            const float tall = std::max(10.f, 92 * each[i] / most);
            h.box(x + 22 + slot * static_cast<float>(i) + 4, foot - tall, std::min(58.f, slot - 8), tall, Hud::ALERT);
            const std::string much = std::format("{:.1f}", each[i]);
            h.write(h.plain, much, x + 22 + slot * static_cast<float>(i) + 4, foot + 8, 24, Hud::SOFT);
          }
          h.box(x + 22, foot, room, 3, {160, 160, 156, 255});
        },
}};

}  // namespace bumps_cost_you

#pragma once
// The station clock, next to your train's board. The 7:05 means more when you can watch 7:04
// turn into it.

namespace station_clock {

inline Idea idea{{
    .name = "station_clock",
    .about = "the time of day, beside your train's board",
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.state != Trip::WALKING) return;
          const FloorPlan &plan = *g.floor;
          const std::string toward = g.trip.boards < 0 ? plan.goals[g.trip.to].label : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)].toward;
          const float x = 36 + h.wide(h.bold, toward, 46) + 142 + 8;
          const int now = static_cast<int>(std::floor(7 * 3600 + 5 * 60 - g.trip.leaves + g.trip.clock));
          const std::string hm = std::format("{}:{:02}", now / 3600 % 12 == 0 ? 12 : now / 3600 % 12, now / 60 % 60), sec = std::format(":{:02}", now % 60);
          h.box(x, 36, 190, 112, Hud::BOARD), h.box(x, 42, 190, 3, Hud::CHALK);
          h.write(h.bold, hm, x + 20, 58, 56, Hud::CHALK);
          h.write(h.plain, sec, x + 20 + h.wide(h.bold, hm, 56) + 4, 78, 32, Hud::SOFT);
          h.write(h.plain, std::ranges::find(g.floor->zones, "hall42") != g.floor->zones.end() ? "Times Sq" : "Union Sq", x + 20, 114, 24, Hud::FAR);
        },
}};

}  // namespace station_clock

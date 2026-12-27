#pragma once
// Restart still asks nothing. It just leaves a small board saying how the try was going when you
// gave up on it, while you read where to go this time.

namespace restart_recap {

std::string how, where;
bool have = false;

inline Idea idea{{
    .name = "restart_recap",
    .about = "a restart says how the last try was going",
    .keys =
        [](Game &g) {
          if (!graphics::is_key_pressed(raylib::KEY_R) || g.trip.state != Trip::WALKING || g.trip.lasted() < 4 || g.watching) return;
          how = std::format("{} in, {:.0f} m to go", Hud::timer(g.trip.lasted()), std::min(999.f, g.splits.left));
          where = g.splits.gates.empty() ? "before the first gate" : g.floor->places[static_cast<size_t>(g.splits.gates.back().place)];
          where += std::format("   {} {}", g.you.hits, g.you.hits == 1 ? "bump" : "bumps");
          if (g.to_beat.over && g.splits.looked >= 0) how += std::format("   {:+.1f}", g.splits.off);
          have = true;
        },
    .hud =
        [](Game &g, Hud &h, float, float high) {
          if (!have || g.trip.state != Trip::RIDING) return;
          (void)high;
          const auto at = h.board(150);
          if (!at) return;
          h.write(h.plain, "The try you gave up", at->x + 22, at->y + 18, 27, Hud::FAR);
          h.write(h.bold, how, at->x + 22, at->y + 52, 34, Hud::CHALK);
          h.label(*g.floor, where, at->x + 22, at->y + 104, 28, Hud::SOFT);
        },
}};

}  // namespace restart_recap

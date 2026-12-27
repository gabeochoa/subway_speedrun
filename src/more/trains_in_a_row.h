#pragma once
// Trains made in a row, across seeds. The card board keeps it small: a streak is a reason for
// one more trip, not a reason to feel bad about a missed one.

namespace trains_in_a_row {

int streak = 0, best = 0;
bool put_away = false, have = false;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "streak.txt"; }

inline Idea idea{{
    .name = "trains_in_a_row",
    .about = "trains you have made in a row",
    .start =
        [](Game &) {
          put_away = false, streak = best = 0;
          std::ifstream(shelf()) >> streak >> best;
        },
    .step =
        [](Game &g) {
          if (put_away || g.trip.state < Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          put_away = have = true;
          streak = g.trip.state == Trip::MADE_IT && !g.trip.missed ? streak + 1 : 0;
          best = std::max(best, streak);
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream(shelf()) << streak << ' ' << best << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (!have || g.trip.state < Trip::MADE_IT || best < 2) return;
          (void)w, (void)high;
          const auto at = h.board(210);
          if (!at) return;
          const float x = at->x, y = at->y;
          if (streak > 0) {
            h.write(h.bold, std::format("{} in a row", streak), x + 22, y + 26, 56, Hud::CHALK);
            h.write(h.plain, streak == best && streak > 1 ? "your longest streak yet" : std::format("longest so far, {}", best), x + 22, y + 102, 30, Hud::SOFT);
            for (int i = 0; i < std::min(streak, 12); i++) h.box(x + 22 + static_cast<float>(i) * 30, y + 158, 20, 20, {28, 160, 98, 255});
          } else {
            h.write(h.bold, "Streak over", x + 22, y + 26, 48, Hud::CHALK);
            h.write(h.plain, std::format("longest so far, {}", best), x + 22, y + 98, 30, Hud::SOFT);
          }
        },
}};

}  // namespace trains_in_a_row

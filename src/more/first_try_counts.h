#pragma once
// Today's trip keeps your first try apart, because that is the one that counts. You can play it
// all day after that, and the board shows both.
#include <ctime>

namespace first_try_counts {

std::string today() {
  const std::time_t t = std::time(nullptr);
  char words[32];
  std::strftime(words, sizeof(words), "%b%d%y", std::localtime(&t));
  return Seed::clean(words);
}
float first = 0, best = 0;
int tries = 0;
bool put_away = false;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "first-try.txt"; }

inline Idea idea{{
    .name = "first_try_counts",
    .about = "today's trip keeps your first try apart",
    .start =
        [](Game &) {
          put_away = false, first = best = 0, tries = 0;
          std::ifstream f(shelf());
          std::string day;
          if (f >> day >> first >> best >> tries && day != today()) first = best = 0, tries = 0;
        },
    .step =
        [](Game &g) {
          if (g.options.seed.name != today() || g.trip.state != Trip::MADE_IT || !g.counts() || put_away) return;
          put_away = true, tries++;
          if (!first) first = g.trip.time;
          best = best ? std::min(best, g.trip.time) : g.trip.time;
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream(shelf()) << today() << ' ' << first << ' ' << best << ' ' << tries << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.options.seed.name != today()) return;
          const auto at = h.board(first ? 210 : 120);
          if (!at) return;
          h.write(h.bold, "Today's trip", at->x + 22, at->y + 20, 38, Hud::CHALK);
          if (!first) return void(h.write(h.plain, "This first try counts", at->x + 22, at->y + 76, 28, {246, 190, 40, 255}));
          h.write(h.plain, "counts", at->x + 22, at->y + 82, 27, Hud::FAR);
          h.write(h.bold, Hud::timer(first), at->x + 170, at->y + 74, 44, {246, 190, 40, 255});
          h.write(h.plain, "your best since", at->x + 22, at->y + 140, 27, Hud::FAR);
          h.write(h.bold, Hud::timer(best), at->x + 240, at->y + 132, 36, Hud::CHALK);
          h.write(h.plain, std::format("{} tries today", tries), at->x + 22, at->y + 178, 24, Hud::FAR);
        },
}};

}  // namespace first_try_counts

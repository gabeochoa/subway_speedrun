#pragma once
// The last four weeks of daily trips, a square a day. F8 shows which days you played and what
// medal each one gave you.
#include <ctime>

namespace calendar_of_days {

std::map<std::string, int> days;
bool showing = false, put_away = false;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "days.txt"; }
std::string spelled(std::time_t t, const char *how) {
  char words[32];
  std::strftime(words, sizeof(words), how, std::localtime(&t));
  return words;
}
std::string seed_of(std::time_t t) { return Seed::clean(spelled(t, "%b%d%y")); }

inline Idea idea{{
    .name = "calendar_of_days",
    .about = "F8 shows the last four weeks of daily trips",
    .start =
        [](Game &) {
          days.clear(), put_away = false;
          std::ifstream f(shelf());
          for (std::string day; f >> day;) f >> days[day];
        },
    .step =
        [](Game &g) {
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || g.options.seed.name != seed_of(std::time(nullptr))) return;
          if (g.trip.perfect == 0 && g.trip.lasted() < g.trip.time + 8) return;
          put_away = true;
          days[spelled(std::time(nullptr), "%Y-%m-%d")] = g.trip.perfect > 0 ? static_cast<int>(g.trip.medal()) : 1;
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          for (const auto &[day, medal] : days) f << day << ' ' << medal << '\n';
        },
    .keys = [](Game &) { showing ^= graphics::is_key_pressed(raylib::KEY_F8); },
    .hud =
        [](Game &, Hud &h, float, float) {
          if (!showing) return;
          static constexpr raylib::Color COLOR[] = {{70, 70, 68, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
          const auto at = h.board(430);
          if (!at) return;
          h.write(h.bold, "Daily trips", at->x + 22, at->y + 20, 40, Hud::CHALK);
          h.write(h.plain, "the last four weeks    F8 close", at->x + 22, at->y + 76, 25, Hud::FAR);
          const std::time_t today = std::time(nullptr);
          for (int i = 0; i < 28; i++) {
            const std::time_t t = today - static_cast<std::time_t>(27 - i) * 86400;
            const float x = at->x + 24 + static_cast<float>(i % 7) * 52, y = at->y + 130 + static_cast<float>(i / 7) * 62;
            const auto it = days.find(spelled(t, "%Y-%m-%d"));
            h.box(x, y, 44, 44, it == days.end() ? raylib::Color{42, 42, 44, 255} : COLOR[std::clamp(it->second, 0, 4)]);
            if (i == 27) h.box(x - 3, y - 3, 50, 3, Hud::CHALK), h.box(x - 3, y + 44, 50, 3, Hud::CHALK);
            const std::string day = spelled(t, "%d");
            h.write(h.bold, day, x + 22 - h.wide(h.bold, day, 24) / 2, y + 10, 24, it == days.end() ? Hud::FAR : raylib::Color{13, 13, 14, 255});
          }
          h.write(h.plain, spelled(today, "today is %A, %b %d"), at->x + 22, at->y + 386, 26, Hud::SOFT);
        },
}};

}  // namespace calendar_of_days

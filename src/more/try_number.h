#pragma once
// Which try this is on this seed today, in small writing under the seed itself.
#include <ctime>

namespace try_number {

int tries = 0;
bool counted = false;

std::string today() {
  const std::time_t t = std::time(nullptr);
  char words[16];
  std::strftime(words, sizeof(words), "%Y-%m-%d", std::localtime(&t));
  return words;
}
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "tries.txt"; }

// One line a seed a day. Yesterday's lines go when the file is next written.
void count(const std::string &seed) {
  std::vector<std::tuple<std::string, std::string, int>> lines;
  std::ifstream in(shelf());
  for (std::string day, name; in >> day >> name;) {
    int n = 0;
    in >> n;
    if (day == today()) lines.push_back({day, name, n});
  }
  tries = 1;
  for (auto &[day, name, n] : lines)
    if (name == seed) tries = ++n;
  if (tries == 1) lines.push_back({today(), seed, 1});
  std::error_code failed;
  std::filesystem::create_directories(shelf().parent_path(), failed);
  std::ofstream out(shelf());
  for (const auto &[day, name, n] : lines) out << day << ' ' << name << ' ' << n << '\n';
}

inline Idea idea{{
    .name = "try_number",
    .about = "which try this is on this seed today",
    .start = [](Game &) { tries = 0, counted = false; },
    .step =
        [](Game &g) {
          if (counted || g.trip.state != Trip::WALKING || g.watching || !g.counts()) return;
          if (!g.by_hand && !g.options.scripted) return void(counted = true);
          counted = true;
          count(g.options.seed.name);
        },
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (!tries || g.trip.state == Trip::RIDING || (g.trip.state != Trip::WALKING && w < 1460)) return;
          const float x = w - 36 - 460 - 154, top = w < 1500 ? 214 : 36;
          h.box(x, top, 146, 84, Hud::BOARD), h.box(x, top + 6, 146, 3, Hud::CHALK);
          h.write(h.bold, std::format("Try {}", tries), x + 18, top + 14, 40, Hud::CHALK);
          h.write(h.plain, "today", x + 18, top + 56, 24, Hud::FAR);
        },
}};

}  // namespace try_number

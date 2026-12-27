#pragma once
// Three letters, the way an arcade cabinet asked for them, and a table of the ten best runs on
// this seed on this Mac. Arrows pick the letters, so nothing fights the game's own keys.

namespace three_letters {

std::string initials;
std::string picking = "AAA";
int at_letter = 0;
std::vector<std::pair<std::string, float>> table;
bool put_away = false;
std::string seed;
std::filesystem::path who() { return Tape::shelf("any").parent_path().parent_path() / "letters.txt"; }
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".table"); }

void save_table() {
  std::error_code failed;
  std::filesystem::create_directories(shelf().parent_path(), failed);
  std::ofstream f(shelf());
  for (const auto &[name, t] : table) f << name << ' ' << t << '\n';
}
void add(Game &g) {
  if (put_away || initials.empty()) return;
  put_away = true;
  table.push_back({initials, g.trip.time});
  std::ranges::sort(table, {}, &std::pair<std::string, float>::second);
  if (table.size() > 10) table.resize(10);
  save_table();
}

inline Idea idea{{
    .name = "three_letters",
    .about = "three letters and a table for this seed",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, table.clear(), put_away = false, initials.clear();
          std::ifstream(who()) >> initials;
          std::ifstream f(shelf());
          for (std::string name; f >> name;) {
            float t = 0;
            f >> t, table.push_back({name, t});
          }
        },
    .step = [](Game &g) { if (g.trip.state == Trip::MADE_IT && !g.watching && g.counts()) add(g); },
    .keys =
        [](Game &g) {
          if (g.trip.state != Trip::MADE_IT || !initials.empty()) return;
          if (graphics::is_key_pressed(raylib::KEY_LEFT)) at_letter = (at_letter + 2) % 3;
          if (graphics::is_key_pressed(raylib::KEY_RIGHT)) at_letter = (at_letter + 1) % 3;
          if (graphics::is_key_pressed(raylib::KEY_UP)) picking[static_cast<size_t>(at_letter)] = picking[static_cast<size_t>(at_letter)] == 'Z' ? 'A' : static_cast<char>(picking[static_cast<size_t>(at_letter)] + 1);
          if (graphics::is_key_pressed(raylib::KEY_DOWN)) picking[static_cast<size_t>(at_letter)] = picking[static_cast<size_t>(at_letter)] == 'A' ? 'Z' : static_cast<char>(picking[static_cast<size_t>(at_letter)] - 1);
          if (graphics::is_key_pressed(raylib::KEY_ENTER)) {
            initials = picking;
            std::error_code failed;
            std::filesystem::create_directories(who().parent_path(), failed);
            std::ofstream(who()) << initials << '\n';
            add(g);
          }
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.state != Trip::MADE_IT) return;
          const auto at = h.board(initials.empty() ? 260 : 430);
          if (!at) return;
          if (initials.empty()) {
            h.write(h.bold, "Your three letters", at->x + 22, at->y + 22, 38, Hud::CHALK);
            for (int i = 0; i < 3; i++) {
              const float x = at->x + 72 + static_cast<float>(i) * 92;
              h.box(x, at->y + 92, 76, 92, i == at_letter ? Hud::CHALK : raylib::Color{52, 52, 54, 255});
              const std::string one = picking.substr(static_cast<size_t>(i), 1);
              h.write(h.bold, one, x + 38 - h.wide(h.bold, one, 64) / 2, at->y + 106, 64, i == at_letter ? raylib::Color{13, 13, 14, 255} : Hud::CHALK);
            }
            h.write(h.plain, "arrows pick    Enter keeps them", at->x + 22, at->y + 214, 26, Hud::FAR);
            return;
          }
          h.write(h.bold, std::format("Best on {}", seed), at->x + 22, at->y + 20, 38, Hud::CHALK);
          float y = at->y + 92;
          for (size_t i = 0; i < table.size(); i++, y += 34) {
            const bool mine = std::fabs(table[i].second - g.trip.time) < .005f;
            h.write(h.bold, std::format("{}.", i + 1), at->x + 22, y, 28, Hud::FAR);
            h.write(h.bold, table[i].first, at->x + 76, y, 30, mine ? Hud::CHALK : Hud::SOFT);
            const std::string t = Hud::timer(table[i].second);
            h.write(h.bold, t, at->x + Hud::BOARD_WIDE - 22 - h.wide(h.bold, t, 30), y, 30, mine ? Hud::CHALK : Hud::SOFT);
          }
        },
}};

}  // namespace three_letters

#pragma once
// The best time your own stretches add up to, shown before the doors open on a seed you have
// finished before. Once you are running, the clock and the splits are enough.

namespace best_possible {

Splits::Legs legs;
std::vector<int> route;
float best = 0;
size_t seen = 0;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".possible"); }

void save() {
  std::error_code failed;
  std::filesystem::create_directories(shelf().parent_path(), failed);
  std::ofstream f(shelf());
  f << best;
  for (int place : route) f << ' ' << place;
  f << "\nlegs\n";
  for (const auto &[leg, t] : legs) f << leg.first << ' ' << leg.second << ' ' << t << '\n';
}

inline Idea idea{{
    .name = "best_possible",
    .about = "the best time your stretches add up to, before the doors open",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, legs.clear(), route.clear(), best = 0, seen = 0, put_away = false;
          std::ifstream f(shelf());
          std::string line;
          if (std::getline(f, line)) {
            std::istringstream in(line);
            in >> best;
            for (int place; in >> place;) route.push_back(place);
          }
          std::getline(f, line);
          for (int a, b; f >> a >> b;) f >> legs[{a, b}];
        },
    .step =
        [](Game &g) {
          if (Setting *p = Setting::find("practice_mode"); p && *p > 0) return;  // practice runs never count
          if (g.watching || !g.counts()) return;
          while (seen < g.splits.gates.size()) {
            const Splits::Gate &gate = g.splits.gates[seen];
            const Splits::Gate before = seen ? g.splits.gates[seen - 1] : Splits::Gate{g.splits.from};
            seen++;
            const auto key = std::pair{before.place, gate.place};
            if (gate.time > before.time && (!legs.contains(key) || gate.time - before.time < legs[key])) legs[key] = gate.time - before.time, save();
          }
          if (put_away || g.trip.state != Trip::MADE_IT || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          if (best == 0 || g.trip.time < best) {
            best = g.trip.time, route = {g.splits.from};
            for (const Splits::Gate &gate : g.splits.gates) route.push_back(gate.place);
            save();
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (g.trip.state != Trip::RIDING || route.size() < 2 || g.watching) return;  // the beginning, and only a seed played before
          float possible = 0;
          for (size_t i = 0; i + 1 < route.size(); i++) {
            const auto it = legs.find({route[i], route[i + 1]});
            if (it == legs.end()) return;
            possible += it->second;
          }
          // The board column when there is room beside the sign, and the clear corner over it when there is not.
          const auto board = w < 1460 ? std::optional<raylib::Vector2>(raylib::Vector2{36, 36}) : h.board(84);
          if (!board) return;
          if (w < 1460) h.box(board->x, board->y, Hud::BOARD_WIDE, 84, Hud::BOARD);
          h.box(board->x, board->y, Hud::BOARD_WIDE, 5, {246, 190, 40, 255});
          h.write(h.plain, "Best possible", board->x + 22, board->y + 16, 28, Hud::SOFT);
          h.write(h.bold, Hud::timer(possible), board->x + 22, board->y + 42, 38, Hud::CHALK);
          const std::string yours = "your best  " + Hud::timer(best);
          if (best > 0) h.write(h.plain, yours, board->x + Hud::BOARD_WIDE - 22 - h.wide(h.plain, yours, 27), board->y + 50, 27, Hud::FAR);
        },
}};

}  // namespace best_possible

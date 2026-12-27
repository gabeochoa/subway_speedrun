#pragma once
// A gold leg deserves a word when it happens, not only a color you might notice later. The notice
// says how much faster that stretch was than you have ever done it.

namespace best_leg_notice {

Splits::Legs legs;
size_t seen = 0;
std::string words;
float until = -1;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".legs"); }

inline Idea idea{{
    .name = "best_leg_notice",
    .about = "a notice when a stretch is your fastest yet",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, legs.clear(), seen = 0, until = -1;
          std::ifstream f(shelf());
          for (int a, b; f >> a >> b;) f >> legs[{a, b}];
        },
    .step =
        [](Game &g) {
          if (g.watching || !g.counts()) return;
          while (seen < g.splits.gates.size()) {
            const Splits::Gate &gate = g.splits.gates[seen];
            const Splits::Gate before = seen ? g.splits.gates[seen - 1] : Splits::Gate{g.splits.from};
            seen++;
            if (before.place < -1 || gate.time <= before.time) continue;
            const auto key = std::pair{before.place, gate.place};
            const float took = gate.time - before.time;
            if (const auto it = legs.find(key); it != legs.end() && took < it->second - .05f && gate.place >= 0) {
              words = std::format("Fastest to {} yet, by {:.1f} s", g.floor->places[static_cast<size_t>(gate.place)], it->second - took);
              until = g.trip.clock + 3;
            }
            if (!legs.contains(key) || took < legs[key]) {
              legs[key] = took;
              std::error_code failed;
              std::filesystem::create_directories(shelf().parent_path(), failed);
              std::ofstream f(shelf());
              for (const auto &[leg, t] : legs) f << leg.first << ' ' << leg.second << ' ' << t << '\n';
            }
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (g.trip.clock > until || g.trip.state != Trip::WALKING) return;
          const float wide = h.label(*g.floor, words, 0, 0, 30, Hud::CHALK, false) + 52, x = w / 2 - wide / 2;
          h.box(x, 202, wide, 66, Hud::BOARD), h.box(x, 202, wide, 6, {246, 190, 40, 255});
          h.label(*g.floor, words, x + 26, 222, 30, Hud::CHALK);
        },
}};

}  // namespace best_leg_notice

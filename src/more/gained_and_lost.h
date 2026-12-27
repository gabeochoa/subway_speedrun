#pragma once
// Where the time went, as one strip at the top right at the end, under the splits. Green is a stretch where you
// were gaining on your best run, red is where it was getting away from you.

namespace gained_and_lost {

Splits old;
float old_time = 0;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".marks"); }

inline Idea idea{{
    .name = "gained_and_lost",
    .about = "where you gained and lost, at the top right at the end",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, old = {}, old_time = 0, put_away = false;
          std::ifstream f(shelf());
          f >> old_time;
          for (float left, t; f >> left >> t;) old.marks.push_back({left, t});
          old.over = old_time > 0 && old.marks.size() > 20;
        },
    .step =
        [](Game &g) {
          if (Setting *p = Setting::find("practice_mode"); p && *p > 0) return;  // practice runs never count
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          if (old_time > 0 && old_time <= g.trip.time) return;
          std::error_code failed;  // the board keeps comparing with the run this one beat
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          f << g.trip.time << '\n';
          for (const Splits::Mark &m : g.splits.marks) f << m.left << ' ' << m.time << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::MADE_IT || !old.over || g.splits.marks.size() < 20) return;
          (void)high;
          // Under however many splits the clock is showing, so the two boards read as one column.
          // A narrow window has no clock at the end, so there it takes its turn with the other boards.
          const std::vector<Splits::Gate> ahead = g.to_beat.ahead_of(g.splits);
          const size_t total = g.splits.gates.size() + ahead.size(), skip = total > 9 ? std::min(g.splits.gates.size(), total - 9) : 0;
          const float rows = static_cast<float>(g.splits.gates.size() - skip + ahead.size());
          const auto at = w >= 1460 ? std::optional<raylib::Vector2>(raylib::Vector2{w - 36 - 460, 36 + 84 + rows * 42 + 14}) : h.board(170);
          if (!at) return;
          const float x = at->x, wide = w >= 1460 ? 460.f : Hud::BOARD_WIDE, y = at->y;
          if (w >= 1460) h.box(x, y, wide, 170, Hud::BOARD), h.box(x, y + 8, wide, 3, Hud::CHALK);
          h.write(h.bold, "Against your best", x + 20, y + 20, 34, Hud::CHALK);
          const bool colorblind = Setting::find("colorblind") && *Setting::find("colorblind") > 0;
          const raylib::Color gain = colorblind ? raylib::Color{74, 178, 255, 255} : raylib::Color{52, 214, 104, 255}, lose = colorblind ? raylib::Color{255, 156, 36, 255} : raylib::Color{255, 84, 66, 255};
          const auto &marks = g.splits.marks;
          const float began = marks.front().time, span = std::max(1.f, g.trip.time - began);
          for (size_t i = 0; i + 4 < marks.size(); i += 4) {
            const float a = old.lead(marks[i].left, marks[i].time), b = old.lead(marks[i + 4].left, marks[i + 4].time);
            const float from = x + 20 + (wide - 40) * (marks[i].time - began) / span, to = x + 20 + (wide - 40) * std::min(1.f, (marks[i + 4].time - began) / span);
            const raylib::Color c = b < a - .012f ? gain : b > a + .012f ? lose : raylib::Color{116, 116, 112, 255};
            h.box(from, y + 82, std::max(2.f, to - from), 28, c);
          }
          h.write(h.plain, colorblind ? "blue, gaining" : "green, gaining", x + 20, y + 126, 26, gain);
          h.write(h.plain, colorblind ? "orange, losing" : "red, losing", x + wide / 2 + 20, y + 126, 26, lose);
        },
}};

}  // namespace gained_and_lost

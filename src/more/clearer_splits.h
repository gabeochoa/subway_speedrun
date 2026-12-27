#pragma once
// Blue and orange splits, with a shape as well as a color. Ahead and behind should not depend on
// telling red from green at a glance while you are running through a crowd.

namespace clearer_splits {

Splits own;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".splits"); }

inline Idea idea{{
    .name = "colorblind",
    .about = "Blue and orange splits, with a shape as well as a color",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, own = {}, put_away = false;
          std::ifstream f(shelf());
          f >> own.from;
          std::string word;
          f >> word;
          for (int place; f >> place && place != 999;) {
            Splits::Gate gate{place};
            f >> gate.time >> gate.left, own.gates.push_back(gate), own.been.set(static_cast<size_t>(std::max(0, place)));
          }
          for (float left, t; f >> left >> t;) own.marks.push_back({left, t});
          own.over = own.gates.size() > 1 && own.marks.size() > 20;
          if (own.over && !g.to_beat.over) g.to_beat = own;
        },
    .step =
        [](Game &g) {
          if (Setting *p = Setting::find("practice_mode"); p && *p > 0) return;  // practice runs never count
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          if (own.over && !own.gates.empty() && own.gates.back().time <= g.trip.time) return;
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          f << g.splits.from << "\ngates\n";
          for (const Splits::Gate &gate : g.splits.gates) f << gate.place << ' ' << gate.time << ' ' << gate.left << '\n';
          f << "999\n";
          for (const Splits::Mark &m : g.splits.marks) f << m.left << ' ' << m.time << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (g.trip.state == Trip::RIDING || !g.to_beat.over || (g.trip.state >= Trip::MADE_IT && w < 1460)) return;  // a narrow end screen has no clock to recolour
          const float x = w - 36 - 460, edge = w - 54, top = w < 1500 ? 214 : 36;
          const raylib::Color ahead{74, 178, 255, 255}, behind{255, 156, 36, 255};
          auto told = [&](float off, float y, bool gold, raylib::Color back = {13, 13, 14, 255}) {
            h.box(edge - 196, y + 2, 88, 38, back);
            const raylib::Color c = gold ? raylib::Color{246, 190, 40, 255} : off < 0 ? ahead : behind;
            const float cx = edge - 182, cy = y + 21;
            if (off < 0) raylib::DrawTriangle({cx * h.u, (cy - 10) * h.u}, {(cx - 10) * h.u, (cy + 8) * h.u}, {(cx + 10) * h.u, (cy + 8) * h.u}, c);
            else raylib::DrawTriangle({cx * h.u, (cy + 10) * h.u}, {(cx + 10) * h.u, (cy - 8) * h.u}, {(cx - 10) * h.u, (cy - 8) * h.u}, c);
            h.write(h.bold, Hud::behind(off), edge - 112 - h.wide(h.bold, Hud::behind(off), 28), y + 7, 28, c);
          };
          const std::vector<Splits::Gate> next = g.to_beat.ahead_of(g.splits);
          const bool quiet = g.trip.state == Trip::WALKING && Setting::find("quiet_screen") && *Setting::find("quiet_screen") > 0;
          size_t skip = quiet ? (g.splits.gates.empty() ? 0 : g.splits.gates.size() - 1) : g.splits.gates.size() + next.size() > 9 ? std::min(g.splits.gates.size(), g.splits.gates.size() + next.size() - 9) : 0;
          float y = top + 84;
          if (g.splits.looked >= 0) {  // and the clock itself
            const std::string now = Hud::timer(std::max(0.f, g.trip.state >= Trip::MADE_IT ? g.trip.time : g.trip.lasted()));
            h.box(edge - h.wide(h.bold, now, 64) - 8, top + 8, h.wide(h.bold, now, 64) + 16, 72, {13, 13, 14, 255});
            h.write(h.bold, now, edge - h.wide(h.bold, now, 64), top + 12, 64, g.splits.off < 0 ? ahead : behind);
          }
          (void)x;
          for (; skip < g.splits.gates.size(); skip++, y += 42)
            if (g.splits.gates[skip].raced) told(g.splits.gates[skip].off, y, g.splits.gates[skip].gold);
          if (!quiet && !next.empty() && g.trip.state == Trip::WALKING && g.splits.looked >= 0) told(g.splits.off, y, false, {38, 62, 116, 240});
        },
    .usual = 0,
}};

}  // namespace clearer_splits

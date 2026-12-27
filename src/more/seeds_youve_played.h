#pragma once
// J is the list of trips you have finished: the seed, your best time on it, and the medal that
// time earned. Type one back in with T when you want another go at it.

namespace seeds_youve_played {

struct Row { std::string seed; float best; int medal, trips; };
std::vector<Row> rows;
bool showing = false, put_away = false;

std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "seeds.txt"; }
void load() {
  rows.clear();
  std::ifstream f(shelf());
  for (Row r; f >> r.seed >> r.best >> r.medal >> r.trips;) rows.push_back(r);
}
void save() {
  std::error_code failed;
  std::filesystem::create_directories(shelf().parent_path(), failed);
  std::ofstream f(shelf());
  for (const Row &r : rows) f << r.seed << ' ' << r.best << ' ' << r.medal << ' ' << r.trips << '\n';
}

inline Idea idea{{
    .name = "seeds_youve_played",
    .about = "J lists the trips you have finished",
    .start = [](Game &) { put_away = false, load(); },
    .step =
        [](Game &g) {
          // Wait a little for the perfect run, because the medal is measured against it.
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          if (g.trip.perfect == 0 && g.trip.lasted() < g.trip.time + 8) return;
          put_away = true;
          const std::string seed = g.options.seed.name;
          auto it = std::ranges::find_if(rows, [&](const Row &r) { return r.seed == seed; });
          Row r = it == rows.end() ? Row{seed, g.trip.time, 0, 0} : *it;
          if (it != rows.end()) rows.erase(it);
          r.trips++;
          if (g.trip.time <= r.best) r.best = g.trip.time, r.medal = g.trip.perfect > 0 ? static_cast<int>(g.trip.medal()) : 1;
          rows.insert(rows.begin(), r);
          save();
        },
    .keys = [](Game &) { showing ^= graphics::is_key_pressed(raylib::KEY_J); },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          (void)g;
          if (!showing) return;
          static constexpr const char *NAME[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
          static constexpr raylib::Color COLOR[] = {{110, 110, 106, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
          (void)w, (void)high;
          const auto at = h.board(620);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          h.write(h.bold, "Trips finished", x + 22, y + 22, 40, Hud::CHALK);
          h.write(h.plain, "J close   T type one in", x + 22, y + 78, 26, Hud::FAR);
          if (rows.empty()) h.write(h.plain, "Nothing yet.", x + 22, y + 150, 30, Hud::SOFT);
          float row = y + 136;
          for (size_t i = 0; i < std::min<size_t>(rows.size(), 7); i++, row += 68) {
            const Row &r = rows[i];
            if (i % 2) h.box(x + 10, row - 8, wide - 20, 68, {30, 30, 32, 255});
            h.box(x + 22, row + 3, 24, 24, COLOR[std::clamp(r.medal, 0, 4)]);
            h.write(h.bold, r.seed, x + 62, row, 32, Hud::CHALK);
            const std::string best = Hud::timer(r.best);
            h.write(h.bold, best, x + wide - 22 - h.wide(h.bold, best, 34), row - 2, 34, Hud::CHALK);
            h.write(h.plain, std::format("{}   {} {}", NAME[std::clamp(r.medal, 0, 4)], r.trips, r.trips == 1 ? "finish" : "finishes"), x + 62, row + 34, 24, Hud::FAR);
          }
        },
}};

}  // namespace seeds_youve_played

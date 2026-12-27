#pragma once
// The last ten times you finished this trip, as small bars beside the card. One more go is easier
// to say yes to when you can see the bars getting shorter.

namespace last_ten_tries {

std::vector<float> times;
bool put_away = false;
std::string seed;
std::filesystem::path shelf() { return Tape::shelf(seed).replace_extension(".tries"); }

inline Idea idea{{
    .name = "last_ten_tries",
    .about = "your last ten times on this trip, as bars",
    .start =
        [](Game &g) {
          seed = g.options.seed.name, times.clear(), put_away = false;
          std::ifstream f(shelf());
          for (float t; f >> t;) times.push_back(t);
          if (times.size() > 10) times.erase(times.begin(), times.end() - 10);
        },
    .step =
        [](Game &g) {
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          times.push_back(g.trip.time);
          if (times.size() > 10) times.erase(times.begin(), times.end() - 10);
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          for (float t : times) f << t << '\n';
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::MADE_IT || times.size() < 2) return;
          (void)w, (void)high;
          const auto at = h.board(300);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          h.write(h.bold, "This trip", x + 22, y + 24, 36, Hud::CHALK);
          const std::string count = std::format("last {}", times.size());
          h.write(h.plain, count, x + wide - 22 - h.wide(h.plain, count, 27), y + 32, 27, Hud::FAR);
          const float most = *std::max_element(times.begin(), times.end()), best = *std::min_element(times.begin(), times.end());
          const float room = wide - 44, each = room / static_cast<float>(times.size()), foot = y + 238;
          for (size_t i = 0; i < times.size(); i++) {
            const float tall = std::max(14.f, 150 * times[i] / most), bx = x + 22 + each * static_cast<float>(i);
            const bool now = i + 1 == times.size();
            h.box(bx + 3, foot - tall, each - 6, tall, now ? Hud::CHALK : raylib::Color{104, 104, 100, 255});
            if (times[i] == best) h.box(bx + 3, foot - tall - 10, each - 6, 6, {246, 190, 40, 255});
          }
          h.box(x + 22, foot, room, 3, {160, 160, 156, 255});
          h.write(h.plain, "earlier", x + 22, foot + 12, 25, Hud::FAR);
          const std::string now = "this one";
          h.write(h.bold, now, x + wide - 22 - h.wide(h.bold, now, 25), foot + 12, 25, Hud::CHALK);
        },
}};

}  // namespace last_ten_tries

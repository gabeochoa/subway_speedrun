#pragma once
// O is everything, kept for ever: the trips, the distance, the stairs and the people, added up
// across every seed you have ever walked.
#include <unordered_set>

namespace all_your_trips {

struct Totals { float trips = 0, made = 0, metres = 0, steps = 0, climbed = 0, people = 0, bumps = 0, seconds = 0; } all;
float metres = 0, climbed = 0, last_x = 0, last_z = 0, last_y = 0, look = 0;
std::unordered_set<float> passed;
bool first = true, put_away = false, showing = false;

std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "all_trips.txt"; }

inline Idea idea{{
    .name = "all_your_trips",
    .about = "O shows all your trips in numbers",
    .start =
        [](Game &) {
          metres = climbed = look = 0, passed.clear(), first = true, put_away = false, all = {};
          std::ifstream f(shelf());
          f >> all.trips >> all.made >> all.metres >> all.steps >> all.climbed >> all.people >> all.bumps >> all.seconds;
        },
    .step =
        [](Game &g) {
          if (g.trip.state == Trip::WALKING) {
            const float y = g.floor->height(g.you.x, g.you.z);
            if (!first && std::hypot(g.you.x - last_x, g.you.z - last_z) < .2f) metres += std::hypot(g.you.x - last_x, g.you.z - last_z), climbed += std::max(0.f, y - last_y);
            first = false, last_x = g.you.x, last_z = g.you.z, last_y = y;
            if (g.trip.lasted() >= look) {
              look = g.trip.lasted() + .25f;
              for (size_t i = 0; i < g.crowd.x.size(); i++)
                if (std::hypot(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z) < 1.6f) passed.insert(g.crowd.luck[i]);
            }
            return;
          }
          if (put_away || g.trip.state < Trip::MADE_IT || g.watching || !g.counts() || metres < 5 || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          all.trips++, all.made += g.trip.state == Trip::MADE_IT, all.metres += metres, all.steps += g.you.steps, all.climbed += climbed;
          all.people += static_cast<float>(passed.size()), all.bumps += static_cast<float>(g.you.hits), all.seconds += g.trip.time;
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream(shelf()) << all.trips << ' ' << all.made << ' ' << all.metres << ' ' << all.steps << ' ' << all.climbed << ' ' << all.people << ' ' << all.bumps << ' ' << all.seconds << '\n';
        },
    .keys = [](Game &) { showing ^= graphics::is_key_pressed(raylib::KEY_O); },
    .hud =
        [](Game &, Hud &h, float w, float high) {
          if (!showing) return;
          (void)w, (void)high;
          const auto at = h.board(620);
          if (!at) return;
          const float wide = Hud::BOARD_WIDE, x = at->x, y = at->y;
          h.write(h.bold, "All your trips", x + 22, y + 22, 42, Hud::CHALK);
          h.write(h.plain, "O  close", x + 22, y + 80, 27, Hud::FAR);
          auto commas = [](float v) {
            std::string s = std::format("{:.0f}", v);
            for (int i = static_cast<int>(s.size()) - 3; i > 0; i -= 3) s.insert(static_cast<size_t>(i), ",");
            return s;
          };
          const std::vector<std::pair<std::string, std::string>> rows{
              {"Trips", commas(all.trips)}, {"Trains made", commas(all.made)}, {"Walked", commas(all.metres) + " m"}, {"Steps", commas(all.steps)},
              {"Climbed", commas(all.climbed) + " m"}, {"People passed", commas(all.people)}, {"Bumps", commas(all.bumps)}, {"Time racing", std::format("{:.0f} min", all.seconds / 60)},
          };
          float row = y + 146;
          for (const auto &[what, much] : rows) {
            h.write(h.plain, what, x + 22, row, 30, Hud::SOFT);
            h.write(h.bold, much, x + wide - 22 - h.wide(h.bold, much, 34), row - 3, 34, Hud::CHALK);
            row += 58;
          }
        },
}};

}  // namespace all_your_trips

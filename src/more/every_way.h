#pragma once
#include <unordered_set>
// F9 is the whole station as a page: every train that stops here and every way out, stamped
// when a trip has actually taken you to it.

namespace every_way {

std::unordered_set<std::string> stamped;
bool showing = false, put_away = false;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "every_way.txt"; }

inline Idea idea{{
    .name = "every_way",
    .about = "F9 lists every train and way out, stamped",
    .start =
        [](Game &) {
          stamped.clear(), put_away = false;
          std::ifstream f(shelf());
          for (std::string line; std::getline(f, line);) stamped.insert(line);
        },
    .step =
        [](Game &g) {
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching) return;
          put_away = true;
          stamped.insert(g.floor->goals[g.trip.to].name), stamped.insert(g.floor->goals[g.trip.from].name);
          std::error_code failed;
          std::filesystem::create_directories(shelf().parent_path(), failed);
          std::ofstream f(shelf());
          for (const std::string &s : stamped) f << s << '\n';
        },
    .keys = [](Game &) { showing ^= graphics::is_key_pressed(raylib::KEY_F9); },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (!showing) return;
          const auto at = h.board(762);
          if (!at) return;
          h.write(h.bold, "Every way", at->x + 22, at->y + 20, 40, Hud::CHALK);
          h.write(h.plain, std::format("{} of {} stamped    F9 close", stamped.size(), g.floor->goals.size()), at->x + 22, at->y + 74, 25, Hud::FAR);
          float y = at->y + 122;
          for (const Goal &goal : g.floor->goals) {
            if (y > at->y + 740) break;
            const bool have = stamped.contains(goal.name);
            if (goal.train >= 0) h.bullet(g.floor->trains[static_cast<size_t>(goal.train)].services[0], at->x + 40, y + 13, 15);
            else h.bullet({"", "#FFFFFF", "", "#000", "", ""}, at->x + 40, y + 13, 15);
            std::string name = goal.train >= 0 ? g.floor->trains[static_cast<size_t>(goal.train)].services[0].toward : goal.label;
            float size = 26;
            while (h.wide(h.plain, name, size) > 238) size -= 1;
            h.write(h.plain, name, at->x + 72, y, size, have ? Hud::CHALK : Hud::FAR);
            if (have) h.write(h.bold, "done", at->x + Hud::BOARD_WIDE - 72, y, 24, {28, 160, 98, 255});
            y += 27;
          }
        },
}};

}  // namespace every_way

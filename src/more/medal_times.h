#pragma once
// What each medal takes, on the sign in the middle while you are still reading where to go.
// Only on a trip finished at least once: the first time the station is the whole question,
// and a row of targets is just more to read. After that the sign grows a row along its bottom.

namespace medal_times {

bool finished = false;

inline Idea idea{{
    .name = "medal_times",
    .about = "the medal times, on the sign before the doors open",
    .start =
        [](Game &g) {
          // A best tape, or a try in the trip's history. Either means it was finished once.
          std::ifstream tape(Tape::shelf(g.options.seed.name), std::ios::binary);
          uint32_t mark = 0, n = 0;
          float seconds = 0;
          tape.read(reinterpret_cast<char *>(&mark), 4), tape.read(reinterpret_cast<char *>(&n), 4), tape.read(reinterpret_cast<char *>(&seconds), 4);
          finished = tape && mark == Tape::MARK && seconds > 0;
          std::ifstream history(Tape::shelf(g.options.seed.name).replace_extension(".history"));
          std::string word;
          int rules = 0, race = 0, tries = 0;
          if (history >> word >> rules >> race >> tries && word == "trips") finished |= tries > 0;
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (!finished || g.trip.state != Trip::RIDING || g.watching) return;
          static constexpr const char *NAME[] = {"Top time", "Gold", "Silver", "Bronze"};
          static constexpr raylib::Color COLOR[] = {{28, 160, 98, 255}, {246, 190, 40, 255}, {186, 196, 204, 255}, {196, 116, 60, 255}};
          // The sign the clock draws, measured the same way, so this row is its bottom edge and
          // not another board that happens to be near it.
          const FloorPlan &plan = *g.floor;
          const bool out_to = g.trip.boards < 0;
          const Service street{"", "#FFFFFF", "", "#000000", plan.goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
          const Service none{}, &from = g.trip.came < 0 ? none : plan.trains[static_cast<size_t>(g.trip.came)].services[static_cast<size_t>(g.trip.rode)];
          float size = 92;
          while (h.wide(h.bold, to.toward, size) + 190 > w - 120) size -= 2;
          float from_size = 44;
          const std::string walked = "You just walked in at " + plan.goals[g.trip.from].label;
          while (from_size > 26 && (g.trip.came < 0 ? h.wide(h.plain, walked, from_size) : h.wide(h.plain, "You are on the", from_size) + h.wide(h.bold, "to " + from.toward, from_size) + 110) > w - 180) from_size -= 2;
          const float bw = std::min(w - 120, std::max({h.wide(h.bold, to.toward, size) + 190, g.trip.came < 0 ? h.wide(h.plain, walked, from_size) + 20 : h.wide(h.plain, "You are on the", from_size) + h.wide(h.bold, "to " + from.toward, from_size) + 110, 700.f}));
          const float x = (w - bw) / 2 - 30, y = high * .33f + 262, wide = bw + 60;
          h.box(x, y, wide, 104, Hud::BOARD), h.box(x, y, wide, 3, {86, 88, 92, 255});
          for (int i = 0; i < 4; i++) {
            const float cx = x + 30 + static_cast<float>(i) * bw / 4;
            const Trip::Medal m = static_cast<Trip::Medal>(Trip::Top - i);
            const bool known = m == Trip::Bronze || g.trip.perfect > 0;
            h.box(cx, y + 20, 20, 20, COLOR[i]);
            h.write(h.plain, NAME[i], cx + 32, y + 17, 27, Hud::SOFT);
            h.write(h.bold, known ? Hud::timer(g.trip.needed(m)) : "...", cx, y + 50, known ? 40 : 28, known ? Hud::CHALK : Hud::FAR);
          }
          // In a narrow window the boards start under the sign, so they start under this row too.
          if (w < 1460) h.pages.down = std::max(h.pages.down, y + 118);
        },
}};

}  // namespace medal_times

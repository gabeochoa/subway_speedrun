#pragma once
// I chooses who the splits are racing: your best run, your last try, or the computer's perfect
// one. The last try is often the useful one, because it is the run you actually remember.

namespace compare_with {

Splits mine_best, last, perfect, house;
std::future<Splits> soon;
std::string whose;
int mode = 0;  // 0 best, 1 last try, 2 perfect
bool asked = false, put_away = false, have_house = false;
float until = -1;
std::string notice;

void race(Game &g, const Splits &target) {
  g.to_beat = target;
  for (Splits::Gate &gate : g.splits.gates) {
    gate.raced = true, gate.off = target.lead(gate.left, gate.time);
    for (const Splits::Gate &b : target.gates)
      if (b.place == gate.place && (gate.place == Splits::END || std::fabs(b.left - gate.left) < Splits::DOORWAY)) gate.off = gate.time - b.time;
  }
  g.splits.off = target.lead(g.splits.left, g.trip.lasted());
  g.splits.looked = g.trip.lasted();
}

inline Idea idea{{
    .name = "compare_with",
    .about = "I races best, last try, or the perfect run",
    .start =
        [](Game &g) {
          put_away = false, until = -1;
          const std::string trip = std::format("{}:{}:{}:{}", g.options.seed.name, g.options.people, g.trip.from, g.trip.to);
          if (trip != whose) whose = trip, mine_best = last = perfect = {}, soon = {}, mode = 0, asked = have_house = false;
          if (mode == 1 && last.over) race(g, last);
          if (mode == 2 && perfect.over) race(g, perfect);
        },
    .step =
        [](Game &g) {
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) perfect = soon.get();
          if (!asked && !g.perfect.moves.empty()) {
            asked = true;
            soon = std::async(std::launch::async, [run = g.opening, moves = g.perfect.moves, plan = *g.floor]() mutable {
              run.floor = &plan, run.crowd.plan = &plan;
            Workers none(2);
              Splits splits;
              run.you.alone = true, run.you.moves = moves;
              while (run.trip.state < Trip::MADE_IT && run.trip.clock < 600) run.step(none), splits.follow(run);
              return splits;
            });
          }
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          last = g.splits;
          if (!mine_best.over || (!mine_best.gates.empty() && g.trip.time < mine_best.gates.back().time)) mine_best = g.splits;
        },
    .keys =
        [](Game &g) {
          if (!graphics::is_key_pressed(raylib::KEY_I)) return;
          if (!have_house) house = g.to_beat, have_house = true;
          const Splits &best = house.over ? house : mine_best;
          for (int tries = 0; tries < 3; tries++) {
            mode = (mode + 1) % 3;
            const Splits &target = mode == 0 ? best : mode == 1 ? last : perfect;
            if (target.over) {
              race(g, target);
              notice = mode == 0 ? "Against your best run" : mode == 1 ? "Against your last try" : "Against the perfect run";
              until = g.trip.clock + 3;
              return;
            }
          }
          mode = 0, notice = "Finish a try first", until = g.trip.clock + 3;
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          const bool flash = g.trip.clock <= until && !notice.empty();
          if (!flash && mode == 0) return;
          if (g.trip.state != Trip::WALKING) return;
          const std::string words = flash ? notice : mode == 1 ? "Against: last try" : "Against: perfect run";
          const auto at = h.board(72);
          if (!at) return;
          h.box(at->x, at->y, Hud::BOARD_WIDE, 5, {38, 98, 190, 255});
          h.write(h.bold, words, at->x + 22, at->y + 23, 29, Hud::CHALK);
        },
}};

}  // namespace compare_with

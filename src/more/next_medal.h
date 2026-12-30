#pragma once
// One line at the end about the next medal: the stretch where the perfect run got away from you
// most, measured by replaying that run, and whether fixing it alone would do it.

namespace next_medal {

Splits perfect;
std::future<Splits> soon;
std::string whose;
bool asked = false;

inline Idea idea{{
    .name = "next_medal",
    .about = "the stretch between you and the next medal", .part = true,
    .settle = [](Game &) { if (soon.valid()) soon.wait(); },
    .start =
        [](Game &g) {
          const std::string trip = std::format("{}:{}:{}:{}:{}", g.options.seed.name, g.mode().id, g.options.people, g.trip.from, g.trip.to);
          if (trip != whose) whose = trip, perfect = {}, soon = {}, asked = false;
        },
    .step =
        [](Game &g) {
          if (asked || g.perfect.moves.empty()) return;
          asked = true;
          soon = std::async(std::launch::async, [run = g.opening, moves = g.perfect.moves, plan = *g.floor]() mutable {
            run.floor = &plan, run.crowd.plan = &plan;
            Workers none(2);
            Splits splits;
            run.you.alone = true, run.you.moves = moves;
            while (run.trip.state < Trip::MADE_IT && run.trip.clock < 600) run.step(none), splits.follow(run);
            return splits;
          });
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) perfect = soon.get();
          if (g.mode().chains || g.trip.state != Trip::MADE_IT || !perfect.over || g.trip.perfect == 0 || g.trip.medal() == Trip::Top) return;
          static constexpr const char *NAME[] = {"Bronze", "Bronze", "Silver", "Gold", "Top time"};
          const Trip::Medal want = static_cast<Trip::Medal>(g.trip.medal() + 1);
          const float need = g.trip.time - g.trip.needed(want);
          std::string where;
          float most = 0, mine_was = 0;
          for (const Splits::Gate &gate : g.splits.gates) {
            float theirs_was = 0;
            bool found = false;
            for (const Splits::Gate &p : perfect.gates) {
              if (p.place == gate.place) {
                const float lost = gate.time - mine_was - (p.time - theirs_was);
                if (lost > most) most = lost, where = gate.place == Splits::END ? "the last stretch" : "to " + g.floor->places[static_cast<size_t>(gate.place)];
                found = true;
                break;
              }
              theirs_was = p.time;
            }
            (void)found;
            mine_was = gate.time;
          }
          const auto at = h.board(190);
          if (!at) return;
          h.write(h.bold, std::format("{} needs {:.1f} s", NAME[want], std::max(0.f, need)), at->x + 22, at->y + 22, 38, Hud::CHALK);
          if (where.empty()) return h.write(h.plain, "Another way through than the computer took.", at->x + 22, at->y + 92, 27, Hud::SOFT);
          h.write(h.plain, "Most of it went", at->x + 22, at->y + 84, 28, Hud::SOFT);
          h.label(*g.floor, where, at->x + 22, at->y + 118, 31, Hud::CHALK);
          h.write(h.bold, std::format("{:.1f} s there{}", most, most >= need ? ", enough on its own" : ""), at->x + 22, at->y + 156, 27, {246, 190, 40, 255});
        },
}};

}  // namespace next_medal

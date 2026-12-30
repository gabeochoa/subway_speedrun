#pragma once
// The quiet half of Your trips. It remembers a finished trip and races the splits against
// whomever that page chose. I changes the choice while replaying a seed, and says so for two
// seconds; nothing else here is ever drawn over a run.
#include "trips.h"

namespace your_trips {

trips::History history;
Splits perfect, house;
std::future<Splits> soon;
bool asked = false, put_away = false;
float until = -999;  // the clock starts below zero, so -1 was a board on every ride in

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
const Splits *chosen() {
  const Splits &s = history.race == 1 ? history.last : history.race == 2 ? perfect : history.best;
  return s.over ? &s : nullptr;
}
bool same(const Splits &a, const Splits &b) { return a.over && !a.gates.empty() && !b.gates.empty() && std::fabs(a.gates.back().time - b.gates.back().time) < .001f && a.gates.size() == b.gates.size(); }

inline Idea idea{{
    .name = "your_trips",
    .about = "your tries and ways, kept for the menu", .part = true,
    .settle = [](Game &) { if (soon.valid()) soon.wait(); },
    .start =
        [](Game &g) {
          history = g.mode().chains ? trips::History{} : trips::read_file(modes::shelf(g.mode(), g.options.seed.name).replace_extension(".history")), perfect = house = {}, soon = {}, asked = put_away = false, until = -999;
          if (history.race == 1 && history.last.over) race(g, history.last);
        },
    .step =
        [](Game &g) {
          if (g.mode().chains) return;  // the chain keeps its total itself, once all five are done
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) perfect = soon.get();
          if (!asked && history.race == 2 && !g.perfect.moves.empty()) {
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
          if (!history.race && g.to_beat.over && house != g.to_beat) house = g.to_beat;  // comparing is cheap, copying every step is not
          // The best run is proved in the background and can land after the choice was made.
          // A choice of last try or perfect run still wins; best is left to that proof.
          // Never once the trip is over: the run just put away is the best and the last, so
          // racing it there put +0.0 in red beside every split on a first finish.
          if (g.trip.state < Trip::MADE_IT && !history.race && !g.to_beat.over && history.best.over && !g.watching) race(g, history.best);  // the splits as they were, proof or no proof
          else if (g.trip.state < Trip::MADE_IT && history.race && !g.watching) {
            if (const Splits *target = chosen(); target && !same(g.to_beat, *target)) race(g, *target);
          } else if (g.trip.state >= Trip::MADE_IT && !g.to_beat.over && !g.watching)
            if (const Splits *target = chosen()) g.to_beat = *target;  // kept for the replay, without marking this run's own splits against itself
          if (put_away && g.trip.state == Trip::MADE_IT && g.trip.perfect > 0 && history.best.over && !history.best.gates.empty() && std::fabs(history.best.gates.back().time - g.trip.time) < .01f && history.medal != g.trip.medal())
            history.medal = g.trip.medal(), trips::save_file(modes::shelf(g.mode(), g.options.seed.name).replace_extension(".history"), history);  // the perfect run can land after the card
          const Setting *practice = Setting::find("practice_mode");
          if (put_away || g.trip.state != Trip::MADE_IT || g.watching || !g.counts() || (practice && *practice > 0) || (!g.by_hand && !g.options.scripted)) return;
          put_away = true;
          history.tries.push_back(g.trip.time);
          if (history.tries.size() > 10) history.tries.erase(history.tries.begin(), history.tries.end() - 10);
          history.last = g.splits;
          if (!history.best.over || history.best.gates.empty() || g.trip.time < history.best.gates.back().time) history.best = g.splits, history.medal = g.trip.perfect > 0 ? static_cast<int>(g.trip.medal()) : -1;
          trips::save_file(modes::shelf(g.mode(), g.options.seed.name).replace_extension(".history"), history);
          trips::made(g.station->name, g.floor->goals[g.trip.from].name);
          trips::made(g.station->name, g.floor->goals[g.trip.to].name);
        },
    .keys =
        [](Game &g) {
          if (!controls::pressed("race") || g.watching || g.mode().chains) return;
          for (int tries = 0; tries < 3; tries++) {
            history.race = (history.race + 1) % 3;
            if (history.race == 2 && !perfect.over) {
              if (g.perfect.moves.empty()) continue;
              asked = false;  // worked out in the background, then raced
              break;
            }
            if (const Splits *target = chosen()) {
              race(g, *target);
              break;
            }
            if (history.race == 0) { if (house.over) race(g, house); break; }
          }
          trips::save_file(modes::shelf(g.mode(), g.options.seed.name).replace_extension(".history"), history);
          until = g.trip.clock + 2;
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.clock > until) return;
          const auto at = h.board(72);
          if (!at) return;
          h.box(at->x, at->y, Hud::BOARD_WIDE, 5, {38, 98, 190, 255});
          h.write(h.bold, std::format("Race: {}", trips::races(history.race)), at->x + 22, at->y + 23, 29, Hud::CHALK);
        },
}};

}  // namespace your_trips

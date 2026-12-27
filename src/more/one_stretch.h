#pragma once
// One stretch of the trip, over and over. Reach the next gate and you are back at the last one,
// with the time you just did and your best. X moves on to the stretch after it.
namespace stretch_mode {
struct State {
  std::optional<Run> start, end;
  Splits splits, end_splits;
  size_t target = 1;
  float at = 0, last = 0, best = 0;
  int tries = 0;
  std::string name = "the next gate";
};
inline State &state() {
  static State s;
  return s;
}
inline void restore(Game &g, const Run &run, const Splits &splits) {
  const float behind = g.behind;
  static_cast<Run &>(g) = run;
  g.splits = splits, g.behind = behind, g.over = false, g.by_hand = false, g.fresh = true, g.tape = {};
  g.doors();
}
}  // namespace stretch_mode

static Idea one_stretch({.name = "one_stretch",
                         .about = "Practise one stretch between gates, over and over",
                         .start = [](Game &) { stretch_mode::state() = {}; },
                         .step = [](Game &g) {
                           stretch_mode::State &s = stretch_mode::state();
                           if (g.trip.state != Trip::WALKING && g.trip.state < Trip::MADE_IT) return;
                           if (!s.start && g.trip.state == Trip::WALKING) s.start = static_cast<Run &>(g), s.splits = g.splits, s.at = g.trip.lasted();
                           if (!s.start || g.splits.gates.size() < s.target) return;
                           s.end = static_cast<Run &>(g), s.end_splits = g.splits;
                           const Splits::Gate &gate = g.splits.gates[s.target - 1];
                           s.name = gate.place == Splits::END ? "the train" : g.floor->places[static_cast<size_t>(gate.place)];
                           s.last = gate.time - s.at, s.tries++;
                           if (!s.best || s.last < s.best) s.best = s.last;
                           stretch_mode::restore(g, *s.start, s.splits);
                         },
                         .keys = [](Game &g) {
                           stretch_mode::State &s = stretch_mode::state();
                           if (!graphics::is_key_pressed(raylib::KEY_X) || !s.end) return;
                           s.start = s.end, s.splits = s.end_splits, s.end.reset(), s.target++, s.at = s.start->trip.lasted(), s.last = s.best = 0, s.tries = 0, s.name = "the next gate";
                           stretch_mode::restore(g, *s.start, s.splits);
                         },
                         .hud = [](Game &g, Hud &h, float, float tall) {
                           const stretch_mode::State &s = stretch_mode::state();
                           std::string words = std::format("One stretch   {:.2f}s", std::max(0.f, g.trip.lasted() - s.at));
                           if (s.tries) words += std::format("    last {:.2f}    best {:.2f}    X moves on", s.last, s.best);
                           const float w = h.wide(h.bold, words, 30) + 40;
                           h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                         },
                         .usual = 0});

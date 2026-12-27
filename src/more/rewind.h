#pragma once
// Hold Q and the run goes back, up to ten seconds, people and trains and all. Let go and you
// carry on from there. A run you have rewound does not count.
namespace rewind_mode {
struct Moment {
  Run run;
  Splits splits;
  size_t tape = 0;
};
struct State {
  std::vector<Moment> kept;
  float going_back_to = 1e9f;
  bool used = false, going = false;
};
inline State &state() {
  static State s;
  return s;
}
inline void keep(Game &g) {
  State &s = state();
  if (!s.kept.empty() && g.trip.clock - s.kept.back().run.trip.clock < .25f) return;
  s.kept.push_back({static_cast<Run &>(g), g.splits, g.tape.steps.size()});
  while (s.kept.size() > 1 && g.trip.clock - s.kept.front().run.trip.clock > 10.2f) s.kept.erase(s.kept.begin());
}
inline void restore(Game &g, float when) {
  State &s = state();
  size_t at = 0;
  while (at + 1 < s.kept.size() && s.kept[at + 1].run.trip.clock <= when) at++;
  const float behind = g.behind;
  static_cast<Run &>(g) = s.kept[at].run;
  g.splits = s.kept[at].splits, g.behind = behind, g.over = false, g.by_hand = false, g.fresh = true;
  g.tape.steps.resize(std::min(g.tape.steps.size(), s.kept[at].tape));
  g.doors();
}
}  // namespace rewind_mode

static Idea rewind_idea({.name = "rewind",
                    .about = "Hold Q to go back up to ten seconds",
                    .start = [](Game &g) { rewind_mode::state() = {}, rewind_mode::keep(g); },
                    .step = [](Game &g) {
                      if (!rewind_mode::state().going) rewind_mode::keep(g);
                    },
                    .keys = [](Game &g) {
                      rewind_mode::State &s = rewind_mode::state();
                      const bool held = graphics::is_key_down(raylib::KEY_Q) && !s.kept.empty() && g.trip.state == Trip::WALKING;
                      if (held) {
                        if (!s.going) s.going_back_to = g.trip.clock;
                        s.going = true, s.used = true;
                        s.going_back_to = std::max(s.kept.front().run.trip.clock, s.going_back_to - .055f);
                        rewind_mode::restore(g, s.going_back_to);
                      } else if (s.going) {
                        s.going = false;
                        while (s.kept.size() > 1 && s.kept.back().run.trip.clock > g.trip.clock + .01f) s.kept.pop_back();
                      }
                    },
                    .hud = [](Game &g, Hud &h, float, float tall) {
                      const rewind_mode::State &s = rewind_mode::state();
                      const std::string words = s.going ? std::format("Rewinding   {:.1f}s", std::max(0.f, g.trip.clock - (s.kept.empty() ? g.trip.clock : s.kept.front().run.trip.clock))) : s.used ? "Rewind   this run does not count" : "Rewind   hold Q";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, s.going ? Hud::ALERT : Hud::CHALK);
                      h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                    .usual = 0});

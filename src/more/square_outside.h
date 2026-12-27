#pragma once
// The square comes down the stairs before its light does. The level follows how far up an entrance
// you really are, with a little left in the hall below, and horns and buses keep their own clocks.
namespace square_outside {
struct Outside {
  std::vector<std::pair<float, float>> stairs;  // for each zone, the bottom and top of its floor
  float horn = 1e9f, bus = 1e9f;
  int horns = 0, buses = 0;
};
inline Outside state;
inline Idea idea{{.name = "square_outside", .about = "the square outside", .start = [](Game &g) {
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0x57ee7u);
  state.horns = state.buses = 0;
  state.horn = 5 + 10 * Crowd::share(dice, 0), state.bus = 14 + 24 * Crowd::share(dice, 50);
  if (!g.riding() || g.station->name != "times_sq") { state.stairs.clear(); return; }
  state.stairs.assign(g.floor->zones.size(), {1e9f, -1e9f});
  for (size_t c = 0; c < g.floor->open.size(); c++)
    if (g.floor->open[c]) {
      auto &r = state.stairs[g.floor->zone[c]];
      r.first = std::min(r.first, g.floor->rise[c]), r.second = std::max(r.second, g.floor->rise[c]);
    }
}, .sound = [](Game &g, Sounds &s, float) {
  if (g.station->name != "times_sq") return;
  const size_t here = g.floor->zone[g.here()];
  const std::string &zone = g.floor->zones[here];
  float out = 0;
  if (zone.starts_with("up_")) out = 1;
  else if (zone.starts_with("ex_") && here < state.stairs.size()) {
    const auto [bottom, top] = state.stairs[here];
    const float up = top > bottom + .5f ? std::clamp((g.floor->height(g.you.x, g.you.z) - bottom) / (top - bottom), 0.f, 1.f) : .5f;
    out = .08f + .92f * up * up;  // most of it goes in the first few steps down
  } else if (zone.starts_with("hall42") || zone == "north_ent" || zone.starts_with("upper_") || zone.ends_with("_40")) out = .07f;
  if (out > .01f) s.loop("square_outside", .80f * out);
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0x57ee7u);
  auto due = [&](float &when, int &n, int salt, float least, float spread) {  // true once, and never for a moment the film skipped past
    bool now = false;
    while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += least + spread * Crowd::share(dice, static_cast<uint32_t>(salt + ++n));
    return now;
  };
  if (due(state.horn, state.horns, 0, 11, 18) && out > .12f) s.once("square_horn", .72f * out, .94f + .12f * Crowd::share(dice, static_cast<uint32_t>(90 + state.horns)), .28f + .44f * Crowd::share(dice, static_cast<uint32_t>(120 + state.horns)));
  if (due(state.bus, state.buses, 50, 22, 26) && out > .12f) s.once("square_bus", .66f * out, 1, .62f);
}}};
}

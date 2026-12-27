#pragma once
// The street sounds like the street, and it goes away as you go down. The level follows how far up
// the stairs you really are, so coming down is a fade rather than a door shutting. A horn now and
// then, and a bus stopping, each on its own long clock.
namespace street_noise {
struct Outside {
  std::vector<std::pair<float, float>> stairs;  // for each zone, the bottom and top of its floor
  float horn = 1e9f, bus = 1e9f;
  int horns = 0, buses = 0;
};
inline Outside state;
inline Idea idea{{.name = "street_noise", .about = "traffic up on the street", .start = [](Game &g) {
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0x57ee7u);
  state.horns = state.buses = 0;
  state.horn = 6 + 18 * Crowd::share(dice, 0), state.bus = 14 + 24 * Crowd::share(dice, 50);
  if (!state.stairs.empty() || !g.riding()) return;
  state.stairs.assign(g.floor->zones.size(), {1e9f, -1e9f});
  for (size_t c = 0; c < g.floor->open.size(); c++)
    if (g.floor->open[c]) {
      auto &r = state.stairs[g.floor->zone[c]];
      r.first = std::min(r.first, g.floor->rise[c]), r.second = std::max(r.second, g.floor->rise[c]);
    }
}, .sound = [](Game &g, Sounds &s, float) {
  const size_t here = g.floor->zone[g.here()];
  const std::string &zone = g.floor->zones[here];
  float out = 0;
  if (zone.starts_with("up_")) out = 1;
  else if (zone.starts_with("st_") && here < state.stairs.size()) {
    const auto [bottom, top] = state.stairs[here];
    const float up = top > bottom + .5f ? std::clamp((g.floor->height(g.you.x, g.you.z) - bottom) / (top - bottom), 0.f, 1.f) : .5f;
    out = .08f + .92f * up * up;  // most of it goes in the first few steps down
  } else if (zone.starts_with("out_")) out = .05f;
  if (out > .01f) s.loop("street_noise", .50f * out);
  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ 0x57ee7u);
  auto due = [&](float &when, int &n, int salt, float least, float spread) {  // true once, and never for a moment the film skipped past
    bool now = false;
    while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += least + spread * Crowd::share(dice, static_cast<uint32_t>(salt + ++n));
    return now;
  };
  if (due(state.horn, state.horns, 0, 17, 26) && out > .12f) s.once("street_horn", .55f * out, .94f + .12f * Crowd::share(dice, static_cast<uint32_t>(90 + state.horns)), .28f + .44f * Crowd::share(dice, static_cast<uint32_t>(120 + state.horns)));
  if (due(state.bus, state.buses, 50, 28, 34) && out > .12f) s.once("street_bus", .50f * out, 1, .62f);
}}};
}

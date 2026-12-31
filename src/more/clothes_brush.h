#pragma once
// Squeezing past somebody should not be silent. A coat brushes yours when somebody passes close
// enough, on the side they passed, and harder if you are both hurrying. A real hit already has
// its own thud, so this stays out of the way of those.
namespace clothes_brush {
inline std::vector<float> quiet;
inline int played = 0;
inline float last = -10;
inline Idea idea{{.name = "clothes_brush", .about = "brushing past people", .part = true, .start = [](Game &) { quiet.clear(); played = 0; last = -10; }, .sound = [](Game &g, Sounds &s, float dt) {
  if (quiet.size() < g.crowd.x.size()) quiet.resize(g.crowd.x.size(), 0);
  const Berth::Moved me = g.where();
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    quiet[i] = std::max(0.f, quiet[i] - dt);
    if (quiet[i] > 0) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()]) continue;
    const Spot shift = g.floor->shift[zone];
    const float off = std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z);
    if (off > .72f) continue;
    const float past = std::hypot(g.you.vx - g.crowd.vx[i], g.you.vz - g.crowd.vz[i]);
    if (past < 1.1f || g.you.since_hit < .5f) continue;
    quiet[i] = 3;
    if (g.crowd.time() - last < .6f) continue;  // one coat at a time
    last = g.crowd.time();
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 2);
    s.once(std::format("clothes_brush{}", played++ % 3), std::min(.42f, .17f + .08f * past) * e.volume, .95f + .1f * Crowd::share(g.crowd.dice[i], 83), e.pan);
  }
}}};
}

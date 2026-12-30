#pragma once
// Every so often somebody near you coughs, or clears their throat. Near is dry, far is mostly
// what the hall gives back.
namespace crowd_cough {
inline float when = 1e9f;
inline int coughs = 0;
inline Idea idea{{.name = "crowd_cough", .about = "a cough in the crowd", .part = true, .start = [](Game &g) {
  coughs = 0, when = 12 + 20 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc0f7u), 0);
}, .sound = [](Game &g, Sounds &s, float) {
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 38 + 45 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc0f7u), static_cast<uint32_t>(++coughs));
  if (!now) return;
  const Berth::Moved me = g.where();
  Game::Ear best{0, .5f};
  float best_off = 0;
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()]) continue;
    const Spot shift = g.floor->shift[zone];
    const float off = std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z);
    if (off < 1.5f || off > 13) continue;  // somebody in the crowd, not somebody in your ear
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 7);
    if (e.volume > best.volume && Crowd::share(g.crowd.dice[i] ^ static_cast<uint32_t>(coughs * 977), 3) > .4f) best = e, best_off = off;
  }
  if (best.volume <= .03f) return;
  s.once(std::format("crowd_cough{}{}", (coughs + static_cast<int>(Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc0f7u), 90) * 6)) % 6, best_off > 6 ? "_far" : ""), .62f * best.volume, .97f + .06f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(coughs)), best.pan);
}}};
}

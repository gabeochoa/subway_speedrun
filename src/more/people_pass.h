#pragma once
// Now and then one person you can see passes close, saying something you cannot understand.
// Their steps are already their own; this is the voice that goes with one of them.
namespace people_pass {
inline float next = 8;
inline int said = 0;
inline Idea idea{{.name = "people_pass", .about = "one voice passing close", .part = true, .start = [](Game &g) { said = 0, next = 7 + 12 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9a55u), 0); }, .sound = [](Game &g, Sounds &s, float) {
  if (g.trip.clock < next || g.inside() >= 0) return;
  Game::Ear best{0, .5f};
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    if (g.crowd.rest[i] > .5f || std::hypot(g.crowd.vx[i], g.crowd.vz[i]) < .4f) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()]) continue;
    const Spot shift = g.floor->shift[zone];
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 4);
    if (e.volume > best.volume && e.volume < .9f) best = e;
  }
  next = g.trip.clock + (best.volume > .12f ? 16 + 20 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9a55u), static_cast<uint32_t>(said + 1)) : 3);
  if (best.volume > .12f) s.once(std::format("people_pass{}", said++ % 6), .75f * best.volume, 1, best.pan);
}}};
}

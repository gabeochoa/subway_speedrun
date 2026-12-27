#pragma once
// Now and then somebody passing a musician actually stops being in a hurry for one second. A coin
// lands only when a real person is beside a case or a hat, so the sound always belongs to somebody.
namespace coins_in_case {
inline float next = 8;
inline int dropped = 0;
inline Idea idea{{.name = "coins_in_case", .about = "coins landing in cases", .start = [](Game &g) { dropped = 0; next = 7 + 10 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc01u), 0); }, .sound = [](Game &g, Sounds &s, float dt) {
  if (g.station->name != "times_sq" || g.trip.clock < next) return;
  struct Case { const char *zone; float x, d; };
  const Case cases[] = {{"hall42", 33, 66.8f}, {"hall42", 12, 71.7f}};
  for (const Case &c : cases) {
    const Game::Place at = g.place(c.zone, c.x, c.d);
    bool somebody = false;
    for (int i = 0; i < g.crowd.count() && !somebody; i++) somebody = std::hypot(g.crowd.x[static_cast<size_t>(i)] + at.to.x - at.at.x, g.crowd.z[static_cast<size_t>(i)] + at.to.z - at.at.z) < 2.2f;
    if (!somebody) continue;
    const Game::Ear e = g.ear(at.at.x, at.at.z, at.zone, 5);
    if (e.volume > .01f) s.once("coins_in_case", .9f * e.volume, .94f + .12f * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc01u), static_cast<uint32_t>(dropped + 40)), e.pan);
    next = g.trip.clock + 16 + 34 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xc01u), static_cast<uint32_t>(++dropped));
    return;
  }
  next = g.trip.clock + 2;  // nobody was passing, so no coin fell out of the air
}}};
}

#pragma once
// A phone in somebody else's pocket, once in two or three minutes at most. Mostly the buzz
// through a coat, and it is gone before you would turn your head.
namespace phones_in_crowd {
inline float when = 1e9f;
inline int calls = 0;
inline Idea idea{{.name = "phones_in_crowd", .about = "phones in pockets", .start = [](Game &g) {
  calls = 0, when = 25 + 55 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9b0eu), 0);
}, .sound = [](Game &g, Sounds &s, float) {
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 130 + 60 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9b0eu), static_cast<uint32_t>(++calls));
  if (!now) return;
  const Berth::Moved me = g.where();
  Game::Ear best{0, .5f};
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()]) continue;
    const Spot shift = g.floor->shift[zone];
    const float off = std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z);
    if (off < 1.5f || off > 5) continue;  // somebody in the crowd, not somebody in your ear
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 3);
    if (e.volume > best.volume && Crowd::share(g.crowd.dice[i] ^ static_cast<uint32_t>(calls * 977), 3) > .4f) best = e;
  }
  if (best.volume <= .03f) return;
  const float kind = Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9b0eu), static_cast<uint32_t>(80 + calls));
  s.once(kind < .78f ? "phone_buzz" : "phone_tone", (kind < .78f ? .22f : .15f) * best.volume, 1, best.pan);
}}};
}

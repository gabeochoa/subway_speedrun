#pragma once
// The rats are already down there looking for something to eat. With no train in and the track
// close by, now and then there is a scrabble in the gravel. A squeak is perhaps once in a trip.
namespace rat_squeaks {
inline float when = 1e9f, squeak_at = 1e9f;
inline int spells = 0;
inline Idea idea{{.name = "rat_squeaks", .about = "rats on the tracks", .part = true, .start = [](Game &g) {
  spells = 0, when = 14 + 20 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x7a75u), 0);
  squeak_at = 40 + 70 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x7a75u), 90);
}, .sound = [](Game &g, Sounds &s, float) {
  const bool squeak = g.trip.clock >= squeak_at;
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 45 + 55 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x7a75u), static_cast<uint32_t>(++spells));
  if ((!now && !squeak) || g.inside() >= 0) return;
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!g.floor->sees[here][static_cast<size_t>(b.zone)] || (v && g.trip.clock > v->due - 5 && g.trip.clock < v->leaves + 5)) continue;  // no train in, not merely none due
    const float along = b.how_far({g.you.x, g.you.z}) + (Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(spells * 31 + i)) - .5f) * 12;
    const Frame at = b.track(along).at;
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 7);
    if (e.volume < .12f) continue;
    if (squeak) squeak_at = 1e9f, s.once("rat_squeak", .32f * e.volume, 1, e.pan);
    else s.once(std::format("rat_scrabble{}", spells % 2), .42f * e.volume, .95f + .1f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(spells)), e.pan);
    return;
  }
  if (squeak) squeak_at = g.trip.clock + 5;  // a train was in; it keeps for later
}}};
}

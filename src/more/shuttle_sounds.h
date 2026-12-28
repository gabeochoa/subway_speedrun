#pragma once
// The shuttle has no bell. It is the same older IRT stock as the 1, so it gets that long two-note door chime and keeps the train sounds already in the game.
// If another kind of train chimes in the same frame the game keeps its own, because swapping that
// one would be wrong for one of them.
namespace shuttle_sounds {
inline Idea idea{{.name = "shuttle_sounds", .about = "the shuttle door chime", .part = true, .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  if (!m.chime || !g.riding()) return;
  const size_t here = g.floor->zone[g.here()];
  bool mine = false, other = false;
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!g.floor->sees[here][static_cast<size_t>(b.zone)] || !g.trip.trains[i].chimes(g.trip.clock, m.dt)) continue;
    (g.floor->cars[static_cast<size_t>(b.car)].name == "r62s" ? mine : other) = true;
  }
  if (mine && !other) m.chime = false, s.once("shuttle_chime", .92f * m.chime_how);
}}};
}

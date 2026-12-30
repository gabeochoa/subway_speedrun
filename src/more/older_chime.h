#pragma once
// The N Q W cars have their own lower, slower door chime: two long electronic notes, not the newer cars' chime and not a struck bar.
// If another kind of train chimes in the same frame the game keeps its own, because swapping that
// one would be wrong for one of them.
namespace older_chime {
inline Idea idea{{.name = "older_chime", .about = "the older Broadway cars chime lower", .part = true, .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  if (!m.chime || !g.riding()) return;
  const size_t here = g.floor->zone[g.here()];
  bool mine = false, other = false;
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!g.floor->sees[here][static_cast<size_t>(b.zone)] || !g.trip.trains[i].chimes(g.trip.clock, m.dt)) continue;
    (g.floor->cars[static_cast<size_t>(b.car)].name == "r68" ? mine : other) = true;
  }
  if (mine && !other) m.chime = false, s.once("older_chime", .72f * m.chime_how);
}}};
}

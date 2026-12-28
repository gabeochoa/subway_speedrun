#pragma once
// The 1 and 3 keep the train sounds already in the game. What is theirs is the chime: two long electronic notes most of a second apart. No motor notes were added, because real departures do not have any to add.
// If another kind of train chimes in the same frame the game keeps its own, because swapping that
// one would be wrong for one of them.
namespace r62_old_sounds {
inline Idea idea{{.name = "r62_old_sounds", .about = "the 1 and 3 door chime", .part = true, .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  if (!m.chime || !g.riding()) return;
  const size_t here = g.floor->zone[g.here()];
  bool mine = false, other = false;
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!g.floor->sees[here][static_cast<size_t>(b.zone)] || !g.trip.trains[i].chimes(g.trip.clock, m.dt)) continue;
    (g.floor->cars[static_cast<size_t>(b.car)].name == "r62" ? mine : other) = true;
  }
  if (mine && !other) m.chime = false, s.once("r62_chime", .54f * m.chime_how);
}}};
}

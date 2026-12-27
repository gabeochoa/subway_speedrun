#pragma once
// Black puddles between the rails where the track bed dips, with drains that are not keeping up.
namespace puddle_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace puddle_detail

static Idea track_puddles({.name = "track_puddles",
                           .about = "Black puddles and drains between the rails",
                           .things =
                               [](Game &g, const View &, const Zones &seen) {
                                 if (!g.riding()) return;
                                 auto &puddles = g.station->rooms.piece("track_puddles").placed;
                                 auto &drains = g.station->rooms.piece("track_drain").placed;
                                 puddles.clear(), drains.clear();
                                 for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                   const Berth &b = g.floor->trains[t];
                                   if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                   const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                   for (int i = 0; i < 4; i++) {
                                     const float luck = Crowd::share(Crowd::scramble(static_cast<uint32_t>(t * 131 + i * 17)), 9);
                                     const float s = length * (.10f + .22f * static_cast<float>(i) + .10f * luck);
                                     puddles.push_back(puddle_detail::on_track(g, b, s, (luck - .5f) * .5f));
                                     if (i % 2 == 0) drains.push_back(puddle_detail::on_track(g, b, s + 3.4f, -b.side * 1.15f));
                                   }
                                 }
                               }});

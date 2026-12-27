#pragma once
// PA speakers over the platform edges, tilted down at the people who will not understand them.
namespace speaker_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace speaker_detail

static Idea platform_speakers({.name = "platform_speakers",
                               .about = "PA speakers tilted down at every platform",
                               .things =
                                   [](Game &g, const View &, const Zones &seen) {
                                     if (!g.riding()) return;
                                     auto &placed = g.station->rooms.piece("platform_speakers").placed;
                                     placed.clear();
                                     for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                       const Berth &b = g.floor->trains[t];
                                       if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                       const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                       const float length = static_cast<float>(b.cars) * car.pitch;
                                       for (int i = 0; i < 6; i++) {
                                         const float s = length * (.08f + .17f * static_cast<float>(i)) + (t % 2 ? 6.f : 0.f);
                                         // Over the platform edge, facing back across the platform.
                                         placed.push_back(speaker_detail::on_track(g, b, s, b.side * (car.half + .75f), b.side > 0 ? PI_F / 2 : -PI_F / 2));
                                       }
                                     }
                                   }});

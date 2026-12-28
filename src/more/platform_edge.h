#pragma once
// A dark rubber strip and a scratched steel lip along every platform edge.
namespace edge_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace edge_detail

static Idea platform_edge({.name = "platform_edge",
                           .about = "Rubber strips and steel lips along the platform edges", .part = true,
                           .things =
                               [](Game &g, const View &, const Zones &seen) {
                                 if (!g.riding()) return;
                                 auto &placed = g.station->rooms.piece("platform_edge").placed;
                                 placed.clear();
                                 for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                   const Berth &b = g.floor->trains[t];
                                   if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                   const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                   const float length = static_cast<float>(b.cars) * car.pitch;
                                   // The mesh runs along the track with its rubber on the platform side.
                                   for (float s = 2.25f; s < length; s += 4.5f)
                                     placed.push_back(edge_detail::on_track(g, b, s, b.side * (car.half + .13f), b.side > 0 ? 0.f : PI_F));
                                 }
                               }});

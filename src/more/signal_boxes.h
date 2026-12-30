#pragma once
// Relay cases and cable runs on the tunnel walls at the ends of the platforms.
namespace relay_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace relay_detail

static Idea signal_boxes({.name = "signal_boxes",
                          .about = "Relay cases and cables on the tunnel walls", .part = true,
                          .things =
                              [](Game &g, const View &, const Zones &seen) {
                                if (!g.riding()) return;
                                auto &placed = g.station->rooms.piece("signal_boxes").placed;
                                placed.clear();
                                for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                  const Berth &b = g.floor->trains[t];
                                  if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t)) || b.name.find("express") != std::string::npos) continue;
                                  const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                  for (float s : {-7.f, length + 7.f})
                                    placed.push_back(relay_detail::on_track(g, b, s, -b.side * 2.44f, b.side > 0 ? PI_F / 2 : -PI_F / 2));
                                }
                              }});

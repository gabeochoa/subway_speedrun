#pragma once
// Stripes painted on tunnel walls where a train leaves no room for a person.
namespace clearance_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace clearance_detail

static Idea clearance_stripes({.name = "clearance_stripes",
                               .about = "Clearance stripes where the tunnel leaves no room", .part = true,
                               .things =
                                   [](Game &g, const View &, const Zones &seen) {
                                     if (!g.riding()) return;
                                     auto &placed = g.station->rooms.piece("clearance_stripes").placed;
                                     placed.clear();
                                     for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                       const Berth &b = g.floor->trains[t];
                                       if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                       const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                       const float wall = -b.side * (b.name.find("express") == std::string::npos ? 2.45f : 2.0f);
                                       for (float s : {-10.f, length + 10.f}) placed.push_back(clearance_detail::on_track(g, b, s, wall, b.side > 0 ? PI_F / 2 : -PI_F / 2));
                                     }
                                   }});

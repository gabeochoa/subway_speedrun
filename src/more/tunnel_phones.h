#pragma once
// Blue lights in the tunnels, each with a trackside telephone under it.
namespace phone_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace phone_detail

static Idea tunnel_phones({.name = "tunnel_phones",
                           .about = "Blue lights and telephones a little way into the tunnels",
                           .things =
                               [](Game &g, const View &, const Zones &seen) {
                                 if (!g.riding()) return;
                                 auto &placed = g.station->rooms.piece("tunnel_phones").placed;
                                 placed.clear();
                                 for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                   const Berth &b = g.floor->trains[t];
                                   if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                   const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                   for (float s : {-6.f, length + 6.f}) {
                                     const Placed q = phone_detail::on_track(g, b, s, -b.side * 2.02f, b.side > 0 ? PI_F / 2 : -PI_F / 2);
                                     placed.push_back(q);
                                     const raylib::Vector3 p = to_world(q, 0, -.18f);
                                     g.sprites.add({p.x, q.y + 1.78f, p.z}, .42f, {.18f, .55f, 2.6f, 1, 1});
                                     g.sprites.add({p.x, q.y + 1.78f, p.z}, .085f, {.25f, .8f, 5, 1, 1}, Sprites::DISC);
                                   }
                                 }
                               }});

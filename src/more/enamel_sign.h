#pragma once
// Old enamel signs on the far walls of the 4 5 6 locals, where the tile tablets do not reach.
namespace enamel_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace enamel_detail

static Idea enamel_sign({.name = "enamel_sign",
                         .about = "Chipped enamel station signs across the 4 5 6 tracks", .part = true,
                         .things =
                             [](Game &g, const View &, const Zones &seen) {
                               if (!g.riding()) return;
                               auto &placed = g.station->rooms.piece("enamel_sign").placed;
                               placed.clear();
                               for (const Berth &b : g.floor->trains) {
                                 if (!seen[static_cast<size_t>(b.zone)] || (b.name != "lex_down/local" && b.name != "lex_up/local")) continue;
                                 const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                 for (float part : {.22f, .52f, .82f})
                                   placed.push_back(enamel_detail::on_track(g, b, length * part, -b.side * 2.42f, b.side > 0 ? PI_F / 2 : -PI_F / 2));
                               }
                             }});

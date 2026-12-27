#pragma once
// A flagman's lantern burning in the tunnel, with red and yellow flags beside it.
namespace flag_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace flag_detail

static Idea work_flags({.name = "work_flags",
                        .about = "A flagman's lantern and flags in the tunnels",
                        .things =
                            [](Game &g, const View &, const Zones &seen) {
                              if (!g.riding()) return;
                              auto &placed = g.station->rooms.piece("work_flags").placed;
                              placed.clear();
                              // Only where a gang has been working: the L west tunnel and the uptown Lexington.
                              for (const Berth &b : g.floor->trains) {
                                if (!seen[static_cast<size_t>(b.zone)] || (b.name != "l/west" && b.name != "lex_up/local")) continue;
                                const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                for (float s : {b.name == "l/west" ? -7.f : length + 7.f, b.name == "l/west" ? -12.5f : length + 12.5f}) {
                                  const Placed q = flag_detail::on_track(g, b, s, -b.side * 2.05f, b.side > 0 ? PI_F / 2 : -PI_F / 2);
                                  placed.push_back(q);
                                  const raylib::Vector3 p = to_world(q, 0, -.34f);
                                  const float flicker = .85f + .15f * std::sin(g.crowd.time() * 13 + s);
                                  g.sprites.add({p.x, q.y + .11f, p.z}, .48f, {2.4f * flicker, 1.0f * flicker, .22f, 1, 1});
                                  g.sprites.add({p.x, q.y + .11f, p.z}, .085f, {6 * flicker, 2.6f * flicker, .6f, 1, 1}, Sprites::DISC);
                                }
                              }
                            }});

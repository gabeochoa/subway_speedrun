#pragma once
// Bare bulbs going away into the dark at both ends of every tunnel. A few of them are out.
namespace bulb_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace bulb_detail

static Idea tunnel_bulbs({.name = "tunnel_bulbs",
                          .about = "Bare bulbs run away into the dark at the ends of the tunnels", .part = true,
                          .things =
                              [](Game &g, const View &, const Zones &seen) {
                                if (!g.riding()) return;
                                auto &placed = g.station->rooms.piece("tunnel_bulbs").placed;
                                placed.clear();
                                for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                  const Berth &b = g.floor->trains[t];
                                  if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                  const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                  for (float end : {-1.f, 1.f})
                                    for (int i = 0; i < 9; i++) {
                                      const float s = end < 0 ? -4.f - 3.2f * static_cast<float>(i) : length + 4.f + 3.2f * static_cast<float>(i);
                                      // The arm reaches out from the far wall, over the edge of the track bed.
                                      const Placed q = bulb_detail::on_track(g, b, s, -b.side * (b.name.find("express") == std::string::npos ? 2.40f : 2.02f), b.side > 0 ? PI_F / 2 : -PI_F / 2);
                                      placed.push_back(q);
                                      const float luck = Crowd::share(Crowd::scramble(static_cast<uint32_t>(t * 31 + i * 7 + (end > 0 ? 3 : 0))), 5);
                                      if (luck < .16f) continue;  // this one is out
                                      const raylib::Vector3 p = to_world(q, 0, -.30f);
                                      const float flicker = luck > .9f ? .55f + .45f * std::sin(g.crowd.time() * 31 + static_cast<float>(t)) : 1.f;
                                      const float bright = (2.6f + 2.2f * luck) * flicker;
                                      // A bare bulb is a small hot point, a tight halo, and a pool where its light lands.
                                      g.sprites.add({p.x, q.y + 2.13f, p.z}, .19f, {bright * .16f, bright * .09f, bright * .03f, 1, 1});
                                      g.sprites.add({p.x, q.y + 2.13f, p.z}, .052f, {bright * 1.6f, bright * 1.05f, bright * .5f, 1, 1}, Sprites::DISC);
                                      const auto corner = [&](float x, float d, float y) { const raylib::Vector3 w = to_world(q, x, d); return raylib::Vector3{w.x, q.y + y, w.z}; };
                                      g.sprites.quad({corner(-1.7f, -2.0f, -1.02f), corner(1.7f, -2.0f, -1.02f), corner(1.7f, 1.4f, -1.02f), corner(-1.7f, 1.4f, -1.02f)},
                                                      {bright * .055f, bright * .032f, bright * .011f, 1, 1}, Sprites::SOFT);
                                      g.sprites.quad({corner(-1.5f, .06f, .2f), corner(1.5f, .06f, .2f), corner(1.5f, .06f, 3.1f), corner(-1.5f, .06f, 3.1f)},
                                                      {bright * .075f, bright * .045f, bright * .016f, 1, 1}, Sprites::SOFT);
                                    }
                                }
                              }});

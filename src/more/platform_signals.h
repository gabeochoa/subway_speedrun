#pragma once
// The signal past the end of every platform. It goes red behind a train, then yellow, then green again.
namespace signal_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
inline void lamp(Game &g, const Placed &q, float h, Sprites::Color c) {
  const raylib::Vector3 p = to_world(q, 0, -.13f);
  g.sprites.add({p.x, q.y + h, p.z}, .26f, {c.r * .35f, c.g * .35f, c.b * .35f, 1, 1});
  g.sprites.add({p.x, q.y + h, p.z}, .072f, c, Sprites::DISC);
}
}  // namespace signal_detail

static Idea platform_signals({.name = "platform_signals",
                              .about = "Signals at the ends of the platforms change behind each train", .part = true,
                              .things =
                                  [](Game &g, const View &, const Zones &seen) {
                                    if (!g.riding()) return;
                                    auto &placed = g.station->rooms.piece("platform_signals").placed;
                                    placed.clear();
                                    for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                      const Berth &b = g.floor->trains[t];
                                      if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;
                                      const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                      const float length = static_cast<float>(b.cars) * car.pitch, at = (b.drives > 0 ? length : 0.f) + b.drives * 4.5f;
                                      const Placed q = signal_detail::on_track(g, b, at, -b.side * 1.92f, b.drives > 0 ? 0.f : PI_F);
                                      placed.push_back(q);
                                      // Where the front of the train on this track is, measured the way it drives. Shared tracks take whichever kind is in.
                                      float front = -1e5f;
                                      for (int one : {static_cast<int>(t), b.shares}) {
                                        if (one < 0 || std::fabs(g.gone[static_cast<size_t>(one)]) > 400) continue;
                                        const Berth &o = g.floor->trains[static_cast<size_t>(one)];
                                        const float mine = static_cast<float>(o.cars) * g.floor->cars[static_cast<size_t>(o.car)].pitch;
                                        front = std::max(front, b.drives * ((b.drives > 0 ? mine : 0.f) + g.gone[static_cast<size_t>(one)]));
                                      }
                                      const float past = front - b.drives * at;  // how far the front is past the signal
                                      const int lit = past > -2 && past < length + 55 ? 0 : past >= length + 55 && past < length + 130 ? 1 : 2;
                                      const Sprites::Color colors[] = {{7, .25f, .15f, 1, 1}, {7, 3.4f, .35f, 1, 1}, {.25f, 6.5f, 1.1f, 1, 1}};
                                      const float heads[] = {2.12f, 1.90f, 1.68f};  // red over yellow over green on the top head
                                      signal_detail::lamp(g, q, heads[lit], colors[lit]);
                                      signal_detail::lamp(g, q, lit == 0 ? 1.32f : .88f, lit == 0 ? colors[0] : colors[2]);
                                    }
                                  }});

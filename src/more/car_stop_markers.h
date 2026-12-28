#pragma once
// A yellow plate beside every track where the front of the train belongs, and an S just past it.
namespace car_stop_detail {
inline Placed on_track(Game &g, const Berth &b, float s, float right, float turn = 0) {
  const Stand a = b.track(s);
  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(right, 0);
  Placed q{p.x + shift.x, a.y, p.z + shift.z, a.at.turn + turn};
  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
  return q;
}
}  // namespace car_stop_detail

static Idea car_stop_markers({.name = "car_stop_markers",
                              .about = "Yellow plates mark where each train stops", .part = true,
                              .things =
                                  [](Game &g, const View &, const Zones &seen) {
                                    if (!g.riding()) return;
                                    for (const char *name : {"car_stop_markers", "marker_10", "marker_s"}) g.station->rooms.piece(name).placed.clear();
                                    for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                      const Berth &b = g.floor->trains[t];
                                      if (!seen[static_cast<size_t>(b.zone)]) continue;
                                      // The two kinds of train on a Broadway track are not the same length, so that track keeps both plates.
                                      const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                      const float length = static_cast<float>(b.cars) * car.pitch, front = b.drives > 0 ? length : 0.f;
                                      const float turn = b.drives > 0 ? 0.f : PI_F, side = -b.side * 1.88f;
                                      g.station->rooms.piece(b.cars >= 10 ? "marker_10" : "car_stop_markers").placed.push_back(car_stop_detail::on_track(g, b, front + b.drives * 1.2f, side, turn));
                                      if (b.shares < 0 || b.shares > static_cast<int>(t))
                                        g.station->rooms.piece("marker_s").placed.push_back(car_stop_detail::on_track(g, b, front + b.drives * 5.5f, side, turn));
                                    }
                                  }});

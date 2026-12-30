#pragma once
// Three stations are stacked here, so something is almost always moving through the floor. This
// only counts trains you cannot see, and it goes by how fast they are really going and how close
// the closest car is, floors and all.
namespace trains_below {
inline Idea idea{{.name = "trains_below", .about = "trains on the other levels", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const size_t here = g.floor->zone[g.here()];
  const std::string &zone = g.floor->zones[here];
  const float street = zone.starts_with("up_") ? .3f : zone.starts_with("st_") || zone.starts_with("ex_") ? .6f : 1.f;
  const Berth::Moved m = g.where();
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (here == static_cast<size_t>(b.zone) || g.floor->sees[here][static_cast<size_t>(b.zone)] || !g.trip.trains[i].visit(g.trip.clock)) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .1f);
    if (now > 1e5f || was > 1e5f) continue;
    const float fast = std::fabs(now - was) / .1f;
    if (fast < 1.5f) continue;
    float close = 1e9f;
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      close = std::min(close, std::hypot(at.x + shift.x - g.you.x - m.at.x, at.z + shift.z - g.you.z - m.at.z));
    }
    s.loop("trains_below", .16f * street * std::min(1.f, fast / 9) / (1 + close * close / 1600), .5f, .85f + .25f * std::min(1.f, fast / Train::FULL));
  }
}}};
}

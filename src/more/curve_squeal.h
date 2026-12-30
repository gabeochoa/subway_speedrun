#pragma once
// The 4 5 6 platforms sit on a curve sharp enough that the station is known for the noise. Every
// train screeches coming in, goes quiet as it stops, and screeches again pulling out. The level
// follows the nearest moving train down there, so it is loudest beside you and only a thin edge
// of it reaches the mezzanine.
namespace curve_squeal {
inline Idea idea{{.name = "curve_squeal", .about = "the curve under the 4 5 6", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!b.name.starts_with("lex_") || !g.trip.trains[i].visit(g.trip.clock)) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .1f);
    if (now > 1e5f || was > 1e5f) continue;
    const float fast = std::fabs(now - was) / .1f;
    if (fast < .7f) continue;  // standing, or creeping the last metre: the curve lets go
    // How close the closest car is, because a train is a hundred and fifty metres long.
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 30);
      if (e.volume > best.volume) best = e;
    }
    const bool in_sight = here == static_cast<size_t>(b.zone) || g.floor->sees[here][static_cast<size_t>(b.zone)];
    const float moving = std::min(1.f, (fast - .7f) / 3.5f) * (.72f + .28f * std::min(1.f, fast / Train::FULL));
    const float inside = g.inside() == static_cast<int>(i) ? .55f : 1.f;
    s.loop("curve_squeal", .32f * moving * best.volume * (in_sight ? 1.f : .16f) * inside, best.pan, .95f + .07f * std::min(1.f, fast / Train::FULL));
  }
}}};
}

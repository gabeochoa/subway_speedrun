#pragma once
// The 4 5 6 curve is the loudest place in Union Square. The squeal was already at the right
// pitch; what was missing in the walks was the dense roar of wheels under it, for the whole curve.
namespace lex_loud {
inline Idea idea{{.name = "lex_loud", .about = "the 4 5 6 in the curve, loud", .part = true, .sound = [](Game &g, Sounds &s, float) {
  if (!g.riding() || g.trip.trains.size() != g.floor->trains.size()) return;
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!b.name.starts_with("lex_") || !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .1f);
    if (now > 1e5f || was > 1e5f) continue;
    const float fast = std::fabs(now - was) / .1f;
    Game::Ear best{g.inside() == static_cast<int>(i) ? 1.f : 0.f, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 12 && g.inside() != static_cast<int>(i); k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 12).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 16);
      if (e.volume > best.volume) best = e;
    }
    if (fast > .4f) {
      const float moving = std::min(1.f, std::max(0.f, fast - .4f) / 7);
      s.loop("lex_roll", .56f * moving * best.volume * (g.inside() == static_cast<int>(i) ? .55f : 1.f), best.pan, .72f + .42f * moving);
    }
  }
}}};
}

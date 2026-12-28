#pragma once
// A train lets its air out just after it stops, before the doors open. You hear it settle.
namespace brake_air {
inline Idea idea{{.name = "brake_air", .about = "air after a train stops", .part = true, .sound = [](Game &g, Sounds &s, float dt) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v || g.trip.clock < v->due + .25f || g.trip.clock - dt >= v->due + .25f) continue;
    if (here != static_cast<size_t>(b.zone) && !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 24; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 24).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 24);
      if (e.volume > best.volume) best = e;
    }    s.once("brake_air", .50f * best.volume * (g.inside() == static_cast<int>(i) ? .5f : 1.f), 1, best.pan);
  }
}}};
}

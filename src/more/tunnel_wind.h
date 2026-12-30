#pragma once
// The platform feels a train before it sees one. Air comes out of the tunnel for a few seconds,
// harder and harder, and then the train itself takes over.
namespace tunnel_wind {
inline Idea idea{{.name = "tunnel_wind", .about = "air ahead of a train", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const size_t here = g.floor->zone[g.here()];
  if (g.inside() >= 0) return;
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v || !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    const float before = v->due - g.trip.clock;
    if (before < .4f || before > 11) continue;
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 60);
      if (e.volume > best.volume) best = e;
    }    const float coming = std::pow(1 - before / 11, 2.2f) * std::min(1.f, before / 1.4f);
    s.loop("tunnel_wind", .38f * coming * best.volume, best.pan, .9f + .18f * coming);
  }
}}};
}

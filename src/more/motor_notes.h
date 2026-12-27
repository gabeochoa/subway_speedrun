#pragma once
// A 4 5 6 train pulling out sings three rising notes, each one held, the way its drive steps up.
// Beside the train is best, inside it is muffled a little, and from the mezzanine you do not get it.
namespace motor_notes {
inline Idea idea{{.name = "motor_notes", .about = "three notes pulling out", .sound = [](Game &g, Sounds &s, float dt) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!b.name.starts_with("lex_") || !v || g.trip.clock < v->leaves + .15f || g.trip.clock - dt >= v->leaves + .15f) continue;
    if (here != static_cast<size_t>(b.zone) && !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 26);
      if (e.volume > best.volume) best = e;
    }
    s.once("motor_notes", .95f * best.volume * (g.inside() == static_cast<int>(i) ? .62f : 1.f), 1, best.pan);
  }
}}};
}

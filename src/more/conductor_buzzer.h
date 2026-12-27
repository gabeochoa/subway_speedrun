#pragma once
// Two buzzes after the doors shut, the conductor telling the operator the train is clear to go.
// It lands in the little pause where nothing else happens, which is exactly where it belongs.
namespace conductor_buzzer {
inline Idea idea{{.name = "conductor_buzzer", .about = "the conductor's buzzer", .sound = [](Game &g, Sounds &s, float dt) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v || g.trip.clock < v->leaves - .75f || g.trip.clock - dt >= v->leaves - .75f) continue;
    if (here != static_cast<size_t>(b.zone) && !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 18);
      if (e.volume > best.volume) best = e;
    }    s.once("conductor_buzzer", .9f * best.volume, 1, best.pan);
  }
}}};
}

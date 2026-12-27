#pragma once
// Now and then an operator leans on the horn coming into the station, usually because somebody is
// standing where they should not be. Each kind of car has the horn measured from its own kind.
// It is rare, so it stays an event.
namespace tunnel_horn {
inline Idea idea{{.name = "tunnel_horn", .about = "a horn in the tunnel", .sound = [](Game &g, Sounds &s, float dt) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v || !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    // One arrival in five, and the seed decides which, so the same trip always sounds the same.
    const uint32_t dice = Crowd::scramble(g.crowd.seed ^ static_cast<uint32_t>(i * 8191 + static_cast<int>(v->due)));
    if (Crowd::share(dice, 5) > .22f) continue;
    const float when = v->due - 6.5f - 3 * Crowd::share(dice, 6);
    if (g.trip.clock < when || g.trip.clock - dt >= when) continue;
    const int kind = b.services[static_cast<size_t>(v->service)].car;
    const Car &car = g.floor->cars[static_cast<size_t>(kind >= 0 ? kind : b.car)];
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (float along : {g.gone[i], g.gone[i] + static_cast<float>(b.cars) * car.pitch}) {
      const Frame at = b.track(along).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 55);
      if (e.volume > best.volume) best = e;
    }
    s.once(std::format("tunnel_horn_{}", car.name == "r62s" ? "r62" : car.name), .95f * best.volume, .995f + .01f * Crowd::share(dice, 7), best.pan);
  }
}}};
}

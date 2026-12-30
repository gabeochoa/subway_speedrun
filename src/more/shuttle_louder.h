#pragma once
// The shuttle is the loudest platform in the station. A short old train comes in hard under a
// low ceiling, brakes screeching, settles against the end of the line, and leaves the same way. In real footage it stands several decibels
// farther over its platform than a 1, 2 or 3 does over theirs, and phones squash that.
namespace shuttle_louder {
inline Idea idea{{.name = "shuttle_louder", .about = "the shuttle, way louder", .part = true, .heard = [](Game &g, Sounds &, Sounds::Moment &m) {
  // The train already in the game, at the strength this platform really gets. Between trains
  // nothing here runs at all, because the difference is what makes it loud.
  if (!g.riding() || g.trip.trains.size() != g.floor->trains.size()) return;
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!b.name.starts_with("shuttle") || !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .1f);
    if (now < 1e5f && was < 1e5f) m.train = std::max(m.train, std::min(.82f, std::fabs(now - was) / .1f / 6));
  }
}, .sound = [](Game &g, Sounds &s, float dt) {
  if (!g.riding() || g.trip.trains.size() != g.floor->trains.size()) return;
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    const Berth &b = g.floor->trains[i];
    if (!b.name.starts_with("shuttle") || !g.floor->sees[here][static_cast<size_t>(b.zone)]) continue;
    const Train::Visit *v = g.trip.trains[i].visit(g.trip.clock);
    if (!v) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .1f);
    if (now > 1e5f || was > 1e5f) continue;
    const float fast = std::fabs(now - was) / .1f;
    Game::Ear best{g.inside() == static_cast<int>(i) ? 1.f : 0.f, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 12 && g.inside() != static_cast<int>(i); k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 12).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 22);
      if (e.volume > best.volume) best = e;
    }
    if (fast > .4f) {
      const float moving = std::min(1.f, fast / 8);
      s.loop("shuttle_roll", .55f * moving * best.volume, best.pan, .72f + .42f * moving);
      const bool last_second = (g.trip.clock > v->due - 1.2f && g.trip.clock < v->due + .2f) || (g.trip.clock > v->leaves && g.trip.clock < v->leaves + 1);
      if (last_second && fast > .4f) s.loop("shuttle_brake", .38f * best.volume, best.pan, .82f + .25f * std::min(1.f, fast / 10));
    }
    if (g.trip.clock >= v->due + .1f && g.trip.clock - dt < v->due + .1f) s.once("shuttle_bump", .85f * best.volume, 1, best.pan);
  }
}}};
}

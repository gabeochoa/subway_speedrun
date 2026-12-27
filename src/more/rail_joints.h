#pragma once
// Wheels over the joints, slower and slower as a train comes in. It is counted off the distance
// the train has really covered, so nothing has to be timed or faked.
namespace rail_joints {
inline std::array<float, 16> was;
inline std::array<int, 16> hits;
inline bool fresh = true;
inline Idea idea{{.name = "rail_joints", .about = "wheels over the joints", .start = [](Game &) { fresh = true, hits.fill(0); }, .sound = [](Game &g, Sounds &s, float) {
  const size_t here = g.floor->zone[g.here()];
  for (size_t i = 0; i < g.trip.trains.size() && i < was.size(); i++) {
    const Berth &b = g.floor->trains[i];
    const float now = g.trip.trains[i].along(g.trip.clock);
    if (now > 1e5f || fresh || std::fabs(now - was[i]) > 6) { was[i] = now; continue; }  // a film that skipped ahead is not a train crossing forty joints
    if (std::floor(now / 4.6f) == std::floor(was[i] / 4.6f)) continue;
    const float fast = std::fabs(now - g.trip.trains[i].along(g.trip.clock - .1f)) / .1f;
    was[i] = now;
    if (fast > 1e4f || fast < 1.2f || (here != static_cast<size_t>(b.zone) && !g.floor->sees[here][static_cast<size_t>(b.zone)])) continue;
    Game::Ear best{0, .5f};
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    for (int k = 0; k <= 8; k++) {
      const Frame at = b.track(g.gone[i] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 8).at;
      const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 22);
      if (e.volume > best.volume) best = e;
    }    s.once(std::format("rail_joints{}", hits[i]++ % 3), .9f * best.volume * (.35f + .65f * std::min(1.f, fast / 11)) * (g.inside() == static_cast<int>(i) ? .7f : 1.f), .96f + .08f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(hits[i])), best.pan);
  }
  fresh = false;
}}};
}

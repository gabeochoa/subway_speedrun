#pragma once
// Other people tap in too. Only in: a reader has nothing to say to somebody leaving, so the
// direction through the gate decides whether there is a sound at all.
namespace turnstile_others {
inline std::vector<float> quiet;
inline int played = 0;
inline float last = -10;
inline Idea idea{{.name = "turnstile_others", .about = "other people at the gates", .part = true, .start = [](Game &) { quiet.clear(); played = 0; last = -10; }, .sound = [](Game &g, Sounds &s, float dt) {
  if (quiet.size() < g.crowd.x.size()) quiet.resize(g.crowd.x.size(), 0);
  const Berth::Moved me = g.where();
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    quiet[i] = std::max(0.f, quiet[i] - dt);
    if (quiet[i] > 0 || std::hypot(g.crowd.vx[i], g.crowd.vz[i]) < .3f) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    const Spot shift = g.floor->shift[zone];
    if (std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z) > 16) continue;
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 6);
    if (e.volume < .08f) continue;
    for (const FloorPlan::Gate &gate : g.floor->gates) {
      if (g.crowd.vx[i] * gate.out.x + g.crowd.vz[i] * gate.out.z > -.3f) continue;  // leaving, or not really going in
      if (std::fabs(gate.aside(g.crowd.x[i], g.crowd.z[i])) > .45f || std::fabs(gate.past(g.crowd.x[i], g.crowd.z[i])) > .55f) continue;
      quiet[i] = 6;
      if (g.crowd.time() - last > .35f) last = g.crowd.time(), s.once(std::format("turnstile_others{}", played++ % 3), .38f * e.volume, 1, e.pan);
      break;
    }
  }
}}};
}

#pragma once
// Somebody in the crowd is dragging a case, and you can hear them coming before you see them.
// The wheels run at the speed that person is really walking.
namespace suitcase_wheels {
inline Idea idea{{.name = "suitcase_wheels", .about = "a case over the tiles", .part = true, .sound = [](Game &g, Sounds &s, float) {
  if (g.inside() >= 0) return;
  const Berth::Moved me = g.where();
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    if (Crowd::share(g.crowd.dice[i], 97) > .045f) continue;
    const float fast = std::hypot(g.crowd.vx[i], g.crowd.vz[i]);
    if (fast < .4f || g.crowd.rest[i] > .5f) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()] && !g.floor->sees[g.floor->zone[g.here()]][zone]) continue;
    const Spot shift = g.floor->shift[zone];
    if (std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z) > 9) continue;
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 4.5f);
    s.loop("suitcase_wheels", .35f * e.volume * std::min(1.f, fast / 1.3f), e.pan, .72f + .35f * std::min(1.4f, fast / 1.3f));
  }
}}};
}

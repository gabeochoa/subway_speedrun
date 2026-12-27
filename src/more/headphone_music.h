#pragma once
// Stand close enough to the right person and you can hear the top of whatever they are listening to.
namespace headphone_music {
inline Idea idea{{.name = "headphone_music", .about = "music from earbuds", .sound = [](Game &g, Sounds &s, float) {
  const Berth::Moved me = g.where();
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    if (Crowd::share(g.crowd.dice[i], 91) > .16f) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()]) continue;
    const Spot shift = g.floor->shift[zone];
    if (std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z) > 3.2f) continue;
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 1.5f);
    s.loop("headphone_music", 1.35f * e.volume, e.pan);
  }
}}};
}

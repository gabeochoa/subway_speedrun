#pragma once
// An accordion player on the long mezzanine, where a waltz has room to travel.
namespace accordion {
inline Idea idea{{.name = "accordion", .about = "an accordion waltz",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("strip", -38.7f, 118.5f), 251, 25.62f, CrowdView::SQUEEZING); s.idle = std::fmod(g.crowd.time() * 1.250f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("strip", -38.7f, 118.5f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 11);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("accordion_close", .92f * ear.volume * near, ear.pan);
    s.loop("accordion_far", .92f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

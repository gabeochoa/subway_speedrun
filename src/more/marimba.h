#pragma once
// A marimba where the mezzanine opens out, because it needs the room.
namespace marimba {
inline Idea idea{{.name = "marimba", .about = "a marimba",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("out_15", 63.8f, 67.8f), 230, 10.62f, CrowdView::KEYS); s.idle = std::fmod(g.crowd.time() * 1.600f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("out_15", 63.8f, 67.8f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 11);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("marimba_close", .78f * ear.volume * near, ear.pan);
    s.loop("marimba_far", .78f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

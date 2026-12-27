#pragma once
// Two congas on the 4 5 6 platform, played with hands rather than sticks.
namespace hand_drums {
inline Idea idea{{.name = "hand_drums", .about = "congas on the platform",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("lex_down", 38.8f, 103.0f), 180, 28.62f, CrowdView::DRUMMING); s.idle = std::fmod(g.crowd.time() * 1.800f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("lex_down", 38.8f, 103.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 10);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("hand_drums_close", .95f * ear.volume * near, ear.pan);
    s.loop("hand_drums_far", .95f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

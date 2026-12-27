#pragma once
// A bamboo flute at the far end of the uptown platform, where the tunnel starts.
namespace bamboo_flute {
inline Idea idea{{.name = "bamboo_flute", .about = "a bamboo flute",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("lex_up", 142.0f, -77.8f), 329, 18.62f, CrowdView::FLUTE); s.idle = std::fmod(g.crowd.time() * 0.633f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("lex_up", 142.0f, -77.8f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 10);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("bamboo_flute_close", .95f * ear.volume * near, ear.pan);
    s.loop("bamboo_flute_far", .95f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

#pragma once
// A slow blues on the L platform: guitar in the lap, harmonica on a rack, one foot keeping time.
namespace guitar_and_harmonica {
inline Idea idea{{.name = "guitar_and_harmonica", .about = "a blues guitarist on the L",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("l", -76.8f, -1.0f), 90, 23.50f, CrowdView::STRUMMING_SITTING); s.idle = std::fmod(g.crowd.time() / .909f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("l", -76.8f, -1.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 10);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("guitar_and_harmonica_close", .55f * ear.volume * close_by, ear.pan);
    s.loop("guitar_and_harmonica_far", .55f * ear.volume * (1 - close_by * .82f), ear.pan);
  }}};
}

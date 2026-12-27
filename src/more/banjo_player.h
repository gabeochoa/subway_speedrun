#pragma once
// A banjo at the top of the stairs, where the street can have the rolls.
namespace banjo_player {
inline Idea idea{{.name = "banjo_player", .about = "a banjo on the street",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("up_see", 124.0f, -11.0f), 90, 23.62f, CrowdView::STRUMMING); s.idle = std::fmod(g.crowd.time() * 2.200f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("up_see", 124.0f, -11.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("banjo_player_close", .92f * ear.volume * near, ear.pan);
    s.loop("banjo_player_far", .92f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

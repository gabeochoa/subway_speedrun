#pragma once
// A cheap keyboard on a stand by the turnstiles, with an amplifier the size of a shoe box.
namespace keyboard_player {
inline Idea idea{{.name = "keyboard_player", .about = "a keyboard by the turnstiles",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("out_lw", -31.6f, -10.78f), 91, 21.62f, CrowdView::KEYS); s.idle = std::fmod(g.crowd.time() * 1.200f, 2.f); out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("out_lw", -31.6f, -10.78f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("keyboard_player_close", .78f * ear.volume * near, ear.pan);
    s.loop("keyboard_player_far", .78f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

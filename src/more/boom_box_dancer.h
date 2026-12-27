#pragma once
// A boom box on the pavement and somebody waiting beside it, nodding along.
namespace boom_box_dancer {
inline Idea idea{{.name = "boom_box_dancer", .about = "a boom box on the street",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("up_16", -66.0f, 186.0f), 180, 26.62f, CrowdView::BUSY + 1); s.idle = 14; out.push_back(s); }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("up_16", -66.0f, 186.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("boom_box_dancer_close", .92f * ear.volume * near, ear.pan);
    s.loop("boom_box_dancer_far", .92f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

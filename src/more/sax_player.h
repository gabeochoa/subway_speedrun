#pragma once
// A saxophone player has the wall in the hall over Broadway, case open in front of him. His tune carries a long way in tile.
namespace sax_player {
inline bool here(Game &g) { return g.riding() && musicians::there("sax_player", g.station->name, g.options.seed.number()); }
inline Idea idea{{.name = "sax_player", .about = "A saxophone player plays in the hall", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (here(g)) { auto s = g.somebody(g.place("hall", -9.49f, 57.81f), 246, 20.50f, CrowdView::FLUTE); s.idle = std::fmod(g.crowd.time() / 1.667f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    // The horn goes where his breath takes him, which is as far as his own pose leans, so the
    // mouthpiece stays at his lips and his fingers stay on the pearls.
    auto &placed = g.station->rooms.piece("sax_player").placed;
    placed.clear();
    g.station->rooms.piece("sax_case").placed.clear();
    if (!here(g)) return;
    g.station->rooms.piece("sax_case").placed.push_back(Game::stands(g.place("hall", -9.49f, 57.81f), 246));
    const float idle = std::fmod(g.crowd.time() / 1.667f, 2.f), t = 1 - 2 * std::fabs(idle - 1);
    Placed p = Game::stands(g.place("hall", -9.49f, 57.81f), 246);
    const float x = -.019f * t, z = .026f * t;
    p.x += std::cos(p.turn) * x + std::sin(p.turn) * z, p.z += -std::sin(p.turn) * x + std::cos(p.turn) * z, p.y -= .021f * t;
    placed.push_back(p);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("hall", -9.49f, 57.81f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 9);
    if (ear.volume > .003f) s.loop("sax_tune", .28f * ear.volume, ear.pan);
  }}};
}

#pragma once
// A drummer sits on a crate in the corridor east, playing buckets. You can hear him well before you turn the corner.
namespace bucket_drummer {
inline Idea idea{{.name = "bucket_drummer", .about = "A drummer plays buckets in the corridor east",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("link_e", 23.10f, 51.85f), 194, 24.50f, CrowdView::DRUMMING); s.idle = std::fmod(g.crowd.time() / .577f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    // Each stick moves as far as the wrist holding it, a hand down on every beat of the groove.
    const float idle = std::fmod(g.crowd.time() / .577f, 2.f), t = 1 - 2 * std::fabs(idle - 1);
    for (const auto &[piece, x, y, z] : {std::tuple{"bucket_stick_r", -.030f, .065f, -.025f},
                                         std::tuple{"bucket_stick_l", .030f, -.065f, .020f}}) {
      auto &placed = g.station->rooms.piece(piece).placed;
      placed.clear();
      if (!g.riding()) continue;
      Placed p = Game::stands(g.place("link_e", 23.10f, 51.85f), 194);
      p.x += (std::cos(p.turn) * x + std::sin(p.turn) * z) * t, p.z += (-std::sin(p.turn) * x + std::cos(p.turn) * z) * t, p.y += y * t;
      placed.push_back(p);
    }
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("link_e", 23.10f, 51.85f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 7);
    if (ear.volume > .003f) s.loop("bucket_drums", 1.25f * ear.volume, ear.pan);
  }}};
}

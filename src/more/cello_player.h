#pragma once
// A cellist sitting in the gallery over the 4 5 6, where a low line can hum the whole corridor.
namespace cello_player {
inline Idea idea{{.name = "cello_player", .about = "a cellist in the gallery",
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (g.riding()) { auto s = g.somebody(g.place("gallery_d", 42.5f, 69.0f), 180, 9.62f, CrowdView::BOWING_SITTING); s.idle = std::fmod(g.crowd.time() * 0.867f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    auto &placed = g.station->rooms.piece("cello_bow").placed;
    placed.clear();
    if (!g.riding()) return;
    const float idle = std::fmod(g.crowd.time() * 0.867f, 2.f), stroke = .09f * (1 - 2 * std::fabs(idle - 1));
    Placed p = Game::stands(g.place("gallery_d", 42.5f, 69.0f), 180);
    p.x += std::cos(p.turn) * stroke, p.z -= std::sin(p.turn) * stroke;  // along the bow, with the hand
    placed.push_back(p);
  },
  .sound = [](Game &g, Sounds &s, float) {
    const Game::Place at = g.place("gallery_d", 42.5f, 69.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 11);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float near = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("cello_player_close", .45f * ear.volume * near, ear.pan);
    s.loop("cello_player_far", .45f * ear.volume * (1 - near * .82f), ear.pan);
  }}};
}

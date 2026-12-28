#pragma once
// A cellist sitting in the gallery over the 4 5 6, where a low line can hum the whole corridor.
namespace cello_player {
inline bool here(Game &g) { return g.riding() && musicians::there("cello_player", g.station->name, g.options.seed.number()); }
inline Idea idea{{.name = "cello_player", .about = "a cellist in the gallery", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (here(g)) { auto s = g.somebody(g.place("gallery_d", 42.5f, 69.0f), 180, 9.52f, CrowdView::BOWING_SITTING); s.idle = std::fmod(g.crowd.time() / 2.308f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    // The bow slides along the strings with her right hand, two beats a stroke, from the same
    // clock her pose runs on. The hair stays on the strings and the frog stays under her fingers.
    auto &placed = g.station->rooms.piece("cello_bow").placed;
    placed.clear();
    g.station->rooms.piece("cello_player").placed.clear();
    if (!here(g)) return;
    g.station->rooms.piece("cello_player").placed.push_back(Game::stands(g.place("gallery_d", 42.5f, 69.0f), 180));
    const float idle = std::fmod(g.crowd.time() / 2.308f, 2.f), t = 1 - 2 * std::fabs(idle - 1);
    Placed p = Game::stands(g.place("gallery_d", 42.5f, 69.0f), 180);
    const float x = -.986f * .095f * t, z = .109f * .095f * t;
    p.x += std::cos(p.turn) * x + std::sin(p.turn) * z, p.z += -std::sin(p.turn) * x + std::cos(p.turn) * z, p.y += .125f * .095f * t;
    placed.push_back(p);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("gallery_d", 42.5f, 69.0f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 11);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("cello_player_close", .45f * ear.volume * close_by, ear.pan);
    s.loop("cello_player_far", .45f * ear.volume * (1 - close_by * .82f), ear.pan);
  }}};
}

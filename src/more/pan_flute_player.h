#pragma once
// The flute player at the railing over the downtown N Q R W stairs in the hall, playing to a backing
// track out of two speakers on the floor. You hear him from either end of the mezzanine.
namespace pan_flute_player {
inline bool here(Game &g) { return g.riding() && musicians::there("pan_flute_player", g.station->name, g.options.seed.number()); }
inline Idea idea{{.name = "pan_flute_player", .about = "a flute player at the railing in the hall", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (here(g)) { auto s = g.somebody(g.place("hall", -14.09f, 36.42f), 70, 25.50f, CrowdView::FLUTE); s.idle = std::fmod(g.crowd.time() / 3.243f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    // His headdress and the flute go where his breath takes him, which is as far as the pose sways.
    auto &placed = g.station->rooms.piece("pan_flute_headdress").placed;
    placed.clear();
    g.station->rooms.piece("pan_flute_player").placed.clear();
    if (!here(g)) return;
    g.station->rooms.piece("pan_flute_player").placed.push_back(Game::stands(g.place("hall", -14.09f, 36.42f), 70));
    const float idle = std::fmod(g.crowd.time() / 3.243f, 2.f), t = 1 - 2 * std::fabs(idle - 1), sway = .018f * t;
    Placed p = Game::stands(g.place("hall", -14.09f, 36.42f), 70);
    p.x += -std::cos(70 * DEG2RAD) * sway, p.z -= std::sin(70 * DEG2RAD) * sway, p.y += .006f * t;
    placed.push_back(p);
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = g.place("hall", -14.09f, 36.42f);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 12);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("pan_flute_close", .42f * ear.volume * close_by, ear.pan);
    s.loop("pan_flute_far", .42f * ear.volume * (1 - close_by * .82f), ear.pan);
  }}};
}

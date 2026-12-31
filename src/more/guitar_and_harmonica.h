#pragma once
// A slow blues on the L platform: guitar in the lap, harmonica on a rack, one foot keeping time.
namespace guitar_and_harmonica {
inline bool here(Game &g) { return g.riding() && (musicians::there("guitar_and_harmonica", g.station->name, g.options.seed.number()) || musicians::there("fulton_guitar", g.station->name, g.options.seed.number())); }
inline Game::Place spot(Game &g) { return g.station->name == "fulton_st" ? g.place("dey", -158.12f, -44.12f) : g.place("l", -76.8f, -1.0f); }
inline float faces(Game &g) { return g.station->name == "fulton_st" ? 0.f : 90.f; }
inline Idea idea{{.name = "guitar_and_harmonica", .about = "a blues guitarist on the L", .part = true,
  .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
    if (here(g)) { auto s = g.somebody(spot(g), faces(g), 23.50f, CrowdView::STRUMMING_SITTING); s.idle = std::fmod(g.crowd.time() / .909f, 2.f); out.push_back(s); }
  },
  .things = [](Game &g, const View &, const Zones &) {
    auto &placed = g.station->rooms.piece("guitar_and_harmonica").placed;
    placed.clear();
    if (here(g)) placed.push_back(Game::stands(spot(g), faces(g)));
  },
  .sound = [](Game &g, Sounds &s, float) {
    if (!here(g)) return;
    const Game::Place at = spot(g);
    const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 10);
    if (ear.volume <= .002f) return;
    const Berth::Moved me = g.where();
    const float off = std::hypot(at.at.x - g.you.x - me.at.x, at.at.z - g.you.z - me.at.z);
    const float close_by = std::clamp(1 - (off - 4) / 18, 0.f, 1.f);
    s.loop("guitar_and_harmonica_close", .55f * ear.volume * close_by, ear.pan);
    s.loop("guitar_and_harmonica_far", .55f * ear.volume * (1 - close_by * .82f), ear.pan);
  }}};
}

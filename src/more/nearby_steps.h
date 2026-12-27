#pragma once
// The crowd was a murmur with nobody in it. People close to you have shoes now, and each person
// keeps theirs: heels, sneakers or boots, landing when their feet really land.
namespace nearby_steps {
inline std::vector<float> phase;
inline int played = 0;
inline Idea idea{{.name = "nearby_steps", .about = "other people's steps", .start = [](Game &) { phase.clear(); }, .sound = [](Game &g, Sounds &s, float) {
  if (phase.size() < g.crowd.x.size()) phase.resize(g.crowd.x.size(), -1);
  const Berth::Moved me = g.where();
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    const float now = g.crowd.phase[i], was = phase[i];
    phase[i] = now;
    if (was < 0 || g.crowd.rest[i] > .5f) continue;
    const float went = now - was + (now < was - .5f ? 1.f : 0.f);
    if (went <= 0 || went > .3f) continue;
    // A foot lands at each end of the stride.
    const bool landed = std::floor(was * 2) != std::floor((was + went) * 2);
    const float fast = std::hypot(g.crowd.vx[i], g.crowd.vz[i]);
    if (!landed || fast < .35f) continue;
    const size_t zone = g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))];
    if (zone != g.floor->zone[g.here()] && !g.floor->sees[g.floor->zone[g.here()]][zone]) continue;
    const Spot shift = g.floor->shift[zone];
    if (std::hypot(g.crowd.x[i] + shift.x - g.you.x - me.at.x, g.crowd.z[i] + shift.z - g.you.z - me.at.z) > 9) continue;
    const Game::Ear e = g.ear(g.crowd.x[i] + shift.x, g.crowd.z[i] + shift.z, zone, 2.4f);
    if (e.volume < .05f) continue;
    const float shoes = Crowd::share(g.crowd.dice[i], 61);
    const char *kind = shoes < .22f ? "heels" : shoes < .68f ? "sneakers" : "boots";
    s.once(std::format("nearby_{}{}", kind, played++ % 2), .58f * e.volume * (.55f + .45f * std::min(1.f, fast / 1.8f)), .95f + .1f * Crowd::share(g.crowd.dice[i], 62), e.pan);
  }
}}};
}

#pragma once
// Standing on an escalator mostly sounds like the machine: motor, chain and steps over the comb,
// steady the whole way. Every escalator in both stations, by how near it is, and a dead one silent.
namespace escalators_hum {
inline Idea idea{{.name = "escalators_hum", .about = "escalators take over the place", .part = true, .sound = [](Game &g, Sounds &s, float) {
  if (g.inside() >= 0) return;
  Game::Ear best{0, .5f};
  float rise = 0;
  for (size_t n = 0; n < g.station->escalators.size(); n++) {
    const Station::Moving &e = g.station->escalators[n];
    if (static_cast<int>(n) == dead_escalator::chosen(g)) continue;
    const Game::Ear heard = g.ear(e.at.x, e.at.z, static_cast<size_t>(e.at.own) - 1, 13);
    if (heard.volume > best.volume) best = heard, rise = e.shape.rise;
  }
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  if (zone.starts_with("seven_esc")) best = {std::max(best.volume, .9f), .5f}, rise = std::max(rise, 10.f);
  if (best.volume > .004f) s.loop(rise > 8 ? "seven_escalator" : "escalator_sound", .95f * best.volume, best.pan);
}}};
}

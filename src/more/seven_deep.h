#pragma once
// The 7 is eleven metres under the hall. You feel it through the escalator wells before you could
// call it a train, while the long escalators themselves clank and hum the whole way down.
namespace seven_deep {
inline Idea idea{{.name = "seven_deep", .about = "the 7 far below, and its escalators", .sound = [](Game &g, Sounds &s, float) {
  if (g.station->name != "times_sq") return;
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  float fast = 0;
  for (size_t i = 0; i < g.trip.trains.size(); i++) {
    if (!g.floor->trains[i].name.starts_with("seven")) continue;
    const float now = g.trip.trains[i].along(g.trip.clock), was = g.trip.trains[i].along(g.trip.clock - .2f);
    if (now < 1e5f && was < 1e5f) fast = std::max(fast, std::fabs(now - was) / .2f / Train::FULL);
  }
  const float where = zone == "seven" ? .45f : zone.starts_with("seven_") ? 1.f : zone.starts_with("hall42") || zone == "lower" || zone.starts_with("pa_") ? .62f : 0.f;
  if (fast > .02f && where) s.loop("seven_rumble", .45f * where * std::min(1.f, fast * 1.25f), .5f, .82f + .25f * std::min(1.f, fast));
  Game::Ear best{0, .5f};
  for (size_t n = 0; n < g.station->escalators.size(); n++) { const Station::Moving &e = g.station->escalators[n]; if (static_cast<int>(n) == dead_escalator::chosen(g)) continue;  // a dead bank does not hum
    if (e.shape.rise < 8) continue;
    const Game::Ear heard = g.ear(e.at.x, e.at.z, static_cast<size_t>(e.at.own) - 1, 16);
    if (heard.volume > best.volume) best = heard;
  }
  if (zone.starts_with("seven_esc")) best = {std::max(best.volume, .85f), .5f};
  if (best.volume > .004f && g.inside() < 0) s.loop("seven_escalator", .45f * best.volume, best.pan);
}}};
}

#pragma once
// Screens have a voice if you stand close enough: a thin electronic whine over a power-supply hum,
// strongest by the clocks inside and almost everywhere once you're up among the big screens.
namespace screens_hum {
inline Idea idea{{.name = "screens_hum", .about = "the whine of nearby screens", .sound = [](Game &g, Sounds &s, float) {
  if (g.station->name != "times_sq") return;
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  Game::Ear best{zone.starts_with("up_") ? .48f : 0.f, .5f};
  for (const Placed &p : g.station->rooms.piece("clock").placed) {
    if (!p.own) continue;
    const Game::Ear e = g.ear(p.x, p.z, static_cast<size_t>(p.own) - 1, 2.2f);
    if (e.volume > best.volume) best = e;
  }
  if (best.volume > .004f) s.loop("screens_hum", .55f * best.volume, best.pan);
}}};
}

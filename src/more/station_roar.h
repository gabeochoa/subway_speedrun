#pragma once
// Between trains a real station never goes quiet. Ventilation, trains elsewhere and people make a
// steady low body, loudest on a platform and least in a passage, and nothing on the street.
namespace station_roar {
inline Idea idea{{.name = "station_roar", .about = "the low body of the station", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  if (zone.starts_with("up_") || zone.starts_with("st_") || zone.starts_with("ex_")) return;
  bool platform = false;
  for (const Berth &b : g.floor->trains) platform |= static_cast<size_t>(b.zone) == g.floor->zone[g.here()];
  const bool passage = zone.contains("passage") || zone.contains("link") || zone.contains("ramp") || zone.contains("cut");
  float how = platform ? .42f : passage ? .28f : .35f;
  if (g.inside() >= 0) how *= .35f;
  s.loop("station_roar_a", how);
  s.loop("station_roar_b", how * .8f);
}}};
}

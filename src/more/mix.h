#pragma once
// The street over either station. Union Square has cars of its own to be near or far from, and
// this only ever asks for the same loop more quietly, so Times Square is not a silent street with
// station vents on it.
namespace street_traffic {
inline Idea idea{{.name = "mix", .about = "traffic on the street over either station", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  if (zone.starts_with("up_")) s.loop("traffic_pass", .40f);
  else if (zone.starts_with("st_") || zone.starts_with("ex_")) s.loop("traffic_pass", .16f);
}}};
}

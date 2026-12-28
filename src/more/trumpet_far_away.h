#pragma once
// Nobody to see. Now and then a trumpet somewhere else in the station plays one long phrase, and by
// the time it reaches you the concrete has taken everything but the shape of it.
namespace trumpet_far_away {
inline float when = 1e9f;
inline int phrases = 0;
inline Idea idea{{.name = "trumpet_far_away", .about = "a trumpet on another level", .start = [](Game &g) {
  phrases = 0, when = 12 + 30 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x7a11u), 0);
}, .sound = [](Game &g, Sounds &s, float) {
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 75 + 90 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x7a11u), static_cast<uint32_t>(++phrases));
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  if (now && !zone.starts_with("up_")) s.once("trumpet_far_away", .30f, .99f + .02f * static_cast<float>(phrases % 2), .38f + .24f * static_cast<float>(phrases % 2));
}}};
}

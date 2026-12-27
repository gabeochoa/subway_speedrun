#pragma once
// Now and then the loudspeakers say something, and nobody in the station could tell you what it was.
namespace pa_mumble {
inline float when = 1e9f;
inline int said = 0;
inline Idea idea{{.name = "pa_mumble", .about = "the loudspeakers", .start = [](Game &g) {
  said = 0, when = 8 + 20 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9a00u), 0);
}, .sound = [](Game &g, Sounds &s, float) {
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 36 + 40 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x9a00u), static_cast<uint32_t>(++said));
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  if (!now || zone.starts_with("up_") || zone.starts_with("st_")) return;
  s.once(std::format("pa_mumble{}", said % 2), g.inside() >= 0 ? .20f : .58f);
}}};
}

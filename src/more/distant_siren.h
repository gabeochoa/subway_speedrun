#pragma once
// A siren going past a few blocks away. Clear enough up on the street, a thread of it down the
// stairs, and nothing at all on the platforms.
namespace distant_siren {
inline float when = 1e9f;
inline int spells = 0;
inline Idea idea{{.name = "distant_siren", .about = "a siren far away", .start = [](Game &g) {
  spells = 0, when = 10 + 26 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x51e7u), 0);
}, .sound = [](Game &g, Sounds &s, float) {
  bool now = false;
  while (g.trip.clock >= when) now = g.trip.clock - when < .12f, when += 55 + 80 * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x51e7u), static_cast<uint32_t>(++spells));
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  const float out = zone.starts_with("up_") ? 1.f : zone.starts_with("st_") ? .38f : zone.starts_with("out_") ? .12f : 0.f;
  if (now && out > 0) s.once("distant_siren", .66f * out, .97f + .05f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(spells)), .35f + .3f * static_cast<float>(spells % 2));
}}};
}

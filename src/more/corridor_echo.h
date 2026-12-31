#pragma once
// The long corridors answer your steps. The platforms do not, because a crowd in coats is the best
// sound treatment there is, so this only happens where the station is long, tiled and empty enough.
namespace corridor_echo {
inline float steps = -1;
inline int played = 0;
inline Idea idea{{.name = "corridor_echo", .about = "echo in the corridors", .part = true, .start = [](Game &) { steps = -1; played = 0; }, .sound = [](Game &g, Sounds &s, float) {
  const float was = std::exchange(steps, g.you.steps);
  if (was < 0 || std::floor(g.you.steps) <= std::floor(was) || g.you.steps - was > .5f || g.inside() >= 0) return;
  const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
  const float room = zone == "strip" || zone == "north" ? 1.f : zone.starts_with("west") || zone.starts_with("link") || zone.starts_with("gallery") ? .8f : zone == "hall" || zone == "main" || zone == "cut" ? .45f : 0.f;
  if (room == 0) return;
  const float fast = std::hypot(g.you.vx, g.you.vz);
  const float pitch = .97f + .06f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(played));
  s.once(std::format("corridor_echo{}", played++ % 3), room * std::clamp(.11f + .07f * fast, 0.f, .4f), pitch, .5f);
}}};
}

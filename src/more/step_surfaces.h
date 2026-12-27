#pragma once
// Your own steps know what they are on. Steel stairs ring, the bumpy yellow edge crunches,
// pavement is dry and gritty, and a train floor sounds hollow. Tile stays the way it was.
namespace step_surfaces {
inline float steps = -1;
inline int played = 0;
inline Idea idea{{.name = "step_surfaces", .about = "steps on stairs and edges", .start = [](Game &) { steps = -1; }, .sound = [](Game &g, Sounds &s, float) {
  const float was = std::exchange(steps, g.you.steps);
  if (was < 0 || std::floor(g.you.steps) <= std::floor(was) || g.you.steps - was > .5f) return;
  const size_t here = g.here();
  const std::string &zone = g.floor->zones[g.floor->zone[here]];
  const char *what = g.inside() >= 0 ? "train" : zone.starts_with("up_") ? "street" : g.floor->steep[here] && !g.floor->belt[here] ? "stairs" : g.floor->beside[here] || g.floor->onto[here][0] ? "edge" : nullptr;
  if (!what) return;
  const float fast = std::hypot(g.you.vx, g.you.vz);
  s.once(std::format("step_{}{}", what, played++ % 3), std::clamp(.30f + .16f * fast, 0.f, .85f), .97f + .06f * Crowd::share(Crowd::scramble(g.crowd.seed), static_cast<uint32_t>(played)), int(std::floor(g.you.steps)) % 2 ? .56f : .44f);
}}};
}

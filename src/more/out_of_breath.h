#pragma once
// You get out of breath when you hurry, and you catch it again afterwards. It takes about ten
// seconds to build and fifteen to settle, with one deeper breath when you first stop. The
// breathing follows what you have actually been doing rather than the clock.
namespace out_of_breath {
inline float worked = 0, next = 0, since = 9, lasts = 1;  // since: how long ago this breath began. lasts: how long until the next one
inline int breaths = 0;
inline bool resting = false, deep = false;
inline float still = 0, deep_at = -100;
inline Idea idea{{.name = "out_of_breath", .about = "your breathing", .part = true, .start = [](Game &) { worked = 0, next = 0, since = 9, breaths = 0, resting = deep = false, still = 0, deep_at = -100; }, .sound = [](Game &g, Sounds &s, float dt) {
  const float fast = std::hypot(g.you.vx, g.you.vz);
  const float climbing = g.floor->steep[g.here()] && fast > .5f ? .35f : 0.f;
  const float want = std::clamp((fast - 2.0f) / 1.4f + climbing + (1 - g.you.breath) * .35f + (g.you.winded ? .3f : 0.f), 0.f, 1.f);
  worked += (want - worked) * (1 - std::exp(-dt / (want > worked ? 3.5f : 5.f)));
  if (fast > 1.5f) resting = false;
  still = fast < .5f ? still + dt : 0;  // stopped, not merely caught in the crowd for a step
  if (!resting && worked > .24f && still > 1.2f && g.crowd.time() - deep_at > 18) resting = deep = true, deep_at = g.crowd.time(), next = std::min(next, .15f);
  next -= dt, since += dt;
  if ((worked < .22f && !deep) || next > 0) return;
  const float uneven = .92f + .16f * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0xb12e), static_cast<uint32_t>(breaths));
  if (deep) {
    deep = false, next = 2.1f;
    s.once("breath_deep", .45f + .35f * worked, 1, .5f);
  } else {
    next = (1.78f - .38f * worked) * uneven;  // about once a second and a half, never metronomic
    s.once(std::format("breath_cycle{}", breaths % 8), .16f + .66f * worked, .98f + .04f * worked, .5f);
  }
  breaths++, since = 0, lasts = next;
}}};
}

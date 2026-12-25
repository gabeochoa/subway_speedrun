#pragma once
// Trains run to a timetable, so where one is depends only on the time. That keeps every restart identical.
#include "floor_plan.h"

struct Train {
  static constexpr float SLOWING = 7, FULL = 14;  // seconds to stop, and metres a second before that
  static constexpr float DOORS = .9f;             // seconds for the doors to slide
  static constexpr float AWAY = 1e6f;
  struct Visit { float due, leaves; };            // stopped from one to the other
  std::vector<Visit> visits;
  float heading = 1;                              // which way it runs, 1 is toward -z

  const Visit *visit(float t) const {
    for (const Visit &v : visits)
      if (t > v.due - 14 && t < v.leaves + 14) return &v;
    return nullptr;
  }
  // How far past its stopping place it is, in metres.
  float along(float t) const {
    const Visit *v = visit(t);
    if (!v) return AWAY;
    float before = v->due - t, after = t - v->leaves;
    if (before > SLOWING) return -FULL * SLOWING / 2 - FULL * (before - SLOWING);
    if (before > 0) return -FULL / SLOWING / 2 * before * before;
    return after > 0 ? .6f * after * after : 0.f;
  }
  // 0 shut, 1 wide open.
  float doors(float t) const {
    const Visit *v = visit(t);
    if (!v) return 0;
    float open = std::clamp((t - v->due - .5f) / DOORS, 0.f, 1.f), shut = std::clamp((v->leaves - 1.2f - t) / DOORS, 0.f, 1.f), k = std::min(open, shut);
    return k * k * (3 - 2 * k);
  }
  bool chimes(float t, float dt) const {
    const Visit *v = visit(t);
    return v && t >= v->leaves - 4.2f && t - dt < v->leaves - 4.2f;
  }
};

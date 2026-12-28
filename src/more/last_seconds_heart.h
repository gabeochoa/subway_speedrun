#pragma once
// In the last fifteen seconds before your train goes, you can hear your heart. It gets a little faster
// and a little closer as the doors get nearer, and it stops the moment you are on.
namespace last_seconds_heart {
inline float next = 0;
inline Idea idea{{.name = "last_seconds_heart", .about = "your heart at the end", .start = [](Game &) { next = 0; }, .sound = [](Game &g, Sounds &s, float dt) {
  next -= dt;
  if (g.trip.state != Trip::WALKING) return;
  const float left = (g.trip.boards >= 0 && g.trip.next_leaves() > 0 ? g.trip.next_leaves() : g.trip.leaves) - g.trip.clock;
  if (left < 0 || left > 15 || next > 0) return;
  const float close = 1 - left / 15;
  next = 60 / (70 + 30 * close);
  s.once("last_seconds_heart", .07f + .20f * close, 1 + .06f * close, .5f);
}}};
}

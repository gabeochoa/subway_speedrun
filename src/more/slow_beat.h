#pragma once
// A slow beat under everything, for people who run better to a pulse. It stays at a walking
// tempo for most of the trip and only comes up when the train is nearly due. Off until asked for.
namespace slow_beat {
inline float next = 0;
inline int beats = 0;
inline Idea idea{{.name = "slow_beat", .about = "a beat to run to", .start = [](Game &) { next = 0, beats = 0; }, .sound = [](Game &g, Sounds &s, float dt) {
  next -= dt;
  if (g.trip.state != Trip::WALKING || next > 0) return;
  const float left = (g.trip.boards >= 0 && g.trip.next_leaves() > 0 ? g.trip.next_leaves() : g.trip.leaves) - g.trip.clock;
  const float hurry = std::clamp(1 - left / 35, 0.f, 1.f);
  next = 60 / (96 + 48 * hurry);
  s.once(beats++ % 4 == 0 ? "slow_beat" : "slow_beat_soft", .34f + .40f * hurry);
}, .usual = 0}};
}

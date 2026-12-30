#pragma once
// A car is low and close: trucks and motors through the floor while it moves, and the shell and
// air conditioning while it stands. The joints stay as subtle as they are.
namespace car_body {
inline Idea idea{{.name = "car_body", .about = "low body inside a car", .part = true, .sound = [](Game &g, Sounds &s, float) {
  const int in = g.inside();
  if (in < 0 || !g.riding()) return;
  const float now = g.trip.trains[static_cast<size_t>(in)].along(g.trip.clock), was = g.trip.trains[static_cast<size_t>(in)].along(g.trip.clock - .1f);
  const float fast = now > 1e5f || was > 1e5f ? 0.f : std::fabs(now - was) / .1f;
  s.loop("car_body", .14f + .46f * std::min(1.f, fast / 11), .5f, .8f + .3f * std::min(1.f, fast / 13));
}}};
}

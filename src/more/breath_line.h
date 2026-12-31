#pragma once
// Running out of breath, felt at the edges. Nothing at all while there is plenty left, then
// the edges darken steadily until some breath is really back. No rhythm, no bar and no words.

namespace breath_line {
float effort(const Game &g) {
  if (g.trip.state != Trip::WALKING || g.watching) return 0;
  const float e = std::clamp((.65f - g.you.breath) / .65f, 0.f, 1.f);
  return std::max(e * e * (3 - 2 * e), g.you.winded ? .75f : 0.f);
}
inline Idea idea{{
    .name = "breath_line",
    .about = "running out of breath, at the edges of the picture",
    .things = [](Game &g, const View &, const Zones &) { if (const float e = effort(g); e > 0) g.film.looks.push_back({std::string("breath_line"), e, 0}); },
}};
}

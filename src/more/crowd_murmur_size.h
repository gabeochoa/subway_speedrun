#pragma once
// The built-in crowd gives the station its general wash. This adds the people who are actually
// around you: a few nearby voices in a thin crowd, and a dense layer with feet and bags in it
// when the hall is packed. The count comes from the crowd itself, not from the zone.
namespace crowd_murmur_size {
inline Idea idea{{.name = "crowd_murmur_size", .about = "voices that grow with the crowd", .part = true, .sound = [](Game &g, Sounds &s, float) {
  if (g.station->name != "times_sq" || g.inside() >= 0) return;
  int close = 0, around = 0;
  for (int i = 0; i < g.crowd.count(); i++) {
    const float d = std::hypot(g.crowd.x[static_cast<size_t>(i)] - g.you.x, g.crowd.z[static_cast<size_t>(i)] - g.you.z);
    close += d < 4, around += d < 11;
  }
  const float few = std::min(1.f, static_cast<float>(close) / 7), many = std::pow(std::min(1.f, static_cast<float>(around) / 55), 1.4f);
  if (few > .02f) s.loop("crowd_near_voices", .28f * few * (1 - .35f * many));
  if (many > .02f) s.loop("crowd_packed", .34f * many);
}}};
}

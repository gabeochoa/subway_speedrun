#pragma once
// One instrument for the medals, and the better the medal the more of it you get. Bronze is two
// notes. A top time is the whole figure with the bass under it, so you know how you did before
// you have read the card.
namespace medal_bells {
inline float in = -1;
inline int medal = 0;
inline bool over = false;
inline Idea idea{{.name = "medal_bells", .about = "medals on bells", .start = [](Game &) { in = -1, over = false; }, .heard = [](Game &, Sounds &, Sounds::Moment &m) { m.made_it = false; }, .sound = [](Game &g, Sounds &s, float dt) {
  if (g.trip.state == Trip::MADE_IT && !over) over = true, in = .45f, medal = std::max(1, static_cast<int>(g.trip.medal()));
  if (g.trip.state == Trip::WALKING) over = false;
  if (in >= 0 && (in -= dt) < 0) s.once(std::format("medal_bells{}", std::clamp(medal, 1, 4)), .68f);
}}};
}

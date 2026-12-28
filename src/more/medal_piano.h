#pragma once
// One instrument for the medals, and the better the medal the more of it you get. Bronze is two
// notes and a top time is the whole figure. A felt piano, or struck bells if that is the setting:
// Gabe has to choose, so both are here until he does.
namespace medal_piano {
inline Setting bells{"medal_bells", "Medals on bells instead of a felt piano", 0};
inline float in = -1;
inline int medal = 0;
inline bool over = false;
inline Idea idea{{.name = "medal_piano", .about = "medals on a piano, or bells", .start = [](Game &) { in = -1, over = false; },
  .heard = [](Game &, Sounds &, Sounds::Moment &m) { m.made_it = false; },
  .sound = [](Game &g, Sounds &s, float dt) {
    if (g.trip.state == Trip::MADE_IT && !over) over = true, in = .45f, medal = std::max(1, static_cast<int>(g.trip.medal()));
    if (g.trip.state == Trip::WALKING) over = false;
    if (in >= 0 && (in -= dt) < 0) s.once(std::format("{}{}", bells > 0 ? "medal_bells" : "medal_piano", std::clamp(medal, 1, 4)), .55f);
  }}};
}

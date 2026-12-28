#pragma once
// The countdown at the top of the stairs. Three knocks on wood, or the real door chime coming
// nearer if that is the setting: Gabe has to choose, so both are here until he does.
namespace countdown_knocks {
inline Setting chime{"countdown_chime", "The countdown as a chime coming nearer", 0};
inline Idea idea{{.name = "countdown_knocks", .about = "knocks, or a chime, instead of beeps", .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  if (m.count) {
    m.count = false;
    if (chime > 0) s.once(std::format("countdown_near{}", 3 - std::clamp(g.trip.countdown(), 1, 3)), .55f);
    else s.once("countdown_knock", .55f);
  }
  if (m.go) {
    m.go = false;
    if (chime <= 0) s.once("countdown_go", .60f);
  }
}}};
}

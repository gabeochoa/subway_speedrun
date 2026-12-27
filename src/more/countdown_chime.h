#pragma once
// The countdown as the door chime coming nearer. Three is a chime somewhere down the tunnel, one is
// the train itself, and going needs no sound of its own because you are already moving.
namespace countdown_chime {
inline int left = 3;
inline Idea idea{{.name = "countdown_chime", .about = "a chime coming nearer", .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  if (m.count) m.count = false, left = std::clamp(g.trip.countdown(), 1, 3), s.once(std::format("countdown_chime{}", 3 - left), .44f);
  if (m.go) m.go = false;
}}};
}

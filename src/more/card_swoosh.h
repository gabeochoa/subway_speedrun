#pragma once
// The card at the end is paper, so it should sound like paper arriving rather than appearing.
namespace card_swoosh {
inline bool over = false;
inline float in = -1;
inline Idea idea{{.name = "card_swoosh", .about = "the card at the end", .part = true, .start = [](Game &) { over = false, in = -1; }, .sound = [](Game &g, Sounds &s, float dt) {
  if (g.trip.state >= Trip::MADE_IT && !over) over = true, in = .55f;
  if (g.trip.state == Trip::WALKING) over = false;
  if (in >= 0 && (in -= dt) < 0) s.once("card_swoosh", .38f);
}}};
}

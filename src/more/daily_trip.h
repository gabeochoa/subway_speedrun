#pragma once
// One trip a day that everybody gets, in the menu under Today. The first try counts: it starts
// when you pick the day, and starting again, watching the perfect run or letting the computer
// walk it spends it. Everything after that is practice, and old days are only ever practice.
// Nothing on the screen while you run, and the result at the end. The
// file is named to come before the route map, so on a daily trip the result is the first board
// you see and the way you went is a Tab away.
#include "daily.h"

namespace daily_trip {

std::optional<daily::Date> day;
bool mine_counts = false, recorded = false, copied = false, locked = false;
std::time_t started_at = 0;

// A fifth of the way there a square. The marks the splits keep say when each fifth was crossed,
// and how fast that fifth was walked is its colour, against a good walk. Waiting for the next
// train makes the last one red, which is the story. No place is ever named.
std::string squares(Game &g, bool made) {
  std::string out = "-----";
  if (g.splits.marks.empty()) return out;
  const float all = g.splits.marks.front().left;
  if (all <= 0 || all > 1000) return out;
  float was = 0;
  for (int i = 0; i < 5; i++) {
    const float to = all * static_cast<float>(4 - i) / 5;
    const auto at = std::ranges::find_if(g.splits.marks, [&](const Splits::Mark &m) { return m.left <= to; });
    if (at == g.splits.marks.end() && !(made && i == 4)) break;
    const float when = at == g.splits.marks.end() ? g.trip.time : std::max(at->time, was + .01f), pace = all / 5 / (when - was);
    out[static_cast<size_t>(i)] = pace >= 2.6f ? 'G' : pace >= 1.9f ? 'Y' : 'R';
    was = when;
  }
  return out;
}
int medal_for(Game &g, float time) {
  if (g.trip.perfect == 0) return -1;
  for (int m : {Trip::Top, Trip::Gold, Trip::Silver, Trip::Bronze})
    if (time <= g.trip.needed(static_cast<Trip::Medal>(m))) return m;
  return 0;
}
void settle(Game &g, daily::Result &r) {  // the perfect run may land after you do
  if (r.ended == daily::Result::MADE && r.medal < 0 && g.trip.perfect > 0) r.medal = medal_for(g, r.time), daily::save();
}
void spend(Game &g, daily::Result &r) {  // the try that counted, ended some other way than at the train
  r.ended = daily::Result::UNFINISHED, r.bumps = g.you.hits, r.squares = squares(g, false), r.medal = 0;
  daily::save();
}

inline Idea idea{{
    .name = "todays_trip",
    .about = "the trip everybody gets today", .part = true,
    .start =
        [](Game &g) {
          day = g.mode().id == "one_trip" ? daily::of_seed(g.options.seed.name) : std::nullopt,  // a chain or a walk on the date is not the daily try
              mine_counts = recorded = copied = locked = false, started_at = daily::now();
          if (!day || !g.station || g.station->name != g.options.seed.station()) return void(day.reset());
          daily::Result &r = daily::book()[*day];
          if (*day > daily::today()) {  // looking at a day that has not happened spends it
            if (!r.counted()) r.ended = daily::Result::UNFINISHED, r.medal = 0, daily::save();
            return;
          }
          if (!daily::started_in_time(*day, started_at)) return;  // before zero, or it is an old day
          if (!r.counted()) {
            // The same crowd and trains as everybody, or it was a look at the trip and not the try.
            mine_counts = g.counts();
            r.ended = mine_counts ? daily::Result::STARTED : daily::Result::UNFINISHED, r.medal = mine_counts ? -1 : 0, daily::save();
          } else if (r.ended == daily::Result::STARTED) {  // a fresh start, so the try that counted never ended
            r.ended = daily::Result::UNFINISHED, r.medal = 0, daily::save();
          }
        },
    .step =
        [](Game &g) {
          if (!day) return;
          if (!locked && g.trip.state == Trip::WALKING) locked = true;  // the day is in the run now, whatever the clock does
          daily::Result &r = daily::book()[*day];
          const bool helped = (!g.by_hand || g.watching) && !g.options.scripted;
          if (mine_counts && helped && g.trip.state < Trip::MADE_IT) mine_counts = false, spend(g, r);
          settle(g, r);
          if (recorded || g.trip.state < Trip::MADE_IT) return;
          recorded = true;
          if (helped || g.watching || !g.counts()) return;
          r.tries++;
          if (mine_counts) {
            r.ended = g.trip.state == Trip::MADE_IT ? daily::Result::MADE : g.trip.state == Trip::OUTSIDE ? daily::Result::OUTSIDE : daily::Result::WRONG_TRAIN;
            r.time = g.trip.time, r.bumps = g.you.hits, r.missed = g.trip.missed, r.out = g.trip.boards < 0;
            r.squares = squares(g, g.trip.state == Trip::MADE_IT), r.medal = r.ended == daily::Result::MADE ? medal_for(g, r.time) : 0;
          } else if (g.trip.state == Trip::MADE_IT) r.practice = r.practice ? std::min(r.practice, g.trip.time) : g.trip.time;
          daily::save();
        },
    .keys =
        [](Game &g) {
          if (!day || g.trip.state < Trip::MADE_IT || !controls::pressed("copy")) return;
          daily::Result &r = daily::book()[*day];
          if (!r.over()) return;
          settle(g, r);
          raylib::SetClipboardText(daily::words(*day, r).c_str()), copied = true;
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (!day || g.trip.state < Trip::MADE_IT) return;
          daily::Result &r = daily::book()[*day];
          settle(g, r);
          const auto at = h.board(r.over() ? 292 : 150);
          if (!at) return;
          const std::string title = std::format("#{}", day->number());
          h.write(h.bold, title, at->x + 22, at->y + 18, 40, Hud::CHALK);
          h.write(h.plain, day->said(), at->x + 22 + h.wide(h.bold, title, 40) + 18, at->y + 30, 25, Hud::FAR);
          if (!r.over()) {
            if (r.practice) h.write(h.bold, Hud::timer(r.practice), at->x + 22, at->y + 70, 56, Hud::CHALK);
            return;
          }
          const std::string big = r.time > 0 ? Hud::timer(r.time) : "--:--.--";
          h.write(h.bold, big, at->x + 22, at->y + 68, 64, Hud::CHALK);
          for (size_t i = 0; i < r.squares.size(); i++) {
            const char c = r.squares[i];
            h.box(at->x + 22 + static_cast<float>(i) * 44, at->y + 164, 36, 36, c == 'G' ? raylib::Color{28, 160, 98, 255} : c == 'Y' ? raylib::Color{232, 197, 40, 255} : c == 'R' ? raylib::Color{210, 62, 48, 255} : raylib::Color{58, 58, 60, 255});
          }
          h.write(h.plain, std::format("{} {}", r.bumps, r.bumps == 1 ? "bump" : "bumps"), at->x + 252, at->y + 170, 27, Hud::SOFT);
          h.write(h.bold, copied ? "Copied" : controls::prompt("copy") + "  copy", at->x + 22, at->y + 236, 29, copied ? raylib::Color{28, 200, 120, 255} : Hud::CHALK);
        },
}};

}  // namespace daily_trip

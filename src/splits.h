#pragma once
// Invisible gates wherever you come into another part of the station, and how you are doing against the best run so far.
// There is more than one way to get anywhere, so a run is not only timed at its gates. It also remembers how far it still
// was all along, and that is what you are up against when you go some other way.
#include "run.h"
#include <map>

struct Splits {
  static constexpr float DOORWAY = 4;  // two runs that come into a place this close together came in the same way
  static constexpr int END = -1;
  using Legs = std::map<std::pair<int, int>, float>;  // the fastest anybody got from one gate to the next

  struct Gate {
    int place = END;
    float time = 0, left = 0;           // when, and how far it still was
    float off = 0;                      // seconds behind the best run, or ahead of it below zero
    bool raced = false, gold = false;   // whether there was one, and whether nobody got here from the last gate faster
    bool operator==(const Gate &) const = default;
  };
  struct Mark { float left, time; bool operator==(const Mark &) const = default; };

  std::vector<Gate> gates;
  std::vector<Mark> marks;              // how far it still was, twenty times a second
  std::bitset<64> been;
  int from = END;                       // where it began
  float left = 1e9f, off = 0;           // how it is going right now
  float start = 0, at = 0;              // the clock this trip started on, and where that clock is now
  float looked = -1;
  bool over = false;
  bool operator==(const Splits &) const = default;

  // Call it after every step of the run.
  void follow(const Run &r, const Splits *best = nullptr, Legs *legs = nullptr) {
    if (over || !r.riding() || r.trip.state == Trip::RIDING) return;
    const FloorPlan &f = *r.floor;
    const float now = at = start + r.trip.lasted(), distance = f.left_from(r.trip.to * f.tastes, r.you.x, r.you.z);
    const bool race = best && best->over;
    if (distance < FloorPlan::LOST) left = distance;
    if (left < 1e9f && (marks.empty() || now >= marks.back().time + .05f)) marks.push_back({left, now});
    if (r.trip.state >= Trip::MADE_IT) {
      over = r.trip.state == Trip::MADE_IT;
      if (over) pass(END, start + r.trip.time, race ? best : nullptr, legs);
      return;
    }
    if (race && now > looked + .2f) looked = now, off = best->lead(left, now);  // often enough to believe, seldom enough to read
    const int place = f.place[f.zone[r.here()]];
    if (place < 0 || been[static_cast<size_t>(place)]) return;
    been.set(static_cast<size_t>(place));
    if (been.count() == 1) from = place;
    else pass(place, now, race ? best : nullptr, legs);
  }

  // How many seconds behind this run somebody is who is this close to the end by now. It may have stood still here, or
  // gone back a little, and then any moment of that will do.
  float lead(float close, float now) const {
    if (marks.empty()) return 0;
    size_t first = 0, last = marks.size() - 1;
    while (first < last && marks[first].left > close) first++;
    while (last > 0 && marks[last].left < close) last--;
    auto between = [&](size_t a, size_t b) {
      const Mark &p = marks[a], &q = marks[b];
      return p.left > close && q.left < close ? p.time + (q.time - p.time) * (p.left - close) / (p.left - q.left) : close >= p.left ? p.time : q.time;
    };
    const float from = first ? between(first - 1, first) : marks[0].time, to = last + 1 < marks.size() ? between(last, last + 1) : marks[last].time;
    return now - std::clamp(now, std::min(from, to), std::max(from, to));
  }

  // Its gates that are still to come for somebody else.
  std::vector<Gate> ahead_of(const Splits &other) const {
    std::vector<Gate> all;
    for (const Gate &g : gates)
      if (g.place == END ? !other.over : !other.been[static_cast<size_t>(g.place)] && g.left < other.left + DOORWAY) all.push_back(g);
    return all;
  }

  void teach(Legs &legs) const {
    Gate last{from};
    for (const Gate &g : gates) learn(legs, last, g), last = g;
  }

private:
  static bool learn(Legs &legs, const Gate &a, const Gate &b) {
    const auto [leg, first] = legs.try_emplace({a.place, b.place}, b.time - a.time);
    const bool faster = !first && b.time - a.time < leg->second - .005f;
    if (faster) leg->second = b.time - a.time;
    return faster;
  }
  void pass(int place, float now, const Splits *best, Legs *legs) {
    Gate g{place, now, left};
    if (best) {
      g.raced = true, g.off = best->lead(left, now);
      for (const Gate &b : best->gates)
        if (b.place == place && (place == END || std::fabs(b.left - left) < DOORWAY)) g.off = now - b.time;
      off = g.off;
    }
    if (legs) g.gold = learn(*legs, gates.empty() ? Gate{from} : gates.back(), g) && best;
    gates.push_back(g);
  }
};

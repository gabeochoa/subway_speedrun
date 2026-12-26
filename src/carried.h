#pragma once
// What people carry, and the rats. Only worked out for whoever is close enough to see it.
#include "crowd_view.h"
#include "run.h"

inline void hand_out_bags(const CrowdView &view, Rooms &rooms) {
  struct Kind { const char *name; bool in_hand; float share; };
  static constexpr Kind BAGS[] = {{"backpack", false, .30f}, {"messenger", false, .16f}, {"tote", true, .10f}, {"thank_you", true, .06f}, {"paper_bag", true, .05f}};
  static constexpr raylib::Vector3 DYES[] = {{.055f, .055f, .06f}, {.05f, .06f, .10f}, {.10f, .105f, .11f}, {.055f, .055f, .06f}, {.16f, .05f, .05f}, {.10f, .12f, .07f}, {.13f, .08f, .045f}, {.30f, .29f, .27f}};
  Piece &phones = rooms.piece("phone");
  phones.placed.clear();
  for (const Kind &k : BAGS) rooms.piece(k.name).placed.clear();
  for (const CrowdView::Seat &s : view.close_up()) {
    auto place = [&](Piece &what, const CrowdView::Hold &h, raylib::Vector3 dye) {
      const float si = std::sin(s.yaw), co = std::cos(s.yaw);
      Placed p{s.x + s.sx + h.at.x * co + h.at.z * si, s.y + h.at.y, s.z + s.sz - h.at.x * si + h.at.z * co, s.yaw + h.twist, dye.x, dye.y, dye.z};
      p.sx = s.sx, p.floor = s.y, p.sz = s.sz;
      what.placed.push_back(p);
    };
    if (const auto h = view.phone(s)) place(phones, *h, {1, 1, 1});
    if (s.rest > 1 && s.rest < CrowdView::BUSY) continue;  // whatever they had is on the floor or in their lap
    const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
    float pick = Crowd::share(dice, 0);
    for (const Kind &k : BAGS) {
      if ((pick -= k.share) > 0) continue;
      place(rooms.piece(k.name), view.hold(s, k.in_hand), DYES[Crowd::scramble(dice) % std::size(DYES)]);
      break;
    }
  }
}

// One to each track, looking for something to eat. They know when a train is coming.
inline void let_the_rats_out(const Run &r, unsigned seed, const Zones &seen, Rooms &rooms) {
  static constexpr float SPELL = 4;  // seconds: a run, then a good look round
  Piece &rats = rooms.piece("rat");
  rats.placed.clear();
  const float now = r.crowd.time();
  for (size_t t = 0; t < r.floor->trains.size(); t++) {
    const Berth &b = r.floor->trains[t];
    if (!seen[static_cast<size_t>(b.zone)] || r.crowd.doors.showing[t] >= 0) continue;
    const float ln = static_cast<float>(b.cars) * r.floor->cars[static_cast<size_t>(b.car)].pitch, step = std::floor(now / SPELL), part = std::min(1.f, (now / SPELL - step) * SPELL / 1.3f);
    auto stop = [&](float k) {  // where it is at the end of each run: never far from the last one
      const uint32_t dice = Crowd::scramble(seed * 31 + static_cast<uint32_t>(t) * 977 + static_cast<uint32_t>(k));
      return Spot{(Crowd::share(dice, 0) - .5f) * .9f, ln * (.5f + .42f * std::sin(k * .21f + static_cast<float>(t) * 1.7f)) + (Crowd::share(dice, 1) - .5f) * 3};
    };
    const Spot a = stop(step), c = stop(step + 1), s = r.floor->shift[static_cast<size_t>(b.zone)];
    const float ease = part * part * (3 - 2 * part), along = a.z + (c.z - a.z) * ease;
    const Frame f = b.track(along);
    const Spot p = f.at(a.x + (c.x - a.x) * ease, 0), ahead = f.at(a.x + (c.x - a.x) * ease + (c.x - a.x) * .01f, (c.z - a.z) * .01f);
    const float level = r.floor->rise[static_cast<size_t>(r.floor->cell(b.doors[0].x, b.doors[0].z))];
    Placed q{p.x + s.x, level - 1.02f, p.z + s.z, std::atan2(ahead.x - p.x, ahead.z - p.z)};
    q.sx = s.x, q.floor = level - 1.02f, q.sz = s.z;
    rats.placed.push_back(q);
  }
}

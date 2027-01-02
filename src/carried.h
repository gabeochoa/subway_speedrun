#pragma once
// What people carry, the rats, and what everybody drops.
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
      const float near = std::hypot(s.x + s.sx - view.camera.x, s.y + 1.2f - view.camera.y, s.z + s.sz - view.camera.z);
      p.fade = near < .9f ? std::clamp(.12f + .88f * (near - .45f) / .45f, .12f, 1.f) : 1.f;
      what.placed.push_back(p);
    };
    if (!CrowdView::carries_pizza(s)) if (const auto h = view.phone(s)) place(phones, *h, {1, 1, 1});
    if (view.by_name(s) || (s.rest > 1 && s.rest < CrowdView::BUSY) || s.rest >= CrowdView::PLAYING) continue;  // whatever they had is on the floor or in their lap
    const uint32_t dice = Crowd::scramble(std::bit_cast<uint32_t>(s.who));
    float pick = Crowd::share(dice, 0);
    for (const Kind &k : BAGS) {
      if ((pick -= k.share) > 0) continue;
      if (!(k.in_hand && CrowdView::carries_pizza(s))) place(rooms.piece(k.name), view.hold(s, k.in_hand), DYES[Crowd::scramble(dice) % std::size(DYES)]);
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
    if (b.shares >= 0 && (static_cast<size_t>(b.shares) < t || r.crowd.doors.showing[static_cast<size_t>(b.shares)] >= 0)) continue;  // one to a track, not to a train
    const float ln = static_cast<float>(b.cars) * r.floor->cars[static_cast<size_t>(b.car)].pitch, step = std::floor(now / SPELL), part = std::min(1.f, (now / SPELL - step) * SPELL / 1.3f);
    auto stop = [&](float k) {  // where it is at the end of each run: never far from the last one
      const uint32_t dice = Crowd::scramble(seed * 31 + static_cast<uint32_t>(t) * 977 + static_cast<uint32_t>(k));
      return Spot{(Crowd::share(dice, 0) - .5f) * .9f, ln * (.5f + .42f * std::sin(k * .21f + static_cast<float>(t) * 1.7f)) + (Crowd::share(dice, 1) - .5f) * 3};
    };
    const Spot a = stop(step), c = stop(step + 1), s = r.floor->shift[static_cast<size_t>(b.zone)];
    const float ease = part * part * (3 - 2 * part), along = a.z + (c.z - a.z) * ease;
    const Stand on = b.track(along);
    const Frame &f = on.at;
    const Spot p = f.at(a.x + (c.x - a.x) * ease, 0), ahead = f.at(a.x + (c.x - a.x) * ease + (c.x - a.x) * .01f, (c.z - a.z) * .01f);
    Placed q{p.x + s.x, on.y - 1.02f, p.z + s.z, std::atan2(ahead.x - p.x, ahead.z - p.z)};
    q.sx = s.x, q.floor = on.y - 1.02f, q.sz = s.z;
    rats.placed.push_back(q);
  }
}

// What gets dropped on the tracks. Most of it lands beside the platform, and the numbered lines are the worst.
inline void drop_litter(const FloorPlan &f, unsigned seed, Rooms &rooms) {
  struct Kind { const char *name; float share; };
  static constexpr Kind KINDS[] = {{"scrap", .62f}, {"cup", .16f}, {"sheet", .22f}};
  static constexpr raylib::Vector3 COLORS[] = {{.72f, .71f, .68f}, {.70f, .69f, .66f}, {.66f, .64f, .60f}, {.58f, .55f, .49f}, {.50f, .49f, .46f}, {.40f, .39f, .37f}, {.28f, .28f, .27f}, {.18f, .12f, .065f}, {.17f, .125f, .075f}, {.12f, .025f, .02f}, {.035f, .065f, .13f}, {.19f, .15f, .04f}};
  static constexpr float BED = 1.15f;  // how far down it is
  for (const Kind &k : KINDS) rooms.piece(k.name).placed.clear();
  for (size_t t = 0; t < f.trains.size(); t++) {
    const Berth &b = f.trains[t];
    if (b.shares >= 0 && static_cast<size_t>(b.shares) < t) continue;
    const float ln = static_cast<float>(b.cars) * f.cars[static_cast<size_t>(b.car)].pitch, apart = b.name.starts_with("lex") || b.name.starts_with("irt") ? .28f : 1.1f;
    const Spot shift = f.shift[static_cast<size_t>(b.zone)];
    for (int i = 0; static_cast<float>(i) * apart < ln; i++) {
      const uint32_t dice = Crowd::scramble(seed * 131 + static_cast<uint32_t>(t) * 8191 + static_cast<uint32_t>(i));
      const float where = Crowd::share(dice, 1), spread = Crowd::share(dice, 2);
      const float across = where < .6f ? b.side * (.80f + .62f * spread) : where < .95f ? (spread - .5f) * 1.1f : -b.side * (.85f + .25f * spread);
      const Stand on = b.track((static_cast<float>(i) + Crowd::share(dice, 0)) * apart);
      const Spot p = on.at.at(across, 0);
      const float level = on.y - BED;
      const raylib::Vector3 &c = COLORS[Crowd::scramble(dice) % std::size(COLORS)];
      Placed q{p.x + shift.x, level, p.z + shift.z, Crowd::share(dice, 3) * 2 * PI_F, c.x, c.y, c.z};
      q.sx = shift.x, q.floor = level, q.sz = shift.z, q.own = static_cast<float>(b.zone + 1);
      float pick = Crowd::share(dice, 4);
      for (const Kind &k : KINDS)
        if ((pick -= k.share) <= 0 || &k == std::end(KINDS) - 1) {
          rooms.piece(k.name).placed.push_back(q);
          break;
        }
    }
  }
}

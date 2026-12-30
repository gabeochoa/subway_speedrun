#pragma once
// A coffee cup that rolls the length of the aisle when the train brakes, and back when it starts.
namespace rollingcup {
using cars::CarAt;
using cars::put;

// How far the cup has rolled from where it started: forward as the train brakes, back as it starts.
inline float rolled(Game &g, const CarAt &c) {
  auto go = [](float x, float distance) {
    if (x <= 0) return 0.f;
    const float hit = 2.6f;
    if (x < hit) { const float t = x / hit; return distance * t * t * (2 - t) * .96f; }
    const float t = x - hit;
    return distance * (.96f + .04f * (1 - std::exp(-t * 3)) - .05f * std::exp(-t * 2.2f) * std::sin(t * 7));
  };
  const float braking = go(g.trip.clock - (c.visit->due - 6.4f), 2.35f);
  const float starting = go(g.trip.clock - (c.visit->leaves + .4f), 2.0f);
  return (braking - starting) * c.berth->drives;
}

}  // namespace rollingcup

static Idea rolling_cup({.name = "rolling_cup",
                         .about = "A coffee cup rolls when the train brakes", .part = true,
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           for (int i = 0; i < 12; i++) g.station->rooms.piece(std::format("rolling_cup_{}", i)).placed.clear();
                           cars::each_car(g, v, seen, 80996, [&](const rollingcup::CarAt &c) {
                             if (Crowd::share(c.dice, 61) > .42f) return;
                             const float distance = rollingcup::rolled(g, c);
                             const float home = c.kind->doors[1] - c.berth->drives * 1.5f + (Crowd::share(c.dice, 62) - .5f);
                             const int pose = static_cast<int>(std::floor(std::fabs(distance) / .045f / 6.2831853f * 12)) % 12;
                             rollingcup::put(g, std::format("rolling_cup_{}", pose), c, (Crowd::share(c.dice, 63) - .5f) * .55f + distance * .05f, home + distance, .002f, (Crowd::share(c.dice, 64) - .5f) * .25f);
                           });
                         },
                         .sound = [](Game &g, Sounds &s, float dt) {
                           const int t = g.inside();
                           if (t < 0 || !g.riding()) return;
                           const Train::Visit *v = g.trip.trains[static_cast<size_t>(t)].visit(g.trip.clock);
                           if (!v) return;
                           for (const float when : {v->due - 5.7f, v->leaves + .4f})
                             if (g.trip.clock >= when && g.trip.clock - dt < when) s.once("rolling_cup", .32f);
                         }});

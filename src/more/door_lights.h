#pragma once
// The red lamp over every open doorway. It blinks while the chime sounds, so a train tells you it's going.
namespace doorlamps {
using cars::CarAt;

}  // namespace doorlamps

static Idea door_lights({.name = "door_lights",
                         .about = "Red lamps over the open doors", .part = true,
                         .things = [](Game &g, const View &v, const Zones &seen) {
                           cars::each_car(g, v, seen, 12454, [&](const doorlamps::CarAt &c) {
                             const float now = g.trip.clock;
                             if (now < c.visit->due + .3f || now > c.visit->leaves - .6f) return;
                             const bool closing = now > c.visit->leaves - 4.2f;
                             const float lit = closing && std::fmod(now, .62f) > .34f ? .18f : 1.f;
                             for (const float door : c.kind->doors)
                             for (const float d : {door - .72f, door + .72f})
                               for (const float side : {c.berth->side, -c.berth->side}) {
                                 // Only the platform side opens. The same lamp shows from inside the car, though.
                                 const bool out = side == c.berth->side;
                                 const Spot p = c.now.at.at(c.berth->side * (c.kind->half + (out ? .035f : -.115f)), d);
                                 const raylib::Vector3 at{p.x + c.shift.x, c.now.y + c.now.tilt * d + 1.92f, p.z + c.shift.z};
                                 g.sprites.add(at, .24f, {1.45f * lit, .015f * lit, .01f * lit, .42f * lit, 1}, Sprites::SOFT, .62f);
                                 g.sprites.add(at, .065f, {2.6f * lit, .04f * lit, .03f * lit, 1, 1}, Sprites::DISC, .72f);
                               }
                           });
                         }});

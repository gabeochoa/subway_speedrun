#pragma once
// The emergency brake and intercom by the end doors.
namespace emergency {
using cars::CarAt;
using cars::put;

}  // namespace emergency

static Idea emergency_brake({.name = "emergency_brake",
                             .about = "The emergency brake by the end door", .part = true,
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               g.station->rooms.piece("emergency_brake").placed.clear();
                               cars::each_car(g, v, seen, 58416, [&](const emergency::CarAt &c) {
                                 const float over = c.kind->name == "r68" ? .82f : 1.05f, inn = c.kind->half - .09f;
                                 // On the wall beside a door, one each side, where the intercom really is.
                                 emergency::put(g, "emergency_brake", c, inn, c.kind->doors[1] + over, 1.12f, -PI_F / 2);
                                 emergency::put(g, "emergency_brake", c, -inn, c.kind->doors.back() - over, 1.12f, PI_F / 2);
                               });
                             }});

#pragma once
// Gum and coffee rings on the floor, mostly where people stand in the doors.
namespace cargum {
using cars::CarAt;
using cars::put;

}  // namespace cargum

static Idea car_floor_gum({.name = "car_floor_gum",
                           .about = "Gum and coffee rings on the car floor", .part = true,
                           .things = [](Game &g, const View &v, const Zones &seen) {
                             for (const char *kind : {"r160", "r68", "r142"})
                               for (int i = 0; i < 3; i++) g.station->rooms.piece(std::format("car_floor_gum_{}_{}", kind, i)).placed.clear();
                             cars::each_car(g, v, seen, 9589, [&](const cargum::CarAt &c) {
                               cargum::put(g, std::format("car_floor_gum_{}_{}", c.kind->name == "r68" ? "r68" : c.kind->half > 1.4f ? "r160" : "r142", static_cast<int>(Crowd::share(c.dice, 29) * 3)), c, 0, 0);
                             });
                           }});

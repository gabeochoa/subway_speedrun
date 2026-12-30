#pragma once
// A map and different posters in the wooden frames of the old Broadway cars.
namespace oldposters {
using cars::CarAt;
using cars::put;

}  // namespace oldposters

static Idea old_car_posters({.name = "old_car_posters",
                             .about = "A map and different posters in the old cars", .part = true,
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               for (int i = 0; i < 4; i++) g.station->rooms.piece(std::format("old_car_posters_{}", i)).placed.clear();
                               cars::each_car(g, v, seen, 29512, [&](const oldposters::CarAt &c) {
                                 if (c.kind->name != "r68") return;
                                 oldposters::put(g, std::format("old_car_posters_{}", (static_cast<int>(Crowd::share(c.visit_dice, 31) * 4) + c.car) % 4), c, 0, 0);
                               });
                             }});

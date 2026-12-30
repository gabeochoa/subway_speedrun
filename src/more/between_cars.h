#pragma once
// Couplers, chains and hoses in the gap between cars.
namespace betweencars {
using cars::CarAt;
using cars::put;

}  // namespace betweencars

static Idea between_cars({.name = "between_cars",
                          .about = "Chains and hoses between the cars", .part = true,
                          .things = [](Game &g, const View &v, const Zones &seen) {
                            g.station->rooms.piece("between_cars").placed.clear();
                            cars::each_car(g, v, seen, 82649, [&](const betweencars::CarAt &c) {
                              if (c.car + 1 < c.berth->cars) betweencars::put(g, "between_cars", c, 0, c.kind->pitch - Berth::BETWEEN / 2);
                            });
                          }});

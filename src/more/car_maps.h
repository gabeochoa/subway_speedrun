#pragma once
// Maps, a poem and notices in frames beside the doors of the newer cars.
namespace carmaps {
using cars::CarAt;
using cars::put;

}  // namespace carmaps

static Idea car_maps({.name = "car_maps",
                      .about = "Maps and poem cards beside the doors", .part = true,
                      .things = [](Game &g, const View &v, const Zones &seen) {
                        for (int i = 0; i < 4; i++) g.station->rooms.piece(std::format("car_maps_{}", i)).placed.clear();
                        cars::each_car(g, v, seen, 60220, [&](const carmaps::CarAt &c) {
                          if (c.kind->name == "r68" || c.kind->name.starts_with("r62")) return;  // the older car has its own frames and windows
                          const float inn = c.kind->half - .09f;
                          // The blank panel before each window, alternating what it holds.
                          for (size_t i = 0; i + 1 < c.kind->doors.size(); i++) {
                            const float at = c.kind->doors[i + 1] - 1.05f;
                            const int first = static_cast<int>(Crowd::share(c.dice, 43) * 4);
                            carmaps::put(g, std::format("car_maps_{}", (first + static_cast<int>(i) * 2) % 4), c, inn, at, .92f, -PI_F / 2);
                            if (i + 2 < c.kind->doors.size()) carmaps::put(g, std::format("car_maps_{}", (first + static_cast<int>(i) * 2 + 1) % 4), c, -inn, at, .92f, PI_F / 2);
                          }
                        });
                      }});

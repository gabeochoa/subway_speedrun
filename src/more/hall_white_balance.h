#pragma once
// The halls are lit warm and the platforms run colder, and a phone never quite catches up with either one.
// Measured along a walk, the red-minus-blue of the room changes by about a tenth between the two.

static Idea hall_white_balance_idea{{
    .name = "hall_white_balance",
    .about = "Colder on the platforms", .part = true,
    .things =
        [](Game &g, const View &, const Zones &) {
          const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
          const bool platform = g.floor->car[g.floor->zone[g.here()]] >= 0 || zone.find("down") != std::string::npos || zone.find("up") != std::string::npos || zone == "l";
          if (zone.starts_with("up_") || zone.starts_with("out_")) return;
          g.film.looks.push_back(platform ? "hall_white_balance_cold" : "hall_white_balance_warm");
        },
}};

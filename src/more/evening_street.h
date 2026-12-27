#pragma once
// Five past seven up on the street: the last of the sun warm on the brick, and blue in the shade. Downstairs nothing changes.

static Idea evening_street_idea{{
    .name = "evening_street",
    .about = "Warm light in the evening",
    .things =
        [](Game &g, const View &, const Zones &) {
          if (g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) g.film.looks.push_back("evening_street");
        },
    .usual = 0,
}};

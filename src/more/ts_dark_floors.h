#pragma once
// The long corridors have dark floors under pale walls, and the contrast is most of what the place looks like.
// Measured, the real floor sits around .30 while ours was near .50 in the halls.

static Idea ts_dark_floors_idea{{
    .name = "ts_dark_floors",
    .about = "Dark floors in the corridors", .part = true,
    .things = [](Game &g, const View &, const Zones &) { if (g.room() == "times_sq") g.film.looks.push_back("ts_dark_floors"); },
}};

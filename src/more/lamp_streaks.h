#pragma once
// Real tubes clip and smear sideways along the sensor, and the signs do a little of the same. Twelve taps in a
// line is enough, and it only ever shows where something is already nearly white.

static Idea lamp_streaks_idea{{
    .name = "lamp_streaks",
    .about = "Lamps streak a little",
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("lamp_streaks"); },
}};

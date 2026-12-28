#pragma once
// These corridors are long enough that the far end loses contrast and goes a little blue-grey, and in real
// footage you cannot count the lamps to the end. The camera knows the distance, so it can say so.

static Idea ts_corridor_haze_idea{{
    .name = "ts_corridor_haze",
    .about = "The corridor goes on forever", .part = true,
    .things = [](Game &g, const View &, const Zones &) { if (g.room() == "times_sq") g.film.looks.push_back("ts_corridor_haze"); },
}};

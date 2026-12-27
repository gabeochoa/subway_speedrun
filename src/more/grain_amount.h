#pragma once
// How much grain the camera puts over everything, from none to a great deal more than a phone would admit to.

static Setting grain_level{"grain_level", "How much grain there is", 1, 0, 3};
static Idea grain_amount_idea{{
    .name = "grain_amount",
    .about = "How much grain there is",
    .things = [](Game &g, const View &, const Zones &) { g.film.grain = grain_level; },
}};

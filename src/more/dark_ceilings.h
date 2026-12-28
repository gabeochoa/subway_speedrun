#pragma once
// Ceilings are the darkest thing in real footage, often well under half the brightness of the floor, and they
// are dirty rather than clean. The baked light cannot say that yet, so the camera does what it can: it knows
// where each pixel really is, and anything well above your head that is not a lamp comes down and gets grimy.

static Idea dark_ceilings_idea{{
    .name = "dark_ceilings",
    .about = "Ceilings, dark and dirty", .part = true,
    .things = [](Game &g, const View &, const Zones &) { if (!g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) g.film.looks.push_back("dark_ceilings"); },
}};

#pragma once
// The camera taken out of the way: no grain, no smear when you turn, and no dark corners. Faces stay blurred.

static Idea clear_picture_idea{{
    .name = "clear_picture",
    .about = "A clear picture",
    .things = [](Game &g, const View &, const Zones &) { g.film.shutter = 0, g.film.looks.push_back("clear_picture"); },
    .usual = 0,
}};

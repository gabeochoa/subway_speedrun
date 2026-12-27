#pragma once
// Bright clothes in the game are purer than anything a phone records indoors. Pulling only the most saturated
// middle tones back leaves the signs and line colours alone, because those are brighter or darker.

static Idea cloth_color_idea{{
    .name = "cloth_color",
    .about = "Cloth and skin, less plastic",
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("cloth_color"); },
}};

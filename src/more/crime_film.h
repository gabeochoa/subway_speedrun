#pragma once
// The station in black and white, with the shadows let go dark and the lamps burning into the film around them.
static Idea crime_film_idea{{.name = "crime_film", .about = "Black and white with deep shadows", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("crime_film"); }, .usual = 0}};

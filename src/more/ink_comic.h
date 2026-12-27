#pragma once
// Flat shapes of printed color with a black line round them, and halftone dots where the station is in shadow.
static Idea ink_comic_idea{{.name = "ink_comic", .about = "Ink and flat color", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("ink_comic"); }, .usual = 0}};

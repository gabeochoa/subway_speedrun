#pragma once
// The station after the last train, blue and wet, with pink and cyan running down the floor.
static Idea neon_night_idea{{.name = "neon_night", .about = "Neon at night", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("neon_night"); }, .usual = 0}};

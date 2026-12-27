#pragma once
// Only a strip of the station holds focus, so the whole place looks built on a table.
static Idea scale_model_idea{{.name = "scale_model", .about = "A scale model", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("scale_model"); }, .usual = 0}};

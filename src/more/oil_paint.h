#pragma once
// Thick paint laid down in strokes, with the canvas showing where it is thin.
static Idea oil_paint_idea{{.name = "oil_paint", .about = "Oil paint", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("oil_paint"); }, .usual = 0}};

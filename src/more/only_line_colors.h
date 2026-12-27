#pragma once
// The station goes grey and the bullets keep their color, so your train is the only thing shouting.
static Idea only_line_colors_idea{{.name = "only_line_colors", .about = "Only the colors of the lines", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("only_line_colors"); }, .usual = 0}};

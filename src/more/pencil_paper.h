#pragma once
// Graphite hatching on warm paper, crossed where the tunnels go dark.
static Idea pencil_paper_idea{{.name = "pencil_paper", .about = "Pencil on paper", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("pencil_paper"); }, .usual = 0}};

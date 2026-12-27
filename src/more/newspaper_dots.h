#pragma once
// Four plates of ink on newsprint, each one a hair off the others.
static Idea newspaper_dots_idea{{.name = "newspaper_dots", .about = "Printed dots", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("newspaper_dots"); }, .usual = 0}};

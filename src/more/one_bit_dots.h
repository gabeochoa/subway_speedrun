#pragma once
// Black dots and white dots, and nothing in between.
static Idea one_bit_dots_idea{{.name = "one_bit_dots", .about = "One bit", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("one_bit_dots"); }, .usual = 0}};

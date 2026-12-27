#pragma once
// A tight glow on each tube and a wide one in the air under it.
static Idea lamp_glow_idea{{.name = "lamp_glow", .about = "More glow round the lamps", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("lamp_glow"); }, .usual = 0}};

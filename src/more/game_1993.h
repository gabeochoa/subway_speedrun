#pragma once
// Few big dots and only so many colors to go round, dithered the way the old machines did it.
static Idea game_1993_idea{{.name = "game_1993", .about = "A game from 1993", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("game_1993"); }, .usual = 0}};

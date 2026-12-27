#pragma once
// The whole picture made of characters, in the colors they stand for.
static Idea picture_in_letters_idea{{.name = "picture_in_letters", .about = "Letters", .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("picture_in_letters"); }, .usual = 0}};

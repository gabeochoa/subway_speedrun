#pragma once
// Indoors a phone holds its shutter open longer than the game does, so somebody crossing close by is a little
// smeared and a train coming in is more so. The motion blur already knows what moved; this only asks for more.

static Idea moving_smear_idea{{
    .name = "moving_smear",
    .about = "People smear a little as they pass",
    .things = [](Game &g, const View &, const Zones &) { g.film.shutter = .72f; },
}};

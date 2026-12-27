#pragma once
// Haze, a small sensor and a codec all agree that the far end of a platform should not be as crisp as the sign
// in front of you. This hands the finished-picture shaders the scene depth, then uses it for exactly that.

static Idea far_softness_idea{{
    .name = "far_softness",
    .about = "Softer far away",
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("far_softness"); },
}};

#pragma once
// The station through three kinds of sight, so a sign can be checked by somebody who only has one of them.
// 1 is red-blind, 2 is green-blind, and 3 is blue-blind. Every train has a letter, and this is how you prove it matters.

static Setting color_vision_kind{"color_vision_kind", "1 red-blind, 2 green-blind, 3 blue-blind", 2, 1, 3};
static Idea color_vision_check_idea{{
    .name = "color_vision_check",
    .about = "Check the signs in other kinds of sight",
    .things =
        [](Game &g, const View &, const Zones &) {
          const char *names[] = {"color_vision_protan", "color_vision_deutan", "color_vision_tritan"};
          g.film.looks.push_back(names[std::clamp(static_cast<int>(color_vision_kind + .5f), 1, 3) - 1]);
        },
    .usual = 0,
}};

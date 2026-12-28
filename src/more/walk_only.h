#pragma once
// Walking only. Nobody hurries, you included: shift does nothing, and the people who would
// have hurried settle for a walk. Tourists are still slow and locals are still quicker than
// they are, because the cap squeezes the top rather than flattening everybody onto it. The
// computer plays the same trip by the same rule, in the same crowd, so the medals still mean
// what they say.

namespace walk_only {

// A walk, at most. Whoever was fastest still is, just not by much.
static float pace(float given) { return given <= 1.4f ? given : 1.4f + (given - 1.4f) * .25f; }

inline modes::Added mode{modes::Mode{
    .id = "walk_only",
    .number = 2,
    .order = 20,
    .label = "Walking only",
    .detail = "",
    .can_hurry = false,
    .pace = pace,
    .note = "Walking",
    .medal = {.90f, 1.00f, 1.17f},  // measured from the computer walking real trips, not guessed from the ordinary ones
    .color = {0, 147, 60, 255},
}};

}  // namespace walk_only

#pragma once
// It looks the way a phone films it. Straight lines instead of a round lens, exposure that follows what you see, open shadows
// and white lamps, and nearly no grain, because a phone wipes it off and some of the fine texture goes with it.
static Idea phone_softness_idea{{
    .name = "phone_softness",
    .about = "Filmed on a phone", .part = true,
    .things = [](Game &g, const View &, const Zones &) { g.film.phone = true; },
}};

#pragma once
// A phone indoors exposes for the lamps and lets the room go a little dark. Measured against real footage, the
// game's halls sat about a third of a stop too bright in the middle tones. When the ceilings are already dark
// this steps back to a calmer curve, because together they took the stairs to black and the tile to white.

static Idea real_exposure_idea{{
    .name = "real_exposure",
    .about = "Exposure like a phone indoors", .part = true,
    .things =
        [](Game &g, const View &, const Zones &) {
          if (const Setting *phone = Setting::find("phone_softness"); phone && *phone > 0) return;  // that one measures the light itself
          const Setting *ceilings = Setting::find("dark_ceilings");
          g.film.looks.push_back(ceilings && *ceilings > 0 ? "real_exposure_soft" : "real_exposure");
        },
}};

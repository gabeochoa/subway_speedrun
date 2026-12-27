#pragma once
// How much the picture smears when you turn. A phone leaves its shutter open longer than a game usually does,
// and not everybody wants that.

static Setting turn_smear_amount{"turn_smear_amount", "How much things smear when you turn", .55f, 0, 1.2f};
static Idea turn_smear_idea{{
    .name = "turn_smear",
    .about = "How much things smear when you turn",
    .things = [](Game &g, const View &, const Zones &) { const Setting *moving = Setting::find("moving_smear"); g.film.shutter = turn_smear_amount * (moving && *moving > 0 ? 1.3f : 1.f); },
}};

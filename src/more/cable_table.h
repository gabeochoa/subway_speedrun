#pragma once
// A folding table of cables in the long mezzanine, with the man who runs it standing behind it. One trip in three; otherwise his corner is free.
namespace cable_table_detail {
inline bool here(Game &g) { return g.riding() && g.station->name == "union_sq" && Crowd::share(Crowd::scramble(g.options.seed.number() * 7919 + 207), 3) <= .333f; }
}  // namespace cable_table_detail
static Idea cable_table({.name = "cable_table",
                         .about = "A folding table of cables in the mezzanine", .part = true,
                         .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                           if (cable_table_detail::here(g)) out.push_back(g.somebody(g.place("strip", -33.98f, 106.11f), 251, static_cast<float>(g.view.named("Male_Adult_02")) + .209179f));
                         },
                         .things = [](Game &g, const View &, const Zones &) {
                           g.station->rooms.piece("cable_table").placed.clear();
                           if (cable_table_detail::here(g)) g.station->rooms.piece("cable_table").placed.push_back(Game::stands(g.place("strip", -33.98f, 106.11f), 251));
                         }});

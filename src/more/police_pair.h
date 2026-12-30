#pragma once
// Two officers stand by the police office in the long mezzanine, watching the corridor the way they do all shift.
static Idea police_pair({.name = "police_pair",
                         .about = "Two officers stand by the police office", .part = true,
                         .people =
                             [](Game &g, std::vector<CrowdView::Seat> &out) {
                               if (!g.riding() || g.station->name != "union_sq" || Crowd::share(Crowd::scramble(g.options.seed.number() * 7919 + 103), 3) > .4f) return;  // two trips in five, and then all shift
                               out.push_back(g.somebody(g.place("strip", -23.60f, 72.60f), 250, static_cast<float>(g.view.named("Police_Male_03")) + .3f));
                               out.push_back(g.somebody(g.place("strip", -23.85f, 71.60f), 250, static_cast<float>(g.view.named("Police_Male_03")) + .62f));
                             }});

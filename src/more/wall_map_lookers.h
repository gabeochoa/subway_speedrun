#pragma once
// Two people have stopped at the wall map in the hall to work out which way they are going. A third has given up on it and is on their phone.
static Idea wall_map_lookers({.name = "wall_map_lookers",
                              .about = "People are looking at the wall map in the hall", .part = true,
                              .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                if (!g.riding() || g.station->name != "union_sq" || Crowd::share(Crowd::scramble(g.options.seed.number() * 7919 + 31), 3) > .25f) return;  // rarely, and only one of them
                                out.push_back(g.somebody(g.place("hall", -20.85f, 31.05f), 253, static_cast<float>(g.view.named("Female_Adult_05")) + .42f));
                              }});

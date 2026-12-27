#pragma once
// A pole of balloon dogs and flowers, and a child-sized decision being made in front of it.
static Idea balloon_artist({.name = "balloon_artist",
                            .about = "Balloons, any animal",
                            .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                              if (!g.riding() || g.station->name != "times_sq") return;
                              out.push_back(g.somebody(g.place("north_ent", 55.f, 74.f), 190, 20.302192f));
                              out.push_back(g.somebody(g.place("north_ent", 53.8f, 72.3f), 25, 13.56f));
                              out.push_back(g.somebody(g.place("north_ent", 54.6f, 72.0f), 10, 31.34f));
                            }});

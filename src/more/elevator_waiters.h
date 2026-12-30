#pragma once
// The elevator over the 4 5 6 is behind a yellow barrier, so people stop to read the work notice taped inside the glass and work out their other way up.
static Idea elevator_waiters({.name = "elevator_waiters",
                              .about = "People are reading the notice on the broken elevator", .part = true,
                              .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                if (!g.riding() || g.station->name != "union_sq") return;
                                out.push_back(g.somebody(g.place("out_sw", 62.31f, -3.15f), 4, 12.42f));
                                out.push_back(g.somebody(g.place("out_sw", 61.50f, -3.55f), 348, 24.68f));
                                out.push_back(g.somebody(g.place("out_sw", 63.20f, -3.45f), 150, 9.21f));
                              }});

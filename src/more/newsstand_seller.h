#pragma once
// The newsstand in the mezzanine has somebody behind its counter now, between the till and the shelves.
static Idea newsstand_seller({.name = "newsstand_seller",
                              .about = "Somebody works the newsstand counter", .part = true,
                              .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                if (!g.riding() || g.station->name != "union_sq") return;
                                CrowdView::Seat s = g.somebody(g.place("main", 79.50f, -0.80f), 328, 20.302192f);
                                s.x += 79.88f - 79.50f, s.z += -(-2.02f) - -(-0.80f);  // behind the counter, where the plan has no floor of its own
                                out.push_back(s);
                              }});

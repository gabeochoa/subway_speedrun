#pragma once
// The fare machines by the L are never both free. Somebody is at each one, and two more are waiting behind the nearer one.
static Idea fare_queue({.name = "fare_queue",
                        .about = "People are using the fare machines, with a short queue", .part = true,
                        .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                          if (!g.riding() || g.station->name != "union_sq") return;
                          out.push_back(g.somebody(g.place("out_lw", -22.55f, -9.82f), 89, 12.35f));
                          out.push_back(g.somebody(g.place("out_lw", -23.72f, -9.63f), 96, 24.62f));
                          out.push_back(g.somebody(g.place("out_lw", -24.82f, -9.96f), 84, 17.18f));
                          out.push_back(g.somebody(g.place("out_lw", -22.52f, -11.24f), 89, 29.81f));
                        }});

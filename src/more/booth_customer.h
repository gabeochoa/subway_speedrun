#pragma once
// Somebody leans into the speaking grille of the booth on the Broadway platform, with one more person waiting behind them.
static Idea booth_customer({.name = "booth_customer",
                            .about = "Somebody is talking through the booth grille",
                            .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                              if (!g.riding()) return;
                              out.push_back(g.somebody(g.place("bway_up", -21.19f, 84.94f), 340, 12.42f));
                              out.push_back(g.somebody(g.place("bway_up", -20.75f, 84.00f), 330, 24.68f));
                            }});

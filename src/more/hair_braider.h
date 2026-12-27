#pragma once
// A braider has a chair, a client under a cape, and a rack of hair in five colours.
static Idea hair_braider({.name = "hair_braider",
                          .about = "Braids, walk-ins welcome",
                          .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                            if (!g.riding() || g.station->name != "times_sq") return;
                            out.push_back(g.somebody(g.place("hall42", 3.5f, 60.2f), 180, 12.30f, CrowdView::SITTING));
                            out.push_back(g.somebody(g.place("hall42", 3.5f, 61.0f), 180, 10.301918f));
                          }});

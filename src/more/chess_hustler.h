#pragma once
// Five-minute chess for five dollars, a game already in progress and the clock running.
static Idea chess_hustler({.name = "chess_hustler",
                           .about = "Five-minute chess for five dollars",
                           .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                             if (!g.riding() || g.station->name != "times_sq") return;
                             out.push_back(g.somebody(g.place("hall42", 52.f, 57.1f), 0, 24.38f, CrowdView::SITTING));
                             out.push_back(g.somebody(g.place("hall42", 52.f, 58.3f), 180, 12.30f, CrowdView::SITTING));
                             out.push_back(g.somebody(g.place("hall42", 53.2f, 57.8f), 255, 31.34f));
                           }});

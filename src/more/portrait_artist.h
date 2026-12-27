#pragma once
// An artist, a sitter trying not to move, and a portrait half done on the easel.
static Idea portrait_artist({.name = "portrait_artist",
                             .about = "Your portrait in ten minutes",
                             .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                               if (!g.riding() || g.station->name != "times_sq") return;
                               out.push_back(g.somebody(g.place("hall42", 58.f, 64.4f), 0, 24.38f, CrowdView::SITTING));
                               out.push_back(g.somebody(g.place("hall42", 58.15f, 66.65f), 180, 12.30f, CrowdView::SITTING));
                             }});

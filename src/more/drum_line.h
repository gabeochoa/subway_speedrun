#pragma once
// Three drummers against the wall over the 1 2 3: buckets, a real snare, and a cadence with a roll at the end of it.
static Idea drum_line({.name = "drum_line",
                       .about = "A drum line plays over the 1 2 3",
                       .people =
                           [](Game &g, std::vector<CrowdView::Seat> &out) {
                             if (!g.riding() || g.station->name != "times_sq") return;
                             out.push_back(g.somebody(g.place("hall42", 10.75f, 73.2f), 180, 24.38f, CrowdView::SITTING));
                             out.push_back(g.somebody(g.place("hall42", 12.0f, 73.3f), 185, 15.304795f));
                             out.push_back(g.somebody(g.place("hall42", 13.3f, 73.2f), 175, 30.302192f));
                           },
                       .sound =
                           [](Game &g, Sounds &s, float) {
                             if (g.station->name != "times_sq") return;
                             const Game::Place at = g.place("hall42", 12.f, 72.5f);
                             const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 8);
                             if (ear.volume > .003f) s.loop("drum_line", .85f * ear.volume, ear.pan);
                           }});

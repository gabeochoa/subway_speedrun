#pragma once
// Three cards on a cardboard box and a small crowd who all think they saw where the queen went.
static Idea card_magic({.name = "card_magic",
                        .about = "Three cards on a cardboard box",
                        .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                          if (!g.riding() || g.station->name != "times_sq") return;
                          out.push_back(g.somebody(g.place("hall42", 20.f, 58.7f), 0, 20.302192f));
                          const float who[] = {13.56f, 31.34f, 8.41f, 27.81f};
                          for (int i = 0; i < 4; i++) out.push_back(g.somebody(g.place("hall42", 18.8f + i * .85f, 60.9f + (i % 2) * .35f), 180 + (i - 1.5f) * 18, who[i]));
                        }});

#pragma once
// A souvenir blanket by the wall, statues and caps and snow globes in rows, with strings at the corners so the whole shop can leave at once.
static Idea souvenir_man({.name = "souvenir_man",
                          .about = "A souvenir blanket is laid out by the wall",
                          .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                            if (!g.riding() || g.station->name != "times_sq") return;
                            out.push_back(g.somebody(g.place("hall42", 32.7f, 56.2f), 10, 20.302192f));
                            out.push_back(g.somebody(g.place("hall42", 31.2f, 58.4f), 205, 13.56f));
                          }});

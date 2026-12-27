#pragma once
// Two visitors have stopped against the wall in the hall with a paper map opened out and their suitcase parked beside them.
static Idea paper_map_tourists({.name = "paper_map_tourists",
                                .about = "Visitors are reading a paper map in the hall",
                                .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                  if (!g.riding()) return;
                                  out.push_back(g.somebody(g.place("hall", -7.85f, 31.35f), 342, 12.305754f));
                                  out.push_back(g.somebody(g.place("hall", -7.25f, 31.55f), 332, 29.306987f));
                                }});

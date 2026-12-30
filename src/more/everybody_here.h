#pragma once
// Everybody there is, standing in rows in the north hall in people.txt order, off unless somebody asks to see them.
// The kinds a seed draws come first, then the other bodies they can be seen in, then whoever is only here by name.
namespace everybody_here {
inline Idea idea{{.name = "everybody_here", .about = "every body there is, in rows, for looking at them", .terminal = true, .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
  if (!g.riding()) return;
  for (int i = 0; i < g.view.bodies(); i++)
    out.push_back(g.somebody(g.place("north", -49.0f + 1.2f * static_cast<float>(i % 7) - .7f * static_cast<float>(i / 7), 137.0f + 2.4f * static_cast<float>(i / 7)), 180, static_cast<float>(i) + .5f));
}, .usual = 0}};
}

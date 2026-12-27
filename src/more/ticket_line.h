#pragma once
// The half-price line starts underground, with a board of tonight's made-up shows and people studying it.
static Idea ticket_line({.name = "ticket_line",
                         .about = "The half-price line",
                         .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                           if (!g.riding() || g.station->name != "times_sq") return;
                           const float who[] = {13.56f, 31.34f, 8.41f, 27.81f, 18.67f, 3.23f, 21.18f, 16.88f, 29.45f, 10.61f};
                           for (int i = 0; i < 10; i++)
                             out.push_back(g.somebody(g.place("hall42", 62.f - i * .72f, 63.f + .25f * std::sin(i * 1.7f)), 272 + 10 * std::sin(i * 2.3f), who[i], i % 3 ? 1.f : CrowdView::BUSY + 1));
                         }});

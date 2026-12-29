#pragma once
// For looking at the clothes: five people side by side. Off unless somebody asks. The clothes themselves are in person.vs.
static Idea new_york_clothes({.name = "new_york_clothes_row",
                              .about = "Five people in winter clothes", .terminal = true,
                              .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                                if (!g.riding()) return;
                                const float who[] = {20.209179f, 21.213015f, 33.271925f, 3.210000f, 20.247265f};
                                for (int i = 0; i < 5; i++) out.push_back(g.somebody(g.place("main", 64.6f, 7.3f + i * .62f), i % 2 ? 180.f : 255.f, who[i]));
                              },
                              .usual = 0});

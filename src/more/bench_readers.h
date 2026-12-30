#pragma once
// Two people on the Broadway benches are reading instead of looking at a phone: one has the paper open, one has a paperback.
// The game picks seats nobody else took, so they never sit inside another person on a different seed.
static Idea bench_readers({.name = "bench_readers",
                           .about = "People are reading on the platform benches", .part = true,
                           .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                             g.station->rooms.piece("bench_readers").placed.clear(), g.station->rooms.piece("bench_book").placed.clear();
                             if (!g.riding() || g.station->name != "union_sq") return;
                             const struct { float x, d, faces; } seats[] = {{1.54f, 22.35f, 68}, {1.25f, 22.23f, 248}, {1.77f, 21.79f, 68}, {1.47f, 21.67f, 248},
                                                                            {1.98f, 21.23f, 68}, {1.69f, 21.11f, 248}, {2.21f, 20.67f, 68}, {1.91f, 20.55f, 248},
                                                                            {-19.55f, 82.58f, 70}, {-19.13f, 81.45f, 70}, {-18.92f, 80.89f, 70}};
                             int made = 0;
                             for (const auto &s : seats) {
                               if (made >= 2) break;
                               if (std::ranges::any_of(out, [&](const CrowdView::Seat &o) { return std::hypot(o.x + o.sx - s.x, -(o.z + o.sz) - s.d) < .18f; })) continue;
                               out.push_back(g.somebody(g.place("bway_up", s.x, s.d), s.faces, made ? 12.305754f : 20.302192f, CrowdView::SITTING));
                               g.station->rooms.piece(made ? "bench_book" : "bench_readers").placed = {Game::stands(g.place("bway_up", s.x, s.d), s.faces)};
                               made++;
                             }
                           }});

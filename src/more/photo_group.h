#pragma once
// A group posing in the plaza while somebody backs up to get the screens in.
struct PhotoStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr PhotoStreet PHOTOSTREETS[] = {{"up_41_bway", 11.45f, -42.77f, -0.953f, 0.303f, -0.303f, -0.953f, 18.30f}};
static Idea photo_group({.name = "photo_group",
                         .about = "People pose for a picture in the plaza",
                         .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                           if (g.station->name != "times_sq") return;
                           for (const PhotoStreet &s : PHOTOSTREETS) {
                             const Game::Place base = g.place(s.zone, s.x, s.d);
                             for (int i = 0; i < 9; i++) {
                               const float x = -1.6f + static_cast<float>(i % 5) * .8f, l = 8.2f + static_cast<float>(i / 5) * .7f;
                               Game::Place at = base;
                               at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                               out.push_back(g.somebody(at, std::atan2(-s.vx, -s.vd) * 180 / PI_F, static_cast<float>((i * 11) % 34) + Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 23 + 5)), 3)));
                             }
                             Game::Place photographer = base;
                             photographer.at = {s.x + 4.6f * s.vx, s.y - .15f, -(s.d + 4.6f * s.vd)};
                             out.push_back(g.somebody(photographer, std::atan2(s.vx, s.vd) * 180 / PI_F, 17.0f + Crowd::share(Crowd::scramble(91), 3)));
                           }
                         }});

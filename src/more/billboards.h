#pragma once
// The screens themselves: the pictures change, and their light lands on the street in their own colors.
struct BoardStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr BoardStreet BOARDSTREETS[] = {{"up_42_7w", -42.17f, 92.77f, 0.826f, 0.563f, -0.563f, 0.826f, 18.30f}, {"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}, {"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}, {"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}, {"up_41_bway", 11.45f, -42.77f, -0.953f, 0.303f, -0.303f, -0.953f, 18.30f}, {"up_40_7", -109.64f, -56.02f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_w", -10.84f, -98.80f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_e", 39.76f, -127.71f, -0.707f, -0.707f, 0.707f, -0.707f, 18.30f}};
static Idea billboards({.name = "billboards",
                        .about = "Walls of screens light up Times Square", .part = true,
                        .things = [](Game &g, const View &, const Zones &seen) {
                          if (g.station->name != "times_sq") return;
                          static const char *FRAMES[] = {"billboards", "billboards_b", "billboards_c"};
                          for (const char *n : FRAMES) g.station->rooms.piece(n).placed.clear();
                          for (size_t zi = 0; zi < std::size(BOARDSTREETS); zi++) {
                            const BoardStreet &s = BOARDSTREETS[zi];
                            const Game::Place base = g.place(s.zone, s.x, s.d);
                            if (!seen[base.zone]) continue;
                            const int frame = static_cast<int>(g.crowd.time() / 5 + static_cast<float>(zi)) % 3;
                            for (auto [x, l, faces] : {std::array<float, 3>{0, 13.7f, 180}, std::array<float, 3>{-15.7f, 5.0f, 90}, std::array<float, 3>{15.7f, 5.0f, 270}}) {
                              Game::Place at = base;
                              at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                              const float a = faces * PI_F / 180;
                              const float dx = std::cos(a) * s.vx + std::sin(a) * s.ux, dd = std::cos(a) * s.vd + std::sin(a) * s.ud;
                              g.station->rooms.piece(FRAMES[(frame + (x == 0 ? 0 : x < 0 ? 1 : 2)) % 3]).placed.push_back(Game::stands(at, std::atan2(dx, dd) * 180 / PI_F));
                            }
                            static constexpr float COLORS[][3] = {{2.6f, .5f, .8f}, {.4f, 1.2f, 2.8f}, {2.8f, 1.7f, .4f}, {.4f, 2.4f, 1.8f}, {2.2f, .5f, 2.6f}};
                            for (int i = 0; i < 5; i++) {
                              const float x = -12.0f + static_cast<float>(i) * 6.0f, l = 12.6f;
                              const float *c = COLORS[(i + frame * 2) % 5];
                              g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 8.5f, -(s.d + x * s.ud + l * s.vd)}, 3.4f, {c[0], c[1], c[2], .20f, 1}, Sprites::SOFT, 1.5f);
                              const float px = s.x + x * s.ux + 7.5f * s.vx, pz = -(s.d + x * s.ud + 7.5f * s.vd);
                              g.sprites.quad({{{px - 3.2f, s.y - .10f, pz - 3.2f}, {px + 3.2f, s.y - .10f, pz - 3.2f}, {px + 3.2f, s.y - .10f, pz + 3.2f}, {px - 3.2f, s.y - .10f, pz + 3.2f}}},
                                             {c[0] * .55f, c[1] * .55f, c[2] * .55f, .20f, 1}, Sprites::SOFT);
                            }
                          }
                        }});

#pragma once
// People who are not going anywhere for a minute: waiting at the curb, smoking by the railings, looking down the street for a bus.
struct WaitStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr WaitStreet WAITSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static Idea curb_waiters({.name = "curb_waiters",
                          .about = "People wait at the curb and by the railings",
                          .people = [](Game &g, std::vector<CrowdView::Seat> &out) {
                            if (!g.riding()) return;
                            static constexpr float SPOTS[][3] = {{-6.2f, 2.72f, 0}, {-5.4f, 2.78f, 12}, {4.8f, 2.74f, -18}, {-3.1f, -.7f, 160}, {3.3f, -.75f, 205}, {7.6f, 2.6f, 30}};
                            for (const WaitStreet &s : WAITSTREETS) {
                              const Game::Place base = g.place(s.zone, s.x, s.d);
                              for (size_t i = 0; i < std::size(SPOTS); i++) {
                                const float x = SPOTS[i][0], l = SPOTS[i][1];
                                Game::Place at = base;
                                at.at = {s.x + x * s.ux + l * s.vx, s.y, -(s.d + x * s.ud + l * s.vd)};
                                // local 0 faces the road; turn it into a compass heading
                                const float a = SPOTS[i][2] * PI_F / 180;
                                const float dx = std::cos(a) * s.vx + std::sin(a) * s.ux, dd = std::cos(a) * s.vd + std::sin(a) * s.ud;
                                const float who = static_cast<float>((i * 7 + static_cast<int>(std::abs(s.x)) % 9) % 34) + .13f + static_cast<float>(i) * .11f;
                                out.push_back(g.somebody(at, std::atan2(dx, dd) * 180 / PI_F, who));
                              }
                            }
                          }});

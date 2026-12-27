#pragma once
// Leaves and a plastic bag working their way along the sidewalk, up in the gusts and down again.
struct LeafStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr LeafStreet LEAFSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static Idea blowing_leaves({.name = "blowing_leaves",
                            .about = "Leaves and a plastic bag blow along the sidewalk",
                            .things = [](Game &g, const View &, const Zones &seen) {
                              if (!g.riding()) return;
                              for (const LeafStreet &s : LEAFSTREETS) {
                                if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                                const float gust = std::max(0.0f, std::sin(g.crowd.time() * .45f + s.x)) ;
                                for (int i = 0; i < 30; i++) {
                                  const uint32_t dice = Crowd::scramble(g.crowd.seed + 991);
                                  const float a = Crowd::share(dice, i * 3), b = Crowd::share(dice, i * 3 + 1), c = Crowd::share(dice, i * 3 + 2);
                                  const float x = std::fmod(a * 34 + g.crowd.time() * (1.2f + c * 2.2f) * (.35f + gust), 34.0f) - 17;
                                  const float l = -.5f + b * 4.2f + std::sin(g.crowd.time() * 1.3f + a * 30) * .5f;
                                  const float y = .04f + gust * (0.15f + c * .8f) * std::abs(std::sin(g.crowd.time() * (1 + c * 2) + a * 40));
                                  g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + y, -(s.d + x * s.ud + l * s.vd)}, .040f + c * .030f,
                                                {.55f + c * .30f, .38f + a * .16f, .16f, .95f}, Sprites::SQUARE, .72f, g.crowd.time() * (3 + c * 7) + a * 20);
                                }
                                const float x = std::fmod(g.crowd.time() * 2.1f + 9, 38.0f) - 19;
                                const float l = 1.4f + std::sin(g.crowd.time() * .8f) * 1.1f;
                                const float y = .16f + gust * 1.15f * std::abs(std::sin(g.crowd.time() * 1.7f));
                                for (int i = 0; i < 5; i++)
                                  g.sprites.add({s.x + (x + i * .07f) * s.ux + l * s.vx, s.y + y + std::sin(i * 2.4f + g.crowd.time() * 6) * .10f, -(s.d + (x + i * .07f) * s.ud + l * s.vd)},
                                                .16f, {1.7f, 1.75f, 1.8f, .42f}, Sprites::PUFF, 1.25f, i + g.crowd.time() * 3);
                              }
                            }});

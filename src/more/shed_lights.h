#pragma once
// Bare bulbs strung under the sidewalk sheds, so the tunnel at the end of the street is not a black hole.
struct ShedStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr ShedStreet SHEDSTREETS[] = {{"up_pw", -42.13f, 34.08f, -0.345f, 0.939f, -0.938f, -0.346f, 12.20f}, {"up_pk", 13.88f, 65.87f, 1.000f, -0.011f, 0.011f, 1.000f, 12.85f}, {"up_16w", -69.43f, 156.21f, -0.987f, 0.160f, -0.159f, -0.987f, 16.10f}, {"up_16", -66.10f, 185.02f, 0.993f, -0.119f, 0.120f, 0.993f, 16.40f}, {"up_lw", -41.76f, -14.59f, -0.012f, 1.000f, -1.000f, -0.013f, 11.30f}, {"up_sw", -10.45f, -13.30f, 0.025f, -1.000f, 1.000f, 0.025f, 11.30f}, {"up_4w", 50.99f, -8.56f, -0.005f, 1.000f, -1.000f, -0.005f, 11.40f}, {"up_4e", 65.89f, -8.59f, 0.000f, -1.000f, 1.000f, 0.000f, 11.40f}, {"up_se", 111.03f, -10.88f, -0.025f, 1.000f, -1.000f, -0.025f, 11.40f}, {"up_see", 124.27f, -10.60f, 0.000f, -1.000f, 1.000f, 0.001f, 11.40f}, {"up_zk", 118.07f, 18.98f, 0.005f, -1.000f, 1.000f, 0.006f, 12.10f}, {"up_15", 58.32f, 74.48f, 0.830f, 0.558f, -0.558f, 0.830f, 13.70f}};
static Idea shed_lights({.name = "shed_lights",
                         .about = "Bulbs light the sidewalk sheds at the end of the street",
                         .things = [](Game &g, const View &, const Zones &seen) {
                           if (!g.riding()) return;
                           for (const ShedStreet &s : SHEDSTREETS) {
                             if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                             for (float side : {-1.0f, 1.0f})
                               for (int i = 0; i < 7; i++) {
                                 const float x = side * (11.4f + static_cast<float>(i) * .92f), l = 1.3f;
                                 const bool dead = i == 4 && side > 0;
                                 if (dead) continue;
                                 const float flicker = i == 2 && side < 0 ? .55f + .45f * std::sin(g.crowd.time() * 23) * std::sin(g.crowd.time() * 3.1f) : 1.0f;
                                 g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 2.42f, -(s.d + x * s.ud + l * s.vd)}, .055f, {3.4f * flicker, 2.6f * flicker, 1.6f * flicker, .9f, 1}, Sprites::DISC);
                                 g.sprites.add({s.x + x * s.ux + l * s.vx, s.y + 2.42f, -(s.d + x * s.ud + l * s.vd)}, .30f, {1.8f * flicker, 1.35f * flicker, .8f * flicker, .20f, 1}, Sprites::SOFT);
                                 const float px = s.x + x * s.ux + l * s.vx, pz = -(s.d + x * s.ud + l * s.vd);
                                 g.sprites.quad({{{px - .85f, s.y + .03f, pz - .85f}, {px + .85f, s.y + .03f, pz - .85f}, {px + .85f, s.y + .03f, pz + .85f}, {px - .85f, s.y + .03f, pz + .85f}}},
                                               {1.15f * flicker, .86f * flicker, .52f * flicker, .20f, 1}, Sprites::SOFT);
                               }
                           }
                         }});

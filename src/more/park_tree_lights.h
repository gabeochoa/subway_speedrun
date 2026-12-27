#pragma once
// White lights wound round the park trees, the way the park does it every winter.
struct ParkTreeAt { const char *zone; float x, d, y; };
static constexpr ParkTreeAt PARK_TREES[] = {{"up_pk", 3.79f, 63.97f, 12.85f}, {"up_pk", 3.35f, 69.48f, 12.85f}, {"up_pk", 1.40f, 73.50f, 12.85f}, {"up_pk", 8.39f, 63.92f, 12.85f}, {"up_pk", 7.95f, 69.43f, 12.85f}, {"up_pk", 6.00f, 73.45f, 12.85f}, {"up_pk", 25.59f, 63.74f, 12.85f}, {"up_pk", 25.15f, 69.24f, 12.85f}, {"up_pk", 23.20f, 73.26f, 12.85f}, {"up_pk", 30.79f, 63.68f, 12.85f}, {"up_pk", 30.35f, 69.19f, 12.85f}, {"up_pk", 28.40f, 73.21f, 12.85f}, {"up_pw", -36.74f, 25.23f, 12.20f}, {"up_pw", -41.73f, 22.86f, 12.20f}, {"up_pw", -44.79f, 19.60f, 12.20f}, {"up_pw", -38.33f, 29.54f, 12.20f}, {"up_pw", -43.32f, 27.17f, 12.20f}, {"up_pw", -46.38f, 23.92f, 12.20f}, {"up_pw", -44.27f, 45.68f, 12.20f}, {"up_pw", -49.26f, 43.32f, 12.20f}, {"up_pw", -52.32f, 40.06f, 12.20f}, {"up_pw", -46.06f, 50.56f, 12.20f}, {"up_pw", -51.05f, 48.20f, 12.20f}, {"up_pw", -54.12f, 44.94f, 12.20f}};
static Idea park_tree_lights({.name = "park_tree_lights",
                              .about = "White lights are wound round the trees in the park",
                              .things = [](Game &g, const View &, const Zones &seen) {
                                if (!g.riding()) return;
                                for (const ParkTreeAt &s : PARK_TREES) {
                                  if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                                  for (int i = 0; i < 150; i++) {
                                    const float t = static_cast<float>(i) / 150;
                                    const float a = t * 46 + s.x, r = .20f + t * t * 1.9f;
                                    const float wobble = std::sin(static_cast<float>(i) * 12.3f + s.d) * (.05f + t * .35f);
                                    g.sprites.add({s.x + std::cos(a) * (r + wobble), s.y + .35f + t * 4.3f, -s.d + std::sin(a) * (r - wobble)}, .045f,
                                                  {3.0f, 2.7f, 2.1f, .75f, 1}, Sprites::SOFT);
                                  }
                                }
                              }});

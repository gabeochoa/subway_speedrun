#pragma once
// The traffic lights actually change, with a glow you can see from the top of the stairs.
struct TrafficHeadAt { const char *zone; float x, d, y; int other; };
static constexpr TrafficHeadAt TRAFFIC_HEADS[] = {{"up_pw", -53.44f, 39.51f, 12.20f, 1}, {"up_pw", -53.02f, 38.38f, 12.20f, 1}, {"up_pw", -47.03f, 22.90f, 12.20f, 0}, {"up_pw", -47.44f, 24.03f, 12.20f, 0}, {"up_pk", 22.97f, 74.51f, 12.85f, 1}, {"up_pk", 21.77f, 74.52f, 12.85f, 1}, {"up_pk", 5.17f, 74.42f, 12.85f, 0}, {"up_pk", 6.37f, 74.41f, 12.85f, 0}, {"up_16w", -78.84f, 154.35f, 16.10f, 1}, {"up_16w", -77.66f, 154.16f, 16.10f, 1}, {"up_16w", -61.23f, 151.78f, 16.10f, 0}, {"up_16w", -62.41f, 151.97f, 16.10f, 0}, {"up_16", -56.76f, 187.27f, 16.40f, 1}, {"up_16", -57.95f, 187.41f, 16.40f, 1}, {"up_16", -74.47f, 189.11f, 16.40f, 0}, {"up_16", -73.28f, 188.97f, 16.40f, 0}, {"up_lw", -45.21f, -5.63f, 11.30f, 1}, {"up_lw", -45.20f, -6.83f, 11.30f, 1}, {"up_lw", -44.71f, -23.43f, 11.30f, 0}, {"up_lw", -44.73f, -22.23f, 11.30f, 0}, {"up_sw", -6.88f, -22.21f, 11.30f, 1}, {"up_sw", -6.91f, -21.01f, 11.30f, 1}, {"up_sw", -7.61f, -4.43f, 11.30f, 0}, {"up_sw", -7.58f, -5.63f, 11.30f, 0}, {"up_4w", 47.60f, 0.42f, 11.40f, 1}, {"up_4w", 47.61f, -0.78f, 11.40f, 1}, {"up_4w", 47.98f, -17.38f, 11.40f, 0}, {"up_4w", 47.97f, -16.18f, 11.40f, 0}, {"up_4e", 69.23f, -17.59f, 11.40f, 1}, {"up_4e", 69.23f, -16.39f, 11.40f, 1}, {"up_4e", 68.94f, 0.21f, 11.40f, 0}, {"up_4e", 68.95f, -0.99f, 11.40f, 0}, {"up_se", 107.47f, -1.97f, 11.40f, 1}, {"up_se", 107.49f, -3.17f, 11.40f, 1}, {"up_se", 108.18f, -19.75f, 11.40f, 0}, {"up_se", 108.15f, -18.55f, 11.40f, 0}, {"up_see", 127.61f, -19.59f, 11.40f, 1}, {"up_see", 127.61f, -18.39f, 11.40f, 1}, {"up_see", 127.32f, -1.79f, 11.40f, 0}, {"up_see", 127.32f, -2.99f, 11.40f, 0}, {"up_zk", 121.46f, 10.00f, 12.10f, 1}, {"up_zk", 121.45f, 11.20f, 12.10f, 1}, {"up_zk", 121.09f, 27.80f, 12.10f, 0}, {"up_zk", 121.09f, 26.60f, 12.10f, 0}, {"up_15", 63.93f, 82.27f, 13.70f, 1}, {"up_15", 62.93f, 81.60f, 13.70f, 1}, {"up_15", 49.32f, 72.10f, 13.70f, 0}, {"up_15", 50.31f, 72.77f, 13.70f, 0}};
static Idea traffic_lights_change({.name = "traffic_lights_change",
                                   .about = "Traffic lights change from green to yellow to red",
                                   .things = [](Game &g, const View &, const Zones &seen) {
                                     if (!g.riding()) return;
                                     for (const TrafficHeadAt &s : TRAFFIC_HEADS) {
                                       if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                                       const float t = std::fmod(g.crowd.time() + (s.other ? 15.0f : 0.0f), 30.0f);
                                       const int lit = t < 12 ? 2 : t < 15 ? 1 : 0;  // 0 red on top, 1 yellow, 2 green
                                       const float h = 4.55f - static_cast<float>(lit) * .30f;
                                       const Sprites::Color c = lit == 0 ? Sprites::Color{3.4f, .3f, .2f, .8f, 1} : lit == 1 ? Sprites::Color{3.4f, 2.0f, .3f, .85f, 1} : Sprites::Color{.3f, 3.0f, 1.2f, .8f, 1};
                                       g.sprites.add({s.x, s.y + h, -s.d}, .17f, c, Sprites::DISC);
                                       g.sprites.add({s.x, s.y + h, -s.d}, .46f, {c.r, c.g, c.b, .30f, 1}, Sprites::SOFT);
                                     }
                                   }});

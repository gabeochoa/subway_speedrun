#pragma once
// A halo round the green and white globes at the top of the stairs.
struct GlobeAt { const char *zone; float x, d, y; };
static constexpr GlobeAt GLOBES[] = {{"up_16w", -67.66f, 155.92f, 16.10f}, {"up_16w", -71.19f, 156.49f, 16.10f}, {"up_16", -67.87f, 185.24f, 16.40f}, {"up_16", -64.32f, 184.81f, 16.40f}, {"up_lw", -41.75f, -15.58f, 11.30f}, {"up_lw", -41.77f, -13.60f, 11.30f}, {"up_sw", -10.47f, -12.31f, 11.30f}, {"up_sw", -10.42f, -14.29f, 11.30f}, {"up_4w", 50.99f, -9.45f, 11.40f}, {"up_4w", 50.99f, -7.67f, 11.40f}, {"up_4e", 65.89f, -7.75f, 11.40f}, {"up_4e", 65.89f, -9.43f, 11.40f}, {"up_se", 111.04f, -11.62f, 11.40f}, {"up_se", 111.01f, -10.14f, 11.40f}, {"up_see", 124.27f, -9.76f, 11.40f}, {"up_see", 124.27f, -11.44f, 11.40f}};
static Idea globe_lamp_glow({.name = "globe_lamp_glow",
                             .about = "The subway globes glow in the cold air",
                             .things = [](Game &g, const View &, const Zones &seen) {
                               if (!g.riding()) return;
                               for (const GlobeAt &s : GLOBES) {
                                 if (!seen[g.place(s.zone, s.x, s.d).zone]) continue;
                                 const float breathe = 1 + .05f * std::sin(g.crowd.time() * 2.3f + s.x);
                                 g.sprites.add({s.x, s.y + 2.64f, -s.d}, .30f * breathe, {2.2f, 2.5f, 2.0f, .55f, 1}, Sprites::SOFT);
                                 g.sprites.add({s.x, s.y + 2.64f, -s.d}, .85f * breathe, {.7f, 1.3f, .8f, .20f, 1}, Sprites::SOFT);
                               }
                             }});

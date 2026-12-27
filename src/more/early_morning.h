#pragma once
// Early morning, before the shops open. The sun is low down the cross street, steam comes up through the grates,
// and down the stairs there is a cold blue patch of daylight on the first steps.

namespace early_morning {
struct Step { raylib::Vector3 at; size_t zone; float wall, top; };
static std::vector<Step> steps;
static const FloorPlan *for_plan = nullptr;
static void find_steps(Game &g) {
  if (for_plan == g.floor) return;
  for_plan = g.floor, steps.clear();
  std::vector<float> highest(g.floor->zones.size(), -1e9f);
  for (size_t c = 0; c < g.floor->zone.size(); c++)
    if (g.floor->open[c]) highest[g.floor->zone[c]] = std::max(highest[g.floor->zone[c]], g.floor->rise[c]);
  for (int z = 0; z < g.floor->h; z += 2)
    for (int x = 0; x < g.floor->w; x += 2) {
      const size_t c = static_cast<size_t>(z * g.floor->w + x);
      const size_t zone = g.floor->zone[c];
      if (!g.floor->open[c] || !g.floor->zones[zone].starts_with("st_")) continue;
      const Spot to = g.floor->shift[zone];
      steps.push_back({{g.floor->x0 + (x + .5f) * FloorPlan::CELL + to.x, g.floor->rise[c], g.floor->z0 + (z + .5f) * FloorPlan::CELL + to.z}, zone, g.floor->wall[c], highest[zone] - g.floor->rise[c]});
    }
}

static void flat(Game &g, raylib::Vector3 at, float r, Sprites::Color c) {
  g.sprites.quad({raylib::Vector3{at.x - r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z + r}, raylib::Vector3{at.x - r, at.y, at.z + r}}, c, Sprites::SOFT);
}
}  // namespace early_morning

static Idea early_morning_idea{{
    .name = "early_morning",
    .about = "Early morning",
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          early_morning::find_steps(g);
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          if (street) {
            g.film.looks.push_back("early_morning");
            // Steam from the grates, in columns that belong to the street.
            const raylib::Vector3 eye = v.cam.position;
            for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) {
              const int cx = static_cast<int>(std::floor(eye.x / 7)) + x, cz = static_cast<int>(std::floor(eye.z / 7)) + z;
              const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663) + 41);
              if (Crowd::share(dice, 0) > .5f) continue;
              const float bx = (cx + Crowd::share(dice, 1)) * 7, bz = (cz + Crowd::share(dice, 2)) * 7;
              for (int k = 0; k < 7; k++) {
                const float rise = std::fmod(g.you.time * .22f + k / 7.f + Crowd::share(dice, 3), 1.f);
                g.sprites.add({bx + std::sin(rise * 7 + k) * .35f * rise + rise * 1.2f, eye.y - 1.35f + rise * 3.4f, bz + std::cos(rise * 6 + k) * .3f * rise}, .35f + rise * 1.1f, {.95f, .92f, .88f, .30f * (1 - rise) * std::clamp(rise * 5, 0.f, 1.f), 0}, Sprites::PUFF, .8f, k * 1.7f + g.you.time * .05f);
              }
            }
          }
          for (const auto &s : early_morning::steps) {
            if (!seen[s.zone] || s.top > 2.6f || std::hypot(s.at.x - v.cam.position.x, s.at.z - v.cam.position.z) > 34) continue;
            const float r = .30f, daylight = std::clamp(1 - s.top / 2.6f, 0.f, 1.f);
            early_morning::flat(g, {s.at.x, s.at.y + .17f, s.at.z}, r, {.55f, .72f, 1.25f, .58f * daylight, 1});
          }
        },
    .usual = 0,
}};

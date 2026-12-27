#pragma once
// A snow storm. The air up there is white, hardly anybody has come out in it, and the steps have snow on them
// except down the middle, where the few who did come have trodden it through.

namespace snow_storm {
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
}  // namespace snow_storm

namespace snow_storm { static std::vector<std::pair<size_t, Spot>> hidden; }
static Idea snow_storm_idea{{
    .name = "snow_storm",
    .about = "A snow storm",
    .camera =
        [](Game &g, View &, Zones &) {
          snow_storm::hidden.clear();
          for (size_t i = 0; i < g.crowd.x.size(); i++)
            if (Crowd::share(g.crowd.dice[i], 31) > .16f) snow_storm::hidden.push_back({i, {g.crowd.x[i], g.crowd.z[i]}}), g.crowd.x[i] += 10000, g.crowd.last_x[i] += 10000;
        },
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          for (auto &[i, at] : snow_storm::hidden) g.crowd.x[i] = at.x, g.crowd.last_x[i] -= 10000;
          snow_storm::hidden.clear();
          snow_storm::find_steps(g);
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          if (street) {
            g.film.looks.push_back("snow_storm");
            const raylib::Vector3 eye = v.cam.position;
            for (int x = -6; x <= 6; x++) for (int z = -6; z <= 6; z++) for (int k = 0; k < 10; k++) {
              const int cx = static_cast<int>(std::floor(eye.x)) + x, cz = static_cast<int>(std::floor(eye.z)) + z;
              const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663 ^ k * 83492791) + 17);
              const float fall = std::fmod(Crowd::share(dice, 2) * 5 - g.you.time * (1.1f + Crowd::share(dice, 5)) + 500, 5.f);
              const raylib::Vector3 at{cx + Crowd::share(dice, 1) + std::sin(g.you.time * 1.7f + k * 2 + cx) * .35f + fall * .28f, eye.y - 1.4f + fall, cz + Crowd::share(dice, 3) + std::cos(g.you.time * 1.3f + k) * .25f};
              if (std::hypot(at.x - eye.x, at.z - eye.z) < 9) g.sprites.add(at, .014f + Crowd::share(dice, 6) * .018f, {1.6f, 1.65f, 1.8f, .9f, 0}, Sprites::FLAKE, 1, g.you.time + k);
            }
          }
          for (const auto &s : snow_storm::steps) {
            if (!seen[s.zone] || std::hypot(s.at.x - v.cam.position.x, s.at.z - v.cam.position.z) > 36) continue;
            const float trodden = std::clamp(1.15f - s.wall * 1.5f, .08f, 1.f) * std::clamp(1.2f - s.top / 5, .25f, 1.f);
            snow_storm::flat(g, {s.at.x, s.at.y + .17f, s.at.z}, .32f, {.92f, .95f, 1.05f, .92f * trodden, 0});
          }
        },
    .usual = 0,
}};

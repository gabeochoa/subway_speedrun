#pragma once
// Noon. The street is flat and bright, the stairs glow at the top, and your eyes need a moment either way: coming
// up you are blinded for a breath, and going down the station is nearly black until it comes back.

namespace noon_light {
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
}  // namespace noon_light

namespace noon_light { static float exposure = 1, last = -1; }
static Idea noon_idea{{
    .name = "noon",
    .about = "Noon",
    .start = [](Game &) { noon_light::last = -1; },
    .camera =
        [](Game &g, View &, Zones &) {
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          const float dt = noon_light::last < 0 ? 0.f : std::clamp(g.you.time - noon_light::last, 0.f, .1f);
          if (noon_light::last < 0) noon_light::exposure = 1;
          noon_light::last = g.you.time;
          const float want = street ? .68f : 1;
          noon_light::exposure += (want - noon_light::exposure) * (1 - std::exp(-dt * .85f));
          g.film.exposure = noon_light::exposure;
        },
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          noon_light::find_steps(g);
          if (g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) g.film.looks.push_back("noon");
          for (const auto &s : noon_light::steps) {
            if (!seen[s.zone] || s.top > 2.2f || std::hypot(s.at.x - v.cam.position.x, s.at.z - v.cam.position.z) > 38) continue;
            const float r = .34f, sun = std::clamp(1 - s.top / 2.2f, 0.f, 1.f);
            noon_light::flat(g, {s.at.x, s.at.y + .17f, s.at.z}, r, {2.6f, 2.5f, 2.25f, .85f * sun, 1});
          }
        },
    .usual = 0,
}};

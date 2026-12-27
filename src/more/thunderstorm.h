#pragma once
// A thunderstorm. Lightning comes in two blinks and throws the railing down the stairs in bars for as long as it
// lasts, and the thunder takes its time arriving after it.

namespace thunderstorm {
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
}  // namespace thunderstorm

namespace thunderstorm {
static float flash(float time) {
  const float cycle = std::fmod(time, 9.f);
  return std::exp(-std::fabs(cycle - 1.f) * 26) + .75f * std::exp(-std::fabs(cycle - 1.22f) * 34) + .35f * std::exp(-std::fabs(cycle - 5.7f) * 20);
}
static int heard = -1;
}
static Idea thunderstorm_idea{{
    .name = "thunderstorm",
    .about = "A thunderstorm",
    .start = [](Game &) { thunderstorm::heard = -1; },
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          thunderstorm::find_steps(g);
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          if (street) {

          const raylib::Vector3 eye = v.cam.position;
          for (int x = -7; x <= 7; x++) for (int z = -7; z <= 7; z++) for (int k = 0; k < 5; k++) {
            const int cx = static_cast<int>(std::floor(eye.x)) + x, cz = static_cast<int>(std::floor(eye.z)) + z;
            const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663 ^ k * 83492791));
            const float fall = std::fmod(Crowd::share(dice, 2) * 4 - g.you.time * (4.2f + Crowd::share(dice, 5) * 2) + 400, 4.f);
            const raylib::Vector3 at{cx + Crowd::share(dice, 1) + fall * .16f, eye.y - 1.3f + fall, cz + Crowd::share(dice, 3)};
            const float far = std::hypot(at.x - eye.x, at.z - eye.z);
            if (far > .6f && far < 8.5f) g.sprites.add(at, .0038f, {.95f, 1.02f, 1.2f, .65f * std::clamp(1.2f - far / 8.5f, 0.f, 1.f), 1}, Sprites::SOFT, 18, .10f);
          }
          }
          const float flash = thunderstorm::flash(g.you.time);
          if (flash > .04f)
            for (const auto &s : thunderstorm::steps) {
              if (!seen[s.zone] || std::hypot(s.at.x - v.cam.position.x, s.at.z - v.cam.position.z) > 38) continue;
              thunderstorm::flat(g, {s.at.x, s.at.y + .17f, s.at.z}, .34f, {.8f, .9f, 1.3f, .75f * flash * std::clamp(1.2f - s.top / 5, .2f, 1.f), 1});
              // Bars of the railing, thrown down the steps.
              if (static_cast<int>(std::floor((s.at.x + s.at.z) * 2)) % 2 == 0)
                thunderstorm::flat(g, {s.at.x, s.at.y + .19f, s.at.z}, .17f, {0, 0, 0, .82f * flash, 0});
            }
          if (street || g.floor->zones[g.floor->zone[g.here()]].starts_with("st_") || g.floor->zones[g.floor->zone[g.here()]].starts_with("out_")) g.film.looks.push_back("thunderstorm");
        },
    .sound =
        [](Game &g, Sounds &s, float) {
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          s.loop("storm_rain", street ? .85f : .16f);
          const int cycle = static_cast<int>(g.you.time / 9);
          if (std::fmod(g.you.time, 9.f) > 2.35f && thunderstorm::heard != cycle) thunderstorm::heard = cycle, s.once("thunder_clap", street ? 1 : .55f, .96f + .08f * Crowd::share(static_cast<uint32_t>(cycle * 977), 0), .42f);
        },
    .usual = 0,
}};

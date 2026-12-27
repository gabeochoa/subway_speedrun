#pragma once
// F4 watches you from the station's own cameras. One camera holds you until you leave its part of the station or
// walk out of its sight, and then the picture cuts to the next one, in black and white, with the time on it.

namespace ceiling_cameras {
static bool on = false;
static float x = 0, z = 0, aim_x = 0, aim_z = 0, last = -1;
static size_t zone = 999;
static int number = 1;

static bool clear(const Game &g, float ax, float az, float bx, float bz) {
  const int steps = std::max(1, static_cast<int>(std::hypot(bx - ax, bz - az) / .4f));
  for (int i = 1; i < steps; i++) {
    const float t = static_cast<float>(i) / steps;
    if (!g.floor->walkable(ax + (bx - ax) * t, az + (bz - az) * t)) return false;
  }
  return true;
}

static void pick(Game &g) {
  zone = g.floor->zone[g.here()];
  float best = 1e9f;
  x = g.you.x, z = g.you.z;
  for (float cx = std::floor((g.you.x - 18) / 2) * 2; cx < g.you.x + 18; cx += 2)
    for (float cz = std::floor((g.you.z - 18) / 2) * 2; cz < g.you.z + 18; cz += 2) {
      const size_t cell = static_cast<size_t>(g.floor->cell(cx, cz));
      const float far = std::hypot(cx - g.you.x, cz - g.you.z);
      if (!g.floor->open[cell] || g.floor->zone[cell] != zone || g.floor->wall[cell] < .45f || far < 4 || far > 16) continue;
      // Cameras hang in a rough grid, so a place on the grid beats a place a metre off it.
      const float grid = std::fabs(std::fmod(cx + 140, 14.f) - 7) + std::fabs(std::fmod(cz + 140, 14.f) - 7);
      const float score = std::fabs(far - 9.5f) * 1.6f + grid * .55f - g.floor->wall[cell];
      if (score < best && clear(g, cx, cz, g.you.x, g.you.z)) best = score, x = cx, z = cz;
    }
  number = 1 + static_cast<int>(Crowd::scramble(static_cast<uint32_t>(std::lround(x * 10) * 73856093 ^ std::lround(z * 10) * 19349663)) % 84);
  aim_x = g.you.x, aim_z = g.you.z;
}
}  // namespace ceiling_cameras

static Idea ceiling_cameras_idea{{
    .name = "ceiling_cameras",
    .about = "Watch from the station cameras, on F4",
    .keys =
        [](Game &) {
          if (graphics::is_key_pressed(raylib::KEY_F4)) ceiling_cameras::on = !ceiling_cameras::on, ceiling_cameras::zone = 999, ceiling_cameras::last = -1;
        },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          using namespace ceiling_cameras;
          if (!on) return;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          if (zone != g.floor->zone[g.here()] || std::hypot(x - g.you.x, z - g.you.z) > 15 || !clear(g, x, z, g.you.x, g.you.z)) pick(g);
          const float follow = 1 - std::exp(-dt * 1.5f);
          aim_x += (g.you.x - aim_x) * follow, aim_z += (g.you.z - aim_z) * follow;
          const Berth::Moved real = g.where();
          const Spot to = g.floor->shift[zone];
          v.cam.position = {x + to.x, g.floor->height(x, z) + 2.62f, z + to.z};
          v.cam.target = {aim_x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up + .8f, aim_z + real.at.z};
          v.cam.up = {0, 1, 0}, v.cam.fovy = 58;
          seen |= g.floor->sees[zone];
          g.view.whole = true;
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (ceiling_cameras::on) g.film.shutter = .15f, g.film.looks.push_back("ceiling_cameras");
        },
    .hud =
        [](Game &g, Hud &h, float w, float height) {
          if (!ceiling_cameras::on) return;
          const int seconds = 19 * 3600 + 3 * 60 + 24 + static_cast<int>(std::max(0.f, g.trip.clock + 6.5f));
          const std::string which = std::format("CAM {:02}   14 ST-UNION SQ", ceiling_cameras::number);
          const std::string when = std::format("12-27  {}:{:02}:{:02}", seconds / 3600, seconds / 60 % 60, seconds % 60);
          h.box(30, height - 76, h.wide(h.plain, which, 34) + 28, 50, {0, 0, 0, 170});
          h.write(h.plain, which, 44, height - 68, 34, Hud::CHALK);
          h.box(w - 58 - h.wide(h.plain, when, 34), height - 76, h.wide(h.plain, when, 34) + 28, 50, {0, 0, 0, 170});
          h.write(h.plain, when, w - 44 - h.wide(h.plain, when, 34), height - 68, 34, Hud::CHALK);
        },
}};

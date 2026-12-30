#pragma once
// Dust in the cone under a lamp. Only there, only a little of it, and only when you have stopped to look: walking
// through a hall you would never notice it, and in the game you do not either.

namespace dust_in_light {
static float settled = 0, last = -1;
}

static Idea dust_in_light_idea{{
    .name = "dust_in_light",
    .about = "Dust floating in the light", .part = true,
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          if (g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) return;
          const float dt = dust_in_light::last < 0 ? 0.f : std::clamp(g.you.time - dust_in_light::last, 0.f, .1f);
          dust_in_light::last = g.you.time;
          const bool still = std::hypot(g.you.vx, g.you.vz) < .18f;
          dust_in_light::settled = std::clamp(dust_in_light::settled + (still ? dt * .7f : -dt * 2.5f), 0.f, 1.f);
          if (dust_in_light::settled <= .02f) return;
          // Lamps hang in a rough grid over the floor you are on, and the dust only lives under them.
          for (float cx = std::floor((g.you.x - 22) / 6) * 6; cx < g.you.x + 22; cx += 6)
            for (float cz = std::floor((g.you.z - 22) / 6) * 6; cz < g.you.z + 22; cz += 6) {
              if (!g.floor->walkable(cx, cz)) continue;
              const size_t cell = static_cast<size_t>(g.floor->cell(cx, cz)), zone = g.floor->zone[cell];
              if (!seen[zone] || g.floor->car[zone] >= 0) continue;
              const Spot to = g.floor->shift[zone];
              const raylib::Vector3 lamp{cx + to.x, g.floor->rise[cell] + 2.58f, cz + to.z};
              if (std::hypot(lamp.x - v.cam.position.x, lamp.z - v.cam.position.z) > 24) continue;
              const auto base = Crowd::scramble(static_cast<uint32_t>(std::lround(cx) * 73856093 ^ std::lround(cz) * 19349663));
              for (int k = 0; k < 14; k++) {
                const auto dice = Crowd::scramble(base + k * 83492791u);
                const float down = Crowd::share(dice, 1) * 2.1f;
                const float cone = .18f + down * .38f, angle = Crowd::share(dice, 2) * 6.283f, out = std::sqrt(Crowd::share(dice, 3)) * cone;
                const float t = g.you.time * (.08f + Crowd::share(dice, 5) * .1f) + Crowd::share(dice, 6) * 20;
                const raylib::Vector3 at{lamp.x + std::cos(angle) * out + std::sin(t) * .07f, lamp.y - down + std::sin(t * .7f + 2) * .05f, lamp.z + std::sin(angle) * out + std::cos(t * .85f) * .07f};
                g.sprites.add(at, .0035f + Crowd::share(dice, 7) * .004f, {5.5f, 5.1f, 4.4f, 1.f * dust_in_light::settled * (1 - down / 2.6f), 1}, Sprites::SOFT);
              }
            }
        },
}};

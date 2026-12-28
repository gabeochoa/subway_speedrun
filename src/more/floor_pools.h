#pragma once
// Real tile is glossy: a pool of light under every tube, and noticeably darker between them. The baked light
// already does some of this, so the pools here are faint and wide, in a grid over the floor you are on.

static Idea floor_pools_idea{{
    .name = "floor_pools",
    .about = "The floor shines under the lamps", .part = true,
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          if (g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) return;
          for (float cx = std::floor((g.you.x - 30) / 6) * 6; cx < g.you.x + 30; cx += 6)
            for (float cz = std::floor((g.you.z - 30) / 6) * 6; cz < g.you.z + 30; cz += 6) {
              if (!g.floor->walkable(cx, cz)) continue;
              const size_t cell = static_cast<size_t>(g.floor->cell(cx, cz)), zone = g.floor->zone[cell];
              if (!seen[zone] || g.floor->car[zone] >= 0 || g.floor->steep[cell]) continue;
              const Spot to = g.floor->shift[zone];
              const raylib::Vector3 at{cx + to.x, g.floor->rise[cell] + .02f, cz + to.z};
              if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 34) continue;
              const float r = 2.6f;
              g.sprites.quad({raylib::Vector3{at.x - r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z + r}, raylib::Vector3{at.x - r, at.y, at.z + r}}, {.30f, .29f, .27f, .05f, 1}, Sprites::SOFT);
            }
        },
}};

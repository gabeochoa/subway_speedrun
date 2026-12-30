#pragma once
// Haze in the long corridors. Short rooms keep their air, but looking down the strip or the corridor east, the
// far end goes pale the way it does when trains have been braking under it all day.

static Idea corridor_haze_idea{{
    .name = "corridor_haze",
    .about = "Haze in the long corridors", .part = true,
    .things =
        [](Game &g, const View &v, const Zones &) {
          const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
          if (zone != "strip" && zone != "north" && zone != "link_e" && zone != "bridge_n") return;
          const raylib::Vector3 eye = v.cam.position;
          const float floor_y = g.floor->height(g.you.x, g.you.z) + g.where().up;
          for (int x = -9; x <= 9; x++)
            for (int z = -9; z <= 9; z++) {
              const int cx = static_cast<int>(std::floor(eye.x / 3.6f)) + x, cz = static_cast<int>(std::floor(eye.z / 3.6f)) + z;
              const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663) + 977);
              const raylib::Vector3 at{(cx + .2f + .6f * Crowd::share(dice, 1)) * 3.6f, floor_y + 1.55f + (Crowd::share(dice, 2) - .5f) * .7f, (cz + .2f + .6f * Crowd::share(dice, 3)) * 3.6f};
              const float distance = std::hypot(at.x - eye.x, at.z - eye.z);
              if (distance < 10 || distance > 40) continue;
              const float fade = std::clamp((distance - 10) / 12, 0.f, 1.f) * std::clamp((40 - distance) / 8, 0.f, 1.f);
              g.sprites.add(at, 2.2f, {.70f, .73f, .77f, .09f * fade, 0}, Sprites::PUFF, .78f, Crowd::share(dice, 4) * PI_F);
            }
        },
}};

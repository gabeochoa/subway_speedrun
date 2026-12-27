#pragma once
// Fog. The other side of the street is gone, the park is a rumor, and the lamps are soft balls hanging where the
// poles ought to be.

static Idea fog_idea{{
    .name = "fog",
    .about = "Fog",
    .things =
        [](Game &g, const View &v, const Zones &) {
          if (!g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) return;
          const raylib::Vector3 eye = v.cam.position;
          for (int x = -8; x <= 8; x++)
            for (int z = -8; z <= 8; z++) {
              const int cx = static_cast<int>(std::floor(eye.x / 3.2f)) + x, cz = static_cast<int>(std::floor(eye.z / 3.2f)) + z;
              const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663) + 733);
              const raylib::Vector3 at{(cx + Crowd::share(dice, 1)) * 3.2f + std::sin(g.you.time * .07f + cx) * .8f, eye.y + (Crowd::share(dice, 2) - .35f) * 3.2f, (cz + Crowd::share(dice, 3)) * 3.2f};
              const float far = std::hypot(at.x - eye.x, at.z - eye.z);
              if (far < 2.5f || far > 30) continue;
              const float fade = std::clamp((far - 2.5f) / 6, 0.f, 1.f);
              g.sprites.add(at, 2.6f, {.66f, .70f, .77f, .30f * fade, 0}, Sprites::PUFF, .75f, Crowd::share(dice, 4) * PI_F + g.you.time * .01f);
            }
          g.film.looks.push_back("fog");
        },
    .usual = 0,
}};

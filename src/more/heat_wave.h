#pragma once
// A heat wave. The air over the platform shimmers and will not clear, the lamps go yellow, and everybody, you
// included, moves like it is too hot to hurry.

static Idea heat_wave_idea{{
    .name = "heat_wave",
    .about = "A heat wave",
    .step = [](Game &g) { g.behind -= Player::STEP * .18f; },
    .things =
        [](Game &g, const View &v, const Zones &) {
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          if (!street) {
            const raylib::Vector3 eye = v.cam.position;
            const float floor_y = g.floor->height(g.you.x, g.you.z) + g.where().up;
            for (int x = -6; x <= 6; x++)
              for (int z = -6; z <= 6; z++) {
                const int cx = static_cast<int>(std::floor(eye.x / 3.4f)) + x, cz = static_cast<int>(std::floor(eye.z / 3.4f)) + z;
                const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663) + 199);
                const raylib::Vector3 at{(cx + Crowd::share(dice, 1)) * 3.4f, floor_y + 1.5f + Crowd::share(dice, 2), (cz + Crowd::share(dice, 3)) * 3.4f};
                const float far = std::hypot(at.x - eye.x, at.z - eye.z);
                if (far < 3 || far > 26) continue;
                g.sprites.add(at, 2.1f, {.76f, .70f, .58f, .13f * std::clamp((far - 3) / 7, 0.f, 1.f), 0}, Sprites::PUFF, .7f, Crowd::share(dice, 4) * PI_F);
              }
          }
          g.film.looks.push_back("heat_wave");
        },
    .usual = 0,
}};

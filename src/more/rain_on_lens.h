#pragma once
// Rain up on the street, and drops on the lens that grow, run down, and start again. Going downstairs somebody
// wipes it with a sleeve, so for a moment there are only streaks.

namespace rain_on_lens {
static float last_outside = -99;
}

static Idea rain_on_lens_idea{{
    .name = "rain_on_lens",
    .about = "Rain on the lens",
    .start = [](Game &) { rain_on_lens::last_outside = -99; },
    .things =
        [](Game &g, const View &v, const Zones &) {
          if (!g.floor->zones[g.floor->zone[g.here()]].starts_with("up_")) {
            if (g.you.time - rain_on_lens::last_outside < 2.2f) g.film.looks.push_back("rain_wiped");
            return;
          }
          rain_on_lens::last_outside = g.you.time;
          const raylib::Vector3 eye = v.cam.position;
          for (int x = -7; x <= 7; x++)
            for (int z = -7; z <= 7; z++)
              for (int k = 0; k < 3; k++) {
                const int cx = static_cast<int>(std::floor(eye.x)) + x, cz = static_cast<int>(std::floor(eye.z)) + z;
                const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663 ^ k * 83492791));
                const float fall = std::fmod(Crowd::share(dice, 2) * 4 - g.you.time * (3.2f + Crowd::share(dice, 5) * 2) + 400, 4.f);
                const raylib::Vector3 at{cx + Crowd::share(dice, 1) + fall * .12f, eye.y - 1.3f + fall, cz + Crowd::share(dice, 3)};
                const float far = std::hypot(at.x - eye.x, at.z - eye.z);
                if (far < .6f || far > 8) continue;
                g.sprites.add(at, .0035f, {.85f, .92f, 1.1f, .55f * std::clamp(1.2f - far / 8, 0.f, 1.f), 1}, Sprites::SOFT, 16, .12f);
              }
          g.film.looks.push_back("rain_on_lens");
        },
    .usual = 0,
}};

#pragma once
// Rain at night. It falls through the lamps, every lamp and sign is drawn a second time upside down under the wet
// pavement, and wet footprints go a few metres into the station before they fade out.

namespace rain_at_night {
struct Lamp { const char *zone; float x, d, r, g, b; };
static constexpr Lamp LAMPS[] = {
    {"up_se", 107.5f, -8.5f, 2.4f, 2.0f, 1.4f}, {"up_se", 112.5f, -13.5f, 2.2f, 1.4f, .8f}, {"up_se", 104.5f, -15.5f, 1.2f, 1.7f, 2.4f},
    {"up_pw", -41.5f, 38.5f, 2.4f, 2.0f, 1.4f}, {"up_pw", -46.5f, 32.5f, 2.3f, 1.2f, .7f},   {"up_lw", -41.f, -18.f, 2.4f, 2.0f, 1.4f},
    {"up_15", 50.f, 72.f, 2.4f, 2.0f, 1.4f},     {"up_pk", 14.f, 70.f, 2.2f, 1.6f, 1.0f},      {"up_sw", -7.f, -17.f, 2.4f, 2.0f, 1.4f},
    {"out_lw", -30.98f, -11.14f, 2.2f, 2.1f, 1.8f}, {"out_se", 96.60f, 11.04f, 2.2f, 2.1f, 1.8f}, {"out_pw", -20.84f, 42.96f, 2.2f, 2.1f, 1.8f},
};
struct Trail { const char *zone; float x, d, to_x, to_d; };
static constexpr Trail TRAILS[] = {
    {"out_lw", -30.5f, -11.5f, -24.5f, -11.8f}, {"out_se", 98.5f, 9.f, 98.9f, 2.5f}, {"out_pw", -21.5f, 43.f, -27.f, 39.f},
    {"out_15", 63.f, 66.f, 67.f, 59.f},         {"main", 90.f, 5.f, 84.f, 7.f},
};
}

static Idea rain_at_night_idea{{
    .name = "rain_at_night",
    .about = "Rain at night",
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          if (street) {
            g.film.looks.push_back("rain_at_night");

          const raylib::Vector3 eye = v.cam.position;
          for (int x = -7; x <= 7; x++) for (int z = -7; z <= 7; z++) for (int k = 0; k < 5; k++) {
            const int cx = static_cast<int>(std::floor(eye.x)) + x, cz = static_cast<int>(std::floor(eye.z)) + z;
            const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663 ^ k * 83492791));
            const float fall = std::fmod(Crowd::share(dice, 2) * 4 - g.you.time * (7.5f + Crowd::share(dice, 5) * 3) + 400, 4.f);
            const raylib::Vector3 at{cx + Crowd::share(dice, 1) + fall * .16f, eye.y - 1.3f + fall, cz + Crowd::share(dice, 3)};
            const float far = std::hypot(at.x - eye.x, at.z - eye.z);
            if (far > .6f && far < 8.5f) g.sprites.add(at, .0016f, {.95f, 1.02f, 1.2f, .50f * std::clamp(1.2f - far / 8.5f, 0.f, 1.f), 1}, Sprites::SOFT, 34, .08f);
          }
          }

          if (street) {
            const raylib::Vector3 eye = v.cam.position;
            const float ground = g.floor->height(g.you.x, g.you.z) + g.where().up + .035f;
            for (int x = -7; x <= 7; x++) for (int z = -7; z <= 7; z++) for (int k = 0; k < 1; k++) {
              const int cx = static_cast<int>(std::floor(eye.x)) + x, cz = static_cast<int>(std::floor(eye.z)) + z;
              const auto dice = Crowd::scramble(static_cast<uint32_t>(cx * 73856093 ^ cz * 19349663 ^ k * 83492791) + 733);
              const float age = std::fmod(g.you.time * (1.4f + Crowd::share(dice, 5)) + Crowd::share(dice, 2) * 7, 1.f);
              const raylib::Vector3 at{cx + Crowd::share(dice, 1), ground, cz + Crowd::share(dice, 3)};
              const float far = std::hypot(at.x - eye.x, at.z - eye.z);
              if (far < .8f || far > 8) continue;
              const float r = .012f + age * .065f;
              for (int seg = 0; seg < 10; seg++) {
                const float a0 = seg * .6283f, a1 = a0 + .6283f;
                auto pt = [&](float a, float q) { return raylib::Vector3{at.x + std::cos(a) * q, at.y, at.z + std::sin(a) * q}; };
                g.sprites.quad({pt(a0, r), pt(a1, r), pt(a1, r + .008f), pt(a0, r + .008f)}, {1.5f, 1.6f, 2.f, .62f * (1 - age) * (1 - age), 1}, Sprites::SQUARE);
              }
            }
          }
          for (const auto &t : rain_at_night::LAMPS) {
            const Game::Place p = g.place(t.zone, t.x, t.d);
            const float dx = v.cam.position.x - p.at.x, dz = v.cam.position.z - p.at.z, far = std::hypot(dx, dz);
            if (!seen[p.zone] || far > 44 || far < .4f) continue;
            const float ux = dx / far, uz = dz / far;
            auto corner = [&](float a, float s) { return raylib::Vector3{p.at.x + ux * a - uz * s, p.at.y + .03f, p.at.z + uz * a + ux * s}; };
            g.sprites.quad({corner(-2.4f, -1.7f), corner(3.4f, -2.2f), corner(3.4f, 2.2f), corner(-2.4f, 1.7f)}, {.008f, .008f, .014f, .68f, 0}, Sprites::SOFT);
          }
          for (const auto &t : rain_at_night::TRAILS) {
            const Game::Place a = g.place(t.zone, t.x, t.d), b = g.place(t.zone, t.to_x, t.to_d);
            if (!seen[a.zone]) continue;
            const float len = std::hypot(b.at.x - a.at.x, b.at.z - a.at.z), ux = (b.at.x - a.at.x) / len, uz = (b.at.z - a.at.z) / len;
            for (int i = 0; i < 16; i++) {
              const float along = i * .42f, side = (i % 2 ? .13f : -.13f) + std::sin(i * 7.3f) * .07f;
              if (along > len) break;
              const raylib::Vector3 at{a.at.x + ux * along - uz * side, a.at.y + .032f, a.at.z + uz * along + ux * side};
              auto corner = [&](float q, float s) { return raylib::Vector3{at.x + ux * q - uz * s, at.y, at.z + uz * q + ux * s}; };
              g.sprites.quad({corner(-.14f, -.055f), corner(.14f, -.055f), corner(.14f, .055f), corner(-.14f, .055f)}, {.01f, .01f, .014f, .72f * (1 - along / len), 0}, Sprites::SOFT);
            }
          }
        },
    .sound =
        [](Game &g, Sounds &s, float) {
          const bool street = g.floor->zones[g.floor->zone[g.here()]].starts_with("up_");
          s.loop("night_rain", street ? .65f : .035f);
        },
    .usual = 0,
}};

#pragma once
// What the game shows when nobody has touched a key: slow flights through the station, one after the other. Every
// route is checked against the floor plan before the camera takes it, so it never flies through a column.
namespace opening_shot {
struct Route { const char *zone; float x, d, to_x, to_d, yaw; };
static constexpr Route ROUTES[] = {
    {"hall", -19.6f, 31.9f, -12.6f, 57.1f, 15}, {"strip", -35.9f, 105.6f, -31.4f, 86.1f, 165},
    {"bway_down", -31.6f, 72.4f, -42.4f, 102.1f, 345}, {"link_e", 20.1f, 51.4f, 36.6f, 42.6f, 105},
    {"l", -21.9f, -1.6f, -58.1f, -1.6f, 270}, {"main", 74.1f, 6.9f, 43.4f, .9f, 255},
    {"gallery_u", 79.4f, 20.1f, 63.1f, 48.4f, 330},
};
}
static Idea opening_shot_idea{{
    .name = "opening_shot",
    .about = "Slow flights when nobody is playing",
    .start = [](Game &g) { g.options.words = false; },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          const float each = 8, k = std::fmod(g.you.time, each) / each;
          const auto &r = opening_shot::ROUTES[static_cast<size_t>(g.you.time / each) % 7];
          const Game::Place a = g.place(r.zone, r.x, r.d), b = g.place(r.zone, r.to_x, r.to_d);
          // The plan gets the last word: if the line is not clear, this flight holds still instead.
          bool clear = true;
          for (int i = 1; i < 40 && clear; i++) {
            const float t = i / 40.f, x = a.at.x + (b.at.x - a.at.x) * t, z = a.at.z + (b.at.z - a.at.z) * t;
            clear = g.floor->walkable(x - a.to.x, z - a.to.z);
          }
          const float eased = clear ? k * k * (3 - 2 * k) : 0;
          const raylib::Vector3 at{a.at.x + (b.at.x - a.at.x) * eased, a.at.y + (b.at.y - a.at.y) * eased + 1.95f + std::sin(k * PI_F) * .35f, a.at.z + (b.at.z - a.at.z) * eased};
          const float yaw = PI_F - (r.yaw + std::sin(k * PI_F * 2) * 9) * DEG2RAD;
          v.cam.position = at;
          v.cam.target = {at.x + std::sin(yaw), at.y - .10f + std::sin(k * PI_F) * .08f, at.z + std::cos(yaw)};
          v.cam.up = {0, 1, 0}, v.cam.fovy = 62;
          seen = g.floor->sees[a.zone];
          g.view.whole = true;
          v.aim();
        },
    .people = [](Game &g, std::vector<CrowdView::Seat> &) { g.view.you.y -= 30; },
    .things = [](Game &g, const View &, const Zones &) { g.film.bend1 = .08f, g.film.zoom = .94f, g.film.shutter = .35f; },
    .usual = 0,
}};

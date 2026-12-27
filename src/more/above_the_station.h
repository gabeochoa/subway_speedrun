#pragma once
// F5 looks down at your part of the station like a map. The ceiling is not removed from the building: the camera
// simply cannot see anything nearer than the lamps, which leaves the floor, the people, and whichever train is in.

namespace above_the_station {
static bool on = false;
static float yaw = 0, last = -1;
}

static Idea above_the_station_idea{{
    .name = "above_the_station",
    .about = "From above, like a map, on F5",
    .keys =
        [](Game &g) {
          if (graphics::is_key_pressed(raylib::KEY_F5)) above_the_station::on = !above_the_station::on, above_the_station::yaw = g.you.yaw, above_the_station::last = -1;
        },
    .camera =
        [](Game &g, View &v, Zones &) {
          using namespace above_the_station;
          if (!on) return;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          yaw += std::remainder(g.you.yaw - yaw, 2 * PI_F) * (1 - std::exp(-dt * 1.1f));
          const Berth::Moved real = g.where();
          const float floor_y = g.floor->height(g.you.x, g.you.z) + real.up, facing = yaw + real.turn;
          const raylib::Vector3 you{g.you.x + real.at.x, floor_y, g.you.z + real.at.z};
          v.cam.position = {you.x - std::sin(facing) * 9, floor_y + 24, you.z - std::cos(facing) * 9};
          v.cam.target = {you.x + std::sin(facing) * 2, floor_y, you.z + std::cos(facing) * 2};
          v.cam.up = {0, 1, 0}, v.cam.fovy = 42;
          g.view.whole = true;
          v.aim();
          // Everything nearer than this is ceiling, ducts, and the tops of the signs.
          v.vp = afterhours::matrix_multiply(afterhours::matrix_look_at(v.cam.position, v.cam.target, v.cam.up), afterhours::matrix_perspective(v.cam.fovy * DEG2RAD, v.aspect, 19.5f, 80));
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (!above_the_station::on) return;
          g.film.bend1 = g.film.bend2 = 0, g.film.zoom = 1, g.film.shutter = 0;
          const Berth::Moved real = g.where();
          const raylib::Vector3 you{g.you.x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up + .04f, g.you.z + real.at.z};
          const float r = .55f;
          g.sprites.quad({{{you.x - r, you.y, you.z - r}, {you.x + r, you.y, you.z - r}, {you.x + r, you.y, you.z + r}, {you.x - r, you.y, you.z + r}}}, {2.2f, 1.7f, .2f, .85f, 1}, Sprites::DISC);  // you are the yellow dot
        },
}};

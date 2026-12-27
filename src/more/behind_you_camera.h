#pragma once
// F3 puts the camera behind you, head and all. It follows a little late, the way somebody filming you would, and
// it comes in close rather than going through a wall.

namespace behind_you {
static bool on = false;
static float yaw = 0, last = -1;
}

static Idea behind_you_camera_idea{{
    .name = "behind_you_camera",
    .about = "See yourself from behind, on F3",
    .start = [](Game &) { behind_you::last = -1; },
    .keys =
        [](Game &g) {
          if (graphics::is_key_pressed(raylib::KEY_F3)) behind_you::on = !behind_you::on, behind_you::yaw = g.you.yaw, behind_you::last = -1;
        },
    .camera =
        [](Game &g, View &v, Zones &) {
          using namespace behind_you;
          if (!on) return;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          yaw += std::remainder(g.you.yaw - yaw, 2 * PI_F) * (1 - std::exp(-dt * 3.4f));
          const Berth::Moved real = g.where();
          float back = 3.0f;
          while (back > .7f && !g.floor->walkable(g.you.x - std::sin(yaw) * back, g.you.z - std::cos(yaw) * back)) back -= .2f;
          const float floor_y = g.floor->height(g.you.x, g.you.z) + real.up;
          const raylib::Vector3 you{g.you.x + real.at.x, floor_y, g.you.z + real.at.z};
          const float facing = yaw + real.turn;
          v.cam.position = {you.x - std::sin(facing) * back, floor_y + 1.55f + back * .22f - g.you.pitch * 1.2f, you.z - std::cos(facing) * back};
          v.cam.target = {you.x + std::sin(facing) * .9f, floor_y + 1.18f + g.you.pitch * 2.0f, you.z + std::cos(facing) * .9f};
          v.cam.up = {0, 1, 0}, v.cam.fovy = 72;
          g.view.whole = true;
          v.aim();
        },
}};

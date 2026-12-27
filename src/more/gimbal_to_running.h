#pragma once
// Who is holding the camera. At one end a gimbal smooths your turns out and keeps the horizon level, at the other
// somebody is running with a phone in one hand and not thinking about the picture at all.

namespace gimbal_to_running {
static Setting amount{"gimbal_to_running_amount", "0 is a gimbal, 1 is somebody running", .5f, 0, 1};
static float yaw = 0, pitch = 0, last = -1;
}  // namespace gimbal_to_running

static Idea gimbal_to_running_idea{{
    .name = "gimbal_to_running",
    .about = "Handheld or steady",
    .start = [](Game &) { gimbal_to_running::last = -1; },
    .camera =
        [](Game &g, View &v, Zones &) {
          using namespace gimbal_to_running;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          if (last < 0 || std::fabs(g.you.time - last) > .5f) yaw = g.you.yaw, pitch = g.you.pitch;
          last = g.you.time;
          const float smooth = std::clamp((.5f - amount) * 2, 0.f, 1.f), follow = 1 - std::exp(-dt * (14 - 10.8f * smooth));
          yaw += std::remainder(g.you.yaw - yaw, 2 * PI_F) * follow, pitch += (g.you.pitch - pitch) * follow;
          const float off_yaw = std::remainder(yaw - g.you.yaw, 2 * PI_F) * smooth, off_pitch = (pitch - g.you.pitch) * smooth;
          const float speed = std::min(1.f, std::hypot(g.you.vx, g.you.vz) / 3);
          const float t = g.you.time, loose = std::clamp((amount - .5f) * 2, 0.f, 1.f), shake = loose * loose * (.25f + speed);
          const float sx = (std::sin(t * 11.3f) + std::sin(t * 23.7f + 2) * .6f + std::sin(g.you.steps * PI_F) * 1.6f) * .010f * shake;
          const float sy = (std::sin(t * 13.1f + 1) + std::sin(t * 29.3f) * .5f + std::fabs(std::sin(g.you.steps * PI_F * .5f)) * 2.2f) * .011f * shake;
          raylib::Vector3 look{v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y, v.cam.target.z - v.cam.position.z};
          const float a = off_yaw + sx, co = std::cos(a), si = std::sin(a);
          look = {look.x * co + look.z * si, look.y + off_pitch + sy, look.z * co - look.x * si};
          v.cam.target = {v.cam.position.x + look.x, v.cam.position.y + look.y, v.cam.position.z + look.z};
          v.cam.up = {v.cam.up.x * (1 - smooth) + sx * 2.2f, 1 - (1 - smooth) * (1 - v.cam.up.y), v.cam.up.z * (1 - smooth)};
          v.cam.position.y += sy * .45f;
          v.aim();
        },
}};

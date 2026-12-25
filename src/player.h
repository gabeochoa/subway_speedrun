#pragma once
#include "crowd.h"
#include "gpu.h"

// You. Either on the keys, or finding your own way when nobody is driving.
struct Player {
  float x = 0, z = 0, vx = 0, vz = 0, yaw = 0, pitch = 0, steps = 0, time = 0;
  int goal = 0;
  bool alone = true;

  static float wobble(float t, float s) { return std::sin(t * 1.3f + s) * .5f + std::sin(t * 2.9f + s * 2.1f) * .3f + std::sin(t * 5.3f + s * 3.7f) * .2f; }

  // Tries a fan of directions and takes the one that costs least: off course, near a wall, or into somebody.
  void find_way(const Crowd &c, float dt) {
    const FloorPlan &f = *c.plan;
    if (std::hypot(f.exits[static_cast<size_t>(goal)].x - x, f.exits[static_cast<size_t>(goal)].z - z) < 6) goal = (goal * 5 + 3) % static_cast<int>(f.exits.size());
    float to = static_cast<float>(f.way[static_cast<size_t>(goal)][static_cast<size_t>(f.cell(x, z))]) / 254.f * 2 * PI_F, best = 1e9f, take = to, pace = 0;
    float now = std::atan2(vx, vz);
    for (int k = -9; k <= 9; k++)
      for (float speed : {2.3f, 1.5f, .7f}) {
        float a = to + static_cast<float>(k) * .16f, hx = std::sin(a) * speed, hz = std::cos(a) * speed;
        float cost = std::fabs(static_cast<float>(k)) * .10f + std::fabs(std::remainder(a - now, 2 * PI_F)) * .28f + (2.3f - speed) * .75f;
        for (float t : {.3f, .7f, 1.2f}) {
          float px = x + hx * t, pz = z + hz * t;
          cost += !f.walkable(px, pz) ? 5.f : std::max(0.f, .55f - f.wall[static_cast<size_t>(f.cell(px, pz))]) * 3;
        }
        for (int i : close) {
          size_t j = static_cast<size_t>(i);
          float dx = c.x[j] - x, dz = c.z[j] - z, wx = hx - c.vx[j], wz = hz - c.vz[j], t = std::clamp((dx * wx + dz * wz) / (wx * wx + wz * wz + .03f), 0.f, 2.6f), miss = std::hypot(dx - wx * t, dz - wz * t);
          if (miss < .72f) cost += (.72f - miss) * 5.5f * (1.f - t / 3.2f);
        }
        if (cost < best) best = cost, take = a, pace = speed;
      }
    float k = std::min(1.f, dt * 5);
    vx += (std::sin(take) * pace - vx) * k, vz += (std::cos(take) * pace - vz) * k;
    float look = std::atan2(vx, vz), turn = std::remainder(look - yaw, 2 * PI_F);
    yaw += turn * std::min(1.f, dt * 2.2f);
  }

  void drive(float forward, float right, bool hurry, float dt) {
    float len = std::max(1.f, std::hypot(forward, right)), speed = hurry ? 3.f : 2.1f, s = std::sin(yaw), c = std::cos(yaw), k = std::min(1.f, dt * 8);
    vx += ((s * forward - c * right) / len * speed - vx) * k, vz += ((c * forward + s * right) / len * speed - vz) * k;
  }

  void move(const Crowd &c, float dt) {
    const FloorPlan &f = *c.plan;
    time += dt;
    float nx = x + vx * dt, nz = z + vz * dt;
    for (int i : close) {
      size_t j = static_cast<size_t>(i);
      float dx = nx - c.x[j], dz = nz - c.z[j], d = std::hypot(dx, dz);
      if (d > .5f || d < 1e-4f) continue;
      nx += dx / d * (.5f - d) * std::min(1.f, dt * 9), nz += dz / d * (.5f - d) * std::min(1.f, dt * 9);
      float into = -(vx * dx + vz * dz) / d;
      if (into > 0) vx += dx / d * into * std::min(1.f, dt * 7), vz += dz / d * into * std::min(1.f, dt * 7);
    }
    if (f.walkable(nx, z)) x = nx; else vx = 0;
    if (f.walkable(x, nz)) z = nz; else vz = 0;
    steps += std::hypot(vx, vz) * dt / 1.55f * 2;
  }

  void notice(const Crowd &c, float reach) {
    close.clear();
    for (int i = 0; i < c.count(); i++)
      if (std::fabs(c.x[static_cast<size_t>(i)] - x) < reach && std::fabs(c.z[static_cast<size_t>(i)] - z) < reach) close.push_back(i);
  }

  View eyes(float aspect) const {
    float st = steps * PI_F, speed = std::min(1.f, std::hypot(vx, vz) / 1.6f), bob = (std::sin(st) * .030f + std::fabs(std::sin(st * .5f)) * .012f) * speed, sway = std::sin(st * .5f) * .026f * speed;
    float across = std::cos(yaw) * vx - std::sin(yaw) * vz;
    float a = yaw + wobble(time, 1) * .026f + std::sin(st * .5f) * .010f * speed, up = pitch + .010f + std::sin(st + .8f) * .013f * speed + wobble(time * .8f, 5) * .012f, roll = std::sin(st * .5f + .4f) * .018f * speed + across * .03f + wobble(time, 9) * .010f;
    View v;
    v.aspect = aspect;
    raylib::Vector3 f{std::sin(a) * std::cos(up), std::sin(up), std::cos(a) * std::cos(up)}, side = afterhours::vector3_normalize({-f.z, 0, f.x});
    v.cam.position = {x + side.x * sway, 1.47f + bob, z + side.z * sway};
    v.cam.target = afterhours::vector3_add(v.cam.position, f);
    v.cam.up = {side.x * std::sin(roll), std::cos(roll), side.z * std::sin(roll)};
    v.cam.fovy = 80;
    v.vp = afterhours::matrix_multiply(afterhours::matrix_look_at(v.cam.position, v.cam.target, v.cam.up), afterhours::matrix_perspective(v.cam.fovy * DEG2RAD, aspect, .07f, 160.f));
    return v;
  }

  std::vector<int> close;
};

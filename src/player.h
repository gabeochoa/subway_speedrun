#pragma once
#include "crowd.h"
#include "gpu.h"

// You. Either on the keys, or finding your own way when nobody is driving.
// Moves in steps of a fixed length, so the same keys on the same seed always give the same run.
struct Player {
  static constexpr float STEP = Crowd::TICK / 4;
  static constexpr float HEIGHT = 1.38f;  // where the camera is held

  float x = 0, z = 0, vx = 0, vz = 0, yaw = 0, pitch = 0, steps = 0, time = 0;
  float last_x = 0, last_z = 0, last_steps = 0;
  float shaken = 0;             // 1 just after a hit, back to 0 over the next few seconds
  float since_hit = 9, hit_side = 0;
  float breath = 1;             // what is left for hurrying
  float stopped = 1;            // arms down: 0 walking, 1 standing
  int hits = 0, goal = 0, want = -1;  // want: which of the trains at that platform
  bool alone = true;
  bool held = false;            // on a moving train, or before the doors open: look, but do not walk
  struct Keys { float forward = 0, right = 0; bool hurry = false, tap = false; } keys;

  // Ticket gates. Tap in the last couple of steps before the bar and you never break stride.
  static constexpr float READER = 1.35f;
  int gate = -1;                // the one you are walking up to
  bool paid = false;
  float refused = 0;            // seconds before the reader will listen again
  enum Sound : uint8_t { BEEP = 1, NO = 2, CLUNK = 4 };
  uint8_t heard = 0;            // what the gates did since anyone last asked

  static float wobble(float t, float s) { return std::sin(t * 1.3f + s) * .5f + std::sin(t * 2.9f + s * 2.1f) * .3f + std::sin(t * 5.3f + s * 3.7f) * .2f; }

  // A hit stops you nearly dead, and you are not quite yourself for a while after.
  float legs() const { return (1 - .8f * std::exp(-since_hit * 2.6f)) * (1 - .16f * shaken); }

  void step(Crowd &c, float between) {
    time += STEP, since_hit += STEP, shaken = std::max(0.f, shaken - STEP / 6);
    last_x = x, last_z = z, last_steps = steps;
    if (held) vx = vz = 0;
    else if (alone) find_way(c);
    else drive(c);
    move(c, between);
    stopped = std::clamp(stopped + (std::hypot(vx, vz) < .5f ? STEP : -STEP) / .25f, 0.f, 1.f);
  }

  void notice(const Crowd &c, float reach) {
    close.clear();
    for (size_t i = 0; i < c.x.size(); i++) {
      auto add = [&](float sx, float sz) {
        if (std::fabs(c.x[i] + sx - x) < reach && std::fabs(c.z[i] + sz - z) < reach) close.push_back({i, sx, sz});
      };
      add(0, 0);
      if (uint8_t k = c.plan->twin[static_cast<size_t>(c.plan->cell(c.x[i], c.z[i]))]) add(c.plan->hops[k].x, c.plan->hops[k].z);
    }
  }

  // Held in one hand in front of the chest and tilted down, the way people film themselves walking.
  // where: from the plan to the real station, plus however far the train has carried us.
  View eyes(float aspect, float between, const FloorPlan &f, Spot where) const {
    float px = last_x + (x - last_x) * between, pz = last_z + (z - last_z) * between, st = (last_steps + (steps - last_steps) * between) * PI_F;
    float speed = std::min(1.f, std::hypot(vx, vz) / 1.6f), loose = 1 + 1.3f * shaken, bob = (std::sin(st) * .032f + std::fabs(std::sin(st * .5f)) * .014f) * speed, sway = std::sin(st * .5f) * .028f * speed;
    float across = std::cos(yaw) * vx - std::sin(yaw) * vz, kick = since_hit < 2 ? std::exp(-since_hit * 4.2f) * std::cos(since_hit * 10) : 0;
    bool tall = aspect < 1;
    float a = yaw + wobble(time, 1) * .026f * loose + std::sin(st * .5f) * .014f * speed + hit_side * kick * .26f;
    float up = pitch - (tall ? .40f : .20f) + std::sin(st + .8f) * .015f * speed + wobble(time * .8f, 5) * .013f * loose - kick * .16f;
    float roll = std::sin(st * .5f + .4f) * .020f * speed + across * .03f + wobble(time, 9) * .010f * loose + hit_side * kick * .24f, ahead = tall ? .13f : .03f;
    View v;
    v.aspect = aspect;
    raylib::Vector3 look{std::sin(a) * std::cos(up), std::sin(up), std::cos(a) * std::cos(up)}, side = afterhours::vector3_normalize({-look.z, 0, look.x});
    v.cam.position = {px + where.x + side.x * sway + std::sin(yaw) * ahead, f.height(px, pz) + HEIGHT + bob - std::fabs(kick) * .05f, pz + side.z * sway + std::cos(yaw) * ahead + where.z};
    v.cam.target = afterhours::vector3_add(v.cam.position, look);
    v.cam.up = {side.x * std::sin(roll), std::cos(roll), side.z * std::sin(roll)};
    v.cam.fovy = tall ? 110 : 86;
    v.vp = afterhours::matrix_multiply(afterhours::matrix_look_at(v.cam.position, v.cam.target, v.cam.up), afterhours::matrix_perspective(v.cam.fovy * DEG2RAD, aspect, .07f, 160.f));
    return v;
  }

private:
  struct Near { size_t who; float x, z; };  // and how far to move them, if they are across an edge from us
  std::vector<Near> close, seen;

  // Someone right behind somebody else is out of sight until it is nearly too late.
  void look_around(const Crowd &c) {
    seen.clear();
    for (const Near &i : close) {
      float ax = c.x[i.who] + i.x - x, az = c.z[i.who] + i.z - z, far = std::hypot(ax, az);
      bool hidden = false;
      for (const Near &j : close) {
        float bx = c.x[j.who] + j.x - x, bz = c.z[j.who] + j.z - z, near = std::hypot(bx, bz);
        hidden |= near < far - .45f && near > .3f && ax * bx + az * bz > 0 && std::fabs(ax * bz - az * bx) < .20f * far;
      }
      if (!hidden) seen.push_back(i);
    }
  }

  // Tries a fan of directions and takes the one that costs least: off course, near a wall, or into somebody.
  void find_way(const Crowd &c) {
    const FloorPlan &f = *c.plan;
    look_around(c);
    const uint8_t edge = f.twin[static_cast<size_t>(f.cell(x, z))];
    size_t here = static_cast<size_t>(f.cell(x, z));
    if (f.trains.empty() && f.left(static_cast<size_t>(goal) * f.tastes, here) < 6) goal = (goal * 5 + 3) % static_cast<int>(f.goals.size());
    if (const int bound = f.goals[static_cast<size_t>(goal)].train; bound >= 0) {
      const float left = f.left(static_cast<size_t>(goal) * f.tastes, here);
      const bool in = !f.shut[static_cast<size_t>(bound)] && (want < 0 || f.showing[static_cast<size_t>(bound)] == want);
      if (left < .6f || (left < 4.5f && !in && f.car[f.zone[here]] < 0)) return void((vx *= .9f, vz *= .9f));
    }
    float to = static_cast<float>(f.way(static_cast<size_t>(goal) * f.tastes, here)) / 254.f * 2 * PI_F, best = 1e9f, take = to, pace = 0;
    float now = std::atan2(vx, vz), snug = 1;
    // Coming up to the ticket gates: pick a lane on the right with nobody in it, and line up with it.
    float least = 1e9f;
    for (const FloorPlan::Gate &g : f.gates) {
      if (std::fabs(g.x - x) > 7) continue;
      float dz = g.z - z, on = std::cos(to) > 0 ? 1.f : -1.f;
      if (std::fabs(dz) > 4 || (dz * on < 0 && std::fabs(dz) > .9f)) continue;
      float busy = 0;
      for (const Near &i : close) busy += std::fabs(c.x[i.who] + i.x - g.x) < .5f && std::fabs(c.z[i.who] + i.z - g.z) < 2.2f;
      float cost = std::fabs(g.x - x) + busy * .8f + (static_cast<float>(f.lane[static_cast<size_t>(f.cell(g.x, g.z))]) * on > 0 ? 4.f : 0.f);
      if (cost < least) least = cost, to = std::atan2(g.x - x, dz + on * 1.1f), snug = std::fabs(dz) < 2 ? .1f : 1.f;
    }
    best = 1e9f, take = to;
    for (int k = -9; k <= 9; k++)
      for (float speed : {2.3f, 1.5f, .7f}) {
        float a = to + static_cast<float>(k) * .16f, hx = std::sin(a) * speed, hz = std::cos(a) * speed;
        float cost = std::fabs(static_cast<float>(k)) * .10f + std::fabs(std::remainder(a - now, 2 * PI_F)) * .28f + (2.3f - speed) * .75f;
        for (float t : {.3f, .7f, 1.2f}) {
          float px = x + hx * t, pz = z + hz * t;
          if (edge && !f.walkable(px, pz)) px += f.hops[edge].x, pz += f.hops[edge].z;  // over the edge ahead
          const size_t there = static_cast<size_t>(f.cell(px, pz));
          cost += !f.walkable(px, pz) ? 5.f : std::max(0.f, .55f - f.wall[there]) * 3 * snug + std::max(0.f, -f.right_side(there, std::sin(to), std::cos(to))) * .25f;
        }
        for (const Near &i : seen) {
          size_t j = i.who;
          float dx = c.x[j] + i.x - x, dz = c.z[j] + i.z - z, wx = hx - c.vx[j], wz = hz - c.vz[j], t = std::clamp((dx * wx + dz * wz) / (wx * wx + wz * wz + .03f), 0.f, 2.6f), miss = std::hypot(dx - wx * t, dz - wz * t);
          if (miss < .72f) cost += (.72f - miss) * 5.5f * (1.f - t / 3.2f);
        }
        if (cost < best) best = cost, take = a, pace = speed;
      }
    float k = std::min(1.f, STEP * 5);
    pace *= legs() * (f.steep[here] ? .72f : 1.f);
    vx += (std::sin(take) * pace - vx) * k, vz += (std::cos(take) * pace - vz) * k;
    if (std::hypot(vx, vz) > .15f) yaw += std::remainder(std::atan2(vx, vz) - yaw, 2 * PI_F) * std::min(1.f, STEP * 2.2f);
  }

  void drive(const Crowd &c) {
    const float climb = c.plan->steep[static_cast<size_t>(c.plan->cell(x, z))] ? (keys.hurry ? .85f : .72f) : 1.f;  // hurrying takes them two at a time
    bool burst = keys.hurry && breath > 0 && (keys.forward != 0 || keys.right != 0);
    breath = std::clamp(breath + (burst ? -STEP / 4 : STEP / 7), burst ? 0.f : -.01f, 1.f);
    if (burst && breath <= 0) breath = -.5f;  // out of puff: no more until it comes back
    float len = std::max(1.f, std::hypot(keys.forward, keys.right)), speed = (burst ? 3.f : 2.1f) * legs() * climb, s = std::sin(yaw), co = std::cos(yaw), k = std::min(1.f, STEP * 8);
    vx += ((s * keys.forward - co * keys.right) / len * speed - vx) * k, vz += ((co * keys.forward + s * keys.right) / len * speed - vz) * k;
  }

  void gates(const FloorPlan &f, float &nz) {
    int near = -1;
    for (size_t i = 0; i < f.gates.size(); i++)
      if (std::fabs(f.gates[i].x - x) < .5f && std::fabs(f.gates[i].z - z) < READER * 2.4f) near = static_cast<int>(i);
    if (near != gate) gate = near, paid = false;
    refused = std::max(0.f, refused - STEP);
    if (gate < 0) return void(keys.tap = false);
    const FloorPlan::Gate &g = f.gates[static_cast<size_t>(gate)];
    float bar = g.z, gap = z - bar, then = nz - bar;
    if (vz * g.out > .2f && !paid) {  // leaving is free
      paid = true;
      if (std::fabs(gap) < .5f) heard |= CLUNK;
    }
    if (alone && std::fabs(gap) < READER * .8f) keys.tap = true;
    if (keys.tap && !paid && refused <= 0) {
      paid = std::fabs(gap) < READER;
      heard |= paid ? BEEP : NO;
      if (!paid) refused = .7f;
    }
    keys.tap = false;
    if (gap * then < 0 || std::fabs(then) < .16f) {
      if (paid) return;
      if (std::fabs(vz) > .8f) heard |= CLUNK;
      nz = z, vz = 0;
    }
    if (paid && std::fabs(gap) > READER && gap * vz > 0) paid = false;
  }

  // Caught in closing doors: out to whichever side is nearer.
  void squeeze_out(const FloorPlan &f, float &nx, float &nz) {
    for (float r = FloorPlan::CELL; r < 1.2f; r += FloorPlan::CELL)
      for (int k = 0; k < 8; k++) {
        float a = static_cast<float>(k) * PI_F / 4, dx = std::sin(a), dz = std::cos(a);
        if (!f.walkable(x + dx * r, z + dz * r)) continue;
        x += dx * 2 * STEP, z += dz * 2 * STEP, nx = x, nz = z;
        return;
      }
  }

  void move(Crowd &c, float between) {
    const FloorPlan &f = *c.plan;
    const Spot carry = f.belts[f.belt[static_cast<size_t>(f.cell(x, z))]];
    float nx = x + (vx + carry.x) * STEP, nz = z + (vz + carry.z) * STEP;
    for (const Near &i : close) {
      size_t j = i.who;
      float dx = nx - i.x - (c.last_x[j] + (c.x[j] - c.last_x[j]) * between), dz = nz - i.z - (c.last_z[j] + (c.z[j] - c.last_z[j]) * between), d = std::hypot(dx, dz);
      if (d > .5f || d < 1e-4f) continue;
      dx /= d, dz /= d;
      float rx = vx - c.vx[j], rz = vz - c.vz[j], fast = std::hypot(rx, rz);
      if (d < .41f && fast > 1.5f && since_hit > .9f && rx * dx + rz * dz < .2f) {
        hits++, since_hit = 0, shaken = 1;
        hit_side = dx * std::cos(yaw) - dz * std::sin(yaw) > 0 ? 1.f : -1.f;
        c.bump(j, -dx * .9f + vx * .2f, -dz * .9f + vz * .2f);
        vx = vx * .2f + dx * .55f, vz = vz * .2f + dz * .55f;
      }
      nx += dx * (.5f - d) * std::min(1.f, STEP * 9), nz += dz * (.5f - d) * std::min(1.f, STEP * 9);
      float into = -(vx * dx + vz * dz);
      if (into > 0) vx += dx * into * std::min(1.f, STEP * 7), vz += dz * into * std::min(1.f, STEP * 7);
    }
    if (!f.gates.empty()) gates(f, nz);
    if (!f.walkable(x, z)) squeeze_out(f, nx, nz);
    if (f.walkable(nx, z)) x = nx; else vx = 0;
    if (f.walkable(x, nz)) z = nz; else vz = 0;
    if (uint8_t k = f.hop[static_cast<size_t>(f.cell(x, z))]) x += f.hops[k].x, z += f.hops[k].z, last_x += f.hops[k].x, last_z += f.hops[k].z;
    steps += std::hypot(vx, vz) * STEP / 1.55f * 2;
  }
};

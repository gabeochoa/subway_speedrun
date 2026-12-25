#pragma once
// Everyone in the station. Each field is its own array, so a step reads only what it needs and every core can take a slice.
// A step looks at the last step and writes the next one, which keeps a seed identical however many cores run it.
#include "floor_plan.h"
#include "workers.h"
#include <numbers>
#include <random>

static constexpr float PI_F = std::numbers::pi_v<float>;

struct PersonKind {
  float walk_time, idle_time, stride;
};

struct Crowd {
  static constexpr float TICK = 1.f / 30.f;
  static constexpr float REACH = 2.f;     // how far ahead people look
  static constexpr float SHOULDERS = .46f;  // closer than this is touching
  static constexpr int STANDING = 1;

  std::vector<float> x, z, vx, vz, yaw, phase;              // now
  std::vector<float> last_x, last_z, last_yaw, last_phase;  // one step ago, to draw between steps
  std::vector<float> pace, luck;
  std::vector<uint8_t> kind, act, goal;
  const FloorPlan *plan = nullptr;
  std::vector<PersonKind> kinds;
  std::mt19937 rng{1};
  float keep_right = .10f;

  struct Body { float x = 0, z = 0, vx = 0, vz = 0; bool here = false; } player;

  int count() const { return static_cast<int>(x.size()); }

  void clear() {
    for (auto *v : {&x, &z, &vx, &vz, &yaw, &phase, &last_x, &last_z, &last_yaw, &last_phase, &pace, &luck}) v->clear();
    for (auto *v : {&kind, &act, &goal}) v->clear();
  }

  float rnd(float a, float b) { return std::uniform_real_distribution<float>(a, b)(rng); }

  void add(int n, float standing) {
    std::vector<int> floor;
    for (size_t i = 0; i < plan->open.size(); i++)
      if (plan->open[i] && plan->wall[i] > .3f && (plan->way.empty() || plan->way[0][i] != FloorPlan::STUCK)) floor.push_back(static_cast<int>(i));
    for (int i = 0; i < n; i++) {
      int c = floor[rng() % floor.size()];
      bool still = rnd(0, 1) < standing;
      if (still)
        for (int t = 0; t < 30 && plan->wall[static_cast<size_t>(c)] > 1.1f; t++) c = floor[rng() % floor.size()];
      float px = plan->x0 + (static_cast<float>(c % plan->w) + rnd(0, 1)) * FloorPlan::CELL, pz = plan->z0 + (static_cast<float>(c / plan->w) + rnd(0, 1)) * FloorPlan::CELL;
      x.push_back(px), z.push_back(pz), vx.push_back(0), vz.push_back(0), yaw.push_back(rnd(-PI_F, PI_F)), phase.push_back(rnd(0, 1));
      pace.push_back(rnd(1.05f, 1.6f)), luck.push_back(rnd(0, 1));
      kind.push_back(static_cast<uint8_t>(rng() % kinds.size())), act.push_back(still ? STANDING : 0), goal.push_back(static_cast<uint8_t>(rng() % plan->exits.size()));
    }
    last_x = x, last_z = z, last_yaw = yaw, last_phase = phase;
  }

  void step(Workers &cores) {
    int n = count();
    sort_into_cells(cores);
    last_x.swap(x), last_z.swap(z), last_yaw.swap(yaw), last_phase.swap(phase);
    cores.each(n, 256, [&](int a, int b) {
      for (int i = a; i < b; i++) move(static_cast<size_t>(i));
    });
    vx.swap(next_vx), vz.swap(next_vz);
    for (int i = 0; i < n; i++) {
      size_t k = static_cast<size_t>(i);
      if (act[k] == STANDING) continue;
      Spot e = plan->exits[goal[k]];
      if (std::hypot(e.x - x[k], e.z - z[k]) < 1.6f) leave(k);
    }
  }

private:
  static constexpr float GRID = 1.f;
  int gw = 0, gh = 0;
  std::vector<int> start, where;
  std::vector<float> sx, sz, svx, svz, next_vx, next_vz;
  std::vector<int> cell_of, seat;
  unsigned steps = 0;

  // Out one way, back in through another, with somewhere new to be.
  void leave(size_t i) {
    size_t from = rng() % plan->exits.size();
    goal[i] = static_cast<uint8_t>((from + 1 + rng() % (plan->exits.size() - 1)) % plan->exits.size());
    Spot e = plan->exits[from];
    for (int t = 0; t < 12; t++) {
      float nx = e.x + rnd(-2.2f, 2.2f), nz = e.z + rnd(-2.2f, 2.2f);
      if (!plan->walkable(nx, nz)) continue;
      x[i] = nx, z[i] = nz;
      if (std::hypot(nx - e.x, nz - e.z) > 1.7f) break;
    }
    last_x[i] = x[i], last_z[i] = z[i], vx[i] = vz[i] = 0;
  }

  void sort_into_cells(Workers &cores) {
    size_t n = x.size();
    gw = static_cast<int>(static_cast<float>(plan->w) * FloorPlan::CELL / GRID) + 5, gh = static_cast<int>(static_cast<float>(plan->h) * FloorPlan::CELL / GRID) + 5;
    start.assign(static_cast<size_t>(gw * gh) + 1, 0);
    for (auto *v : {&sx, &sz, &svx, &svz, &next_vx, &next_vz}) v->resize(n);
    cell_of.resize(n);
    cores.each(static_cast<int>(n), 2048, [&](int a, int b) {
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) {
        int cx = std::clamp(static_cast<int>((x[i] - plan->x0) / GRID) + 2, 2, gw - 3), cz = std::clamp(static_cast<int>((z[i] - plan->z0) / GRID) + 2, 2, gh - 3);
        cell_of[i] = cz * gw + cx;
      }
    });
    for (size_t i = 0; i < n; i++) start[static_cast<size_t>(cell_of[i]) + 1]++;
    for (size_t c = 1; c < start.size(); c++) start[c] += start[c - 1];
    where.assign(start.begin(), start.end() - 1);
    seat.resize(n);
    for (size_t i = 0; i < n; i++) seat[i] = where[static_cast<size_t>(cell_of[i])]++;
    if (steps++ % 60 == 0) sit_together(n);
    cores.each(static_cast<int>(n), 2048, [&](int a, int b) {
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) {
        size_t to = static_cast<size_t>(seat[i]);
        sx[to] = x[i], sz[to] = z[i], svx[to] = vx[i], svz[to] = vz[i];
      }
    });
  }

  // People close together in the station end up close together in memory, so a step reads far less of it.
  void sit_together(size_t n) {
    std::vector<float> f(n);
    for (auto *v : {&x, &z, &vx, &vz, &yaw, &phase, &last_x, &last_z, &last_yaw, &last_phase, &pace, &luck}) {
      for (size_t i = 0; i < n; i++) f[static_cast<size_t>(seat[i])] = (*v)[i];
      v->swap(f);
    }
    std::vector<uint8_t> b(n);
    for (auto *v : {&kind, &act, &goal}) {
      for (size_t i = 0; i < n; i++) b[static_cast<size_t>(seat[i])] = (*v)[i];
      v->swap(b);
    }
    std::vector<int> c(n);
    for (size_t i = 0; i < n; i++) c[static_cast<size_t>(seat[i])] = cell_of[i];
    cell_of.swap(c);
    for (size_t i = 0; i < n; i++) seat[i] = static_cast<int>(i);
  }

  void move(size_t i) {
    float px = last_x[i], pz = last_z[i], ux = vx[i], uz = vz[i];
    const bool still = act[i] == STANDING;
    float wish_x = 0, wish_z = 0;
    int here = plan->cell(px, pz);
    if (!still) {
      uint8_t w = plan->way[goal[i]][static_cast<size_t>(here)];
      float a = static_cast<float>(w) / 254.f * 2 * PI_F;
      if (w != FloorPlan::STUCK) wish_x = std::sin(a) * pace[i], wish_z = std::cos(a) * pace[i];
    }

    // Everyone within reach: step aside for people we would brush past, and never overlap.
    float fx = 0, fz = 0, tx = 0, tz = 0, ahead = 0;
    float hx = wish_x / (pace[i] + 1e-6f), hz = wish_z / (pace[i] + 1e-6f);
    auto look = [&](const float *ox, const float *oz, const float *ovx, const float *ovz, int m) {
      const float bias = keep_right;
      for (int k = 0; k < m; k++) {
        float dx = ox[k] - px, dz = oz[k] - pz, d2 = dx * dx + dz * dz;
        float wx = ux - ovx[k], wz = uz - ovz[k];
        float t = (dx * wx + dz * wz) / (wx * wx + wz * wz + .04f);
        t = t < 0 ? 0.f : t > 2.2f ? 2.2f : t;
        // how far apart we will be at the closest moment, nudged so two people head-on both pick a side
        float qx = dx - wx * t - uz * bias, qz = dz - wz * t + ux * bias, q = std::sqrt(qx * qx + qz * qz) + 1e-4f;
        float in_reach = d2 < REACH * REACH && d2 > 1e-8f ? 1.f : 0.f;
        float side = (q < .78f ? .78f - q : 0.f) * (2.2f - t) * in_reach / q;
        fx -= qx * side, fz -= qz * side;
        float d = std::sqrt(d2) + 1e-4f, touch = (d < SHOULDERS ? SHOULDERS - d : 0.f) * in_reach / d;
        tx -= dx * touch, tz -= dz * touch;
        float front = dx * hx + dz * hz, across = dx * hz - dz * hx;
        ahead += front > .15f && front < 1.0f && across * across < .09f ? (1.0f - front) * in_reach : 0.f;
      }
    };
    int cx = cell_of[i] % gw, cz = cell_of[i] / gw;
    for (int r = cz - 2; r <= cz + 2; r++) {
      int a = start[static_cast<size_t>(r * gw + cx - 2)], b = start[static_cast<size_t>(r * gw + cx + 3)];
      look(&sx[0] + a, &sz[0] + a, &svx[0] + a, &svz[0] + a, b - a);
    }
    if (player.here) look(&player.x, &player.z, &player.vx, &player.vz, 1);

    float nx = 0, nz = 0;
    if (!still) {
      wish_x *= 1 / (1 + ahead * 1.1f), wish_z *= 1 / (1 + ahead * 1.1f);
      float ax = (wish_x - ux) * 3.2f + fx * 3.4f, az = (wish_z - uz) * 3.2f + fz * 3.4f;
      nx = ux + ax * TICK, nz = uz + az * TICK;
      float v = std::sqrt(nx * nx + nz * nz), top = pace[i] * 1.25f;
      if (v > top) nx *= top / v, nz *= top / v;
    }
    float gap = plan->wall[static_cast<size_t>(here)];
    if (gap < .75f) {
      int gx = here % plan->w, gz = here / plan->w;
      float sx_ = plan->wall[static_cast<size_t>(plan->at(gx + 1, gz))] - plan->wall[static_cast<size_t>(plan->at(gx - 1, gz))];
      float sz_ = plan->wall[static_cast<size_t>(plan->at(gx, gz + 1))] - plan->wall[static_cast<size_t>(plan->at(gx, gz - 1))];
      float s = std::sqrt(sx_ * sx_ + sz_ * sz_) + 1e-4f, push = (.75f - gap) * (still ? .4f : 1.6f);
      nx += sx_ / s * push * .5f, nz += sz_ / s * push * .5f;
    }
    float qx = px + nx * TICK + std::clamp(tx, -.08f, .08f) * .5f, qz = pz + nz * TICK + std::clamp(tz, -.08f, .08f) * .5f;
    if (!plan->walkable(qx, qz)) {
      if (plan->walkable(qx, pz)) qz = pz, nz = 0;
      else if (plan->walkable(px, qz)) qx = px, nx = 0;
      else qx = px, qz = pz, nx = nz = 0;
    }
    x[i] = qx, z[i] = qz, next_vx[i] = nx, next_vz[i] = nz;
    const PersonKind &k = kinds[kind[i]];
    if (still) {
      phase[i] = last_phase[i] + TICK / k.idle_time;
      yaw[i] = last_yaw[i];
    } else {
      float went = std::sqrt((qx - px) * (qx - px) + (qz - pz) * (qz - pz));
      phase[i] = last_phase[i] + std::max(went, .004f) / k.stride;
      float want = std::atan2(nx + wish_x * .35f, nz + wish_z * .35f), turn = std::remainder(want - last_yaw[i], 2 * PI_F);
      yaw[i] = last_yaw[i] + turn * std::min(1.f, TICK * 7.f);
    }
    if (phase[i] >= 1) phase[i] -= 1;
  }
};

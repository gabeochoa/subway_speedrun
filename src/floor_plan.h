#pragma once
// Where people can stand in one room, and which way to walk to each way out.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <queue>
#include <vector>

struct Spot { float x, z; };

struct FloorPlan {
  static constexpr float CELL = .25f;
  static constexpr uint8_t STUCK = 255;
  float x0 = 0, z0 = 0;
  int w = 0, h = 0;
  std::vector<uint8_t> open;              // 1 where there is floor
  std::vector<float> wall;                // metres to the nearest wall, up to 2
  std::vector<std::vector<uint8_t>> way;  // one compass grid per exit, 0 to 254 around the circle
  std::vector<Spot> exits;

  FloorPlan(float x_min, float z_min, float x_max, float z_max)
      : x0(x_min), z0(z_min), w(static_cast<int>(std::ceil((x_max - x_min) / CELL))), h(static_cast<int>(std::ceil((z_max - z_min) / CELL))),
        open(static_cast<size_t>(w) * static_cast<size_t>(h), 0) {}

  int at(int cx, int cz) const { return std::clamp(cz, 0, h - 1) * w + std::clamp(cx, 0, w - 1); }
  int cell(float x, float z) const { return at(static_cast<int>((x - x0) / CELL), static_cast<int>((z - z0) / CELL)); }
  bool walkable(float x, float z) const { return x >= x0 && z >= z0 && x < x0 + static_cast<float>(w) * CELL && z < z0 + static_cast<float>(h) * CELL && open[static_cast<size_t>(cell(x, z))]; }

  void fill(float ax, float az, float bx, float bz, uint8_t v) {
    for (int z = std::max(0, static_cast<int>((az - z0) / CELL)); z < std::min(h, static_cast<int>(std::ceil((bz - z0) / CELL))); z++)
      for (int x = std::max(0, static_cast<int>((ax - x0) / CELL)); x < std::min(w, static_cast<int>(std::ceil((bx - x0) / CELL))); x++) open[static_cast<size_t>(z * w + x)] = v;
  }

  // Walks outward from a set of cells, longer on diagonals, and leaves the distance in every open cell.
  std::vector<float> spread(const std::vector<int> &from, bool through_walls) const {
    std::vector<float> d(open.size(), 1e9f);
    using Item = std::pair<float, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<>> q;
    for (int c : from) d[static_cast<size_t>(c)] = 0, q.push({0, c});
    while (!q.empty()) {
      auto [t, c] = q.top();
      q.pop();
      if (t > d[static_cast<size_t>(c)]) continue;
      int cx = c % w, cz = c / w;
      for (int k = 0; k < 8; k++) {
        static constexpr int DX[] = {1, -1, 0, 0, 1, 1, -1, -1}, DZ[] = {0, 0, 1, -1, 1, -1, 1, -1};
        int nx = cx + DX[k], nz = cz + DZ[k];
        if (nx < 0 || nz < 0 || nx >= w || nz >= h) continue;
        size_t n = static_cast<size_t>(nz * w + nx);
        if (!through_walls && (!open[n] || (k > 3 && (!open[static_cast<size_t>(cz * w + nx)] || !open[static_cast<size_t>(nz * w + cx)])))) continue;
        float hug = through_walls ? 0.f : std::max(0.f, .8f - wall[n]) * 1.2f;  // stay off the walls a little
        float s = t + CELL * (k > 3 ? 1.4142f : 1.f) * (1 + hug);
        if (s < d[n]) d[n] = s, q.push({s, static_cast<int>(n)});
      }
    }
    return d;
  }

  void finish() {
    std::vector<int> blocked;
    for (size_t i = 0; i < open.size(); i++)
      if (!open[i]) blocked.push_back(static_cast<int>(i));
    wall.assign(open.size(), 2.f);
    if (!blocked.empty()) wall = spread(blocked, true);
    for (float &v : wall) v = std::min(v, 2.f);
    for (Spot e : exits) {
      std::vector<float> d = spread({cell(e.x, e.z)}, false);
      std::vector<uint8_t> dir(open.size(), STUCK);
      for (int z = 0; z < h; z++)
        for (int x = 0; x < w; x++) {
          size_t i = static_cast<size_t>(z * w + x);
          if (!open[i] || d[i] > 1e8f) continue;
          // slope over two cells, so the compass turns smoothly
          float gx = 0, gz = 0;
          for (int k = -2; k <= 2; k++)
            for (int j = -2; j <= 2; j++) {
              size_t n = static_cast<size_t>(at(x + j, z + k));
              if ((!k && !j) || d[n] > 1e8f) continue;
              float s = (d[i] - d[n]) / static_cast<float>(k * k + j * j);
              gx += s * static_cast<float>(j), gz += s * static_cast<float>(k);
            }
          float a = std::atan2(gx, gz) / 6.2831853f;
          dir[i] = static_cast<uint8_t>(std::lround((a - std::floor(a)) * 254) % 254);
        }
      way.push_back(std::move(dir));
    }
  }
};

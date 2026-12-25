#pragma once
// Where people can stand, how high the floor is there, and which way to walk to everywhere worth going.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <queue>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

struct Spot { float x, z; };

// Somewhere people are headed: a way out to the street, or a place inside a train.
struct Goal {
  std::string name;
  float busy = 1;  // how many people want it, next to the others
  std::vector<Spot> spots;
  int train = -1;
};

struct Berth {  // where a train stops
  std::string name;
  float x = 0, z = 0, side = 1;  // the middle of the car, the back of the last car, and which side the platform is on
  int zone = -1;
  std::vector<Spot> doors;
};

struct FloorPlan {
  static constexpr float CELL = .25f;
  static constexpr uint8_t STUCK = 255;
  static constexpr float STAIRS = .62f;  // how fast people climb, next to walking
  float x0 = 0, z0 = 0;
  int w = 0, h = 0;
  std::vector<uint8_t> open;              // 1 where there is floor
  std::vector<uint8_t> door;              // which train's doorway this is, counting from 1
  std::vector<uint8_t> zone, steep;       // which part of the station, and 1 on stairs
  std::vector<int8_t> lane;               // on stairs and in tunnels: which half this is, +-1 across x or +-2 across z
  std::vector<float> rise;                // height of the floor
  std::vector<float> wall;                // metres to the nearest wall, up to 2
  // One compass grid per goal, 0 to 254 around the circle, and how far it still is, counting stairs as longer.
  // Each goal has a few of them, because people do not agree on the best way. The first is the shortest.
  std::vector<std::vector<uint8_t>> way;
  std::vector<std::vector<float>> far;
  size_t tastes = 1;
  std::vector<Goal> goals;
  std::vector<Berth> trains;
  std::vector<Spot> gates;
  std::vector<std::string> zones;
  std::vector<uint32_t> sees;             // for each zone, the zones that can be seen from it
  std::vector<int8_t> car;                // for each zone, the train it is inside, or -1
  std::array<bool, 8> shut{};             // trains with their doors closed

  FloorPlan(float x_min, float z_min, float x_max, float z_max)
      : x0(std::floor(x_min / CELL) * CELL), z0(std::floor(z_min / CELL) * CELL), w(static_cast<int>(std::ceil((x_max - x0) / CELL))), h(static_cast<int>(std::ceil((z_max - z0) / CELL))),
        open(cells(), 0), door(cells(), 0), zone(cells(), 0), steep(cells(), 0), lane(cells(), 0), rise(cells(), 0), zones{"room"}, sees{1}, car{-1} {}

  size_t cells() const { return static_cast<size_t>(w) * static_cast<size_t>(h); }
  int at(int cx, int cz) const { return std::clamp(cz, 0, h - 1) * w + std::clamp(cx, 0, w - 1); }
  int cell(float x, float z) const { return at(static_cast<int>((x - x0) / CELL), static_cast<int>((z - z0) / CELL)); }
  bool walkable(float x, float z) const {
    if (!(x >= x0 && z >= z0 && x < x0 + static_cast<float>(w) * CELL && z < z0 + static_cast<float>(h) * CELL)) return false;
    size_t c = static_cast<size_t>(cell(x, z));
    return open[c] && !(door[c] && shut[door[c] - 1u]);
  }

  float height(float x, float z) const {
    size_t c = static_cast<size_t>(cell(x, z));
    if (!steep[c]) return rise[c];
    float u = (x - x0) / CELL - .5f, v = (z - z0) / CELL - .5f;
    int i = static_cast<int>(std::floor(u)), j = static_cast<int>(std::floor(v));
    auto r = [&](int a, int b) { return rise[static_cast<size_t>(at(i + a, j + b))]; };
    u -= static_cast<float>(i), v -= static_cast<float>(j);
    return (r(0, 0) * (1 - u) + r(1, 0) * u) * (1 - v) + (r(0, 1) * (1 - u) + r(1, 1) * u) * v;
  }

  // Runs over every cell whose middle is inside a rectangle.
  template <typename Fn> void each(float ax, float az, float bx, float bz, Fn &&fn) {
    for (int z = std::max(0, static_cast<int>(std::ceil((az - z0) / CELL - .5f))); z < h && z0 + (static_cast<float>(z) + .5f) * CELL < bz; z++)
      for (int x = std::max(0, static_cast<int>(std::ceil((ax - x0) / CELL - .5f))); x < w && x0 + (static_cast<float>(x) + .5f) * CELL < bx; x++)
        fn(static_cast<size_t>(z * w + x), x0 + (static_cast<float>(x) + .5f) * CELL, z0 + (static_cast<float>(z) + .5f) * CELL);
  }
  void fill(float ax, float az, float bx, float bz, uint8_t v) {
    float grow = v ? 0.f : .12f;  // a thin wall still has to stop people
    each(ax - grow, az - grow, bx + grow, bz + grow, [&](size_t c, float, float) { open[c] = v; });
  }

  // Walks outward from a set of cells, longer on diagonals and stairs, and leaves the distance in every open cell.
  // People keep right on stairs and in tunnels, so the left half counts as further.
  std::vector<float> spread(const std::vector<int> &from, bool through_walls, const std::vector<float> *dislike = nullptr) const {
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
        // they will walk from n to c, which is the other way from how we are spreading
        int on = lane[n], right = on == 0 ? 0 : std::abs(on) == 1 ? DZ[k] : -DX[k];
        float left = !through_walls && on * right < 0 ? 1.7f : 1.f;
        float s = t + CELL * (k > 3 ? 1.4142f : 1.f) * (1 + hug) * (!through_walls && steep[n] ? 1 / STAIRS : 1.f) * left * (dislike ? (*dislike)[n] : 1.f);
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
    // floor height carries on a little way into the walls, so the edge of a staircase is not a cliff
    std::vector<uint8_t> known = open;
    for (int k = 0; k < 2; k++) {
      std::vector<uint8_t> was = known;
      for (int z = 0; z < h; z++)
        for (int x = 0; x < w; x++) {
          size_t i = static_cast<size_t>(z * w + x);
          for (int n : {at(x + 1, z), at(x - 1, z), at(x, z + 1), at(x, z - 1)})
            if (!known[i] && was[static_cast<size_t>(n)]) rise[i] = rise[static_cast<size_t>(n)], known[i] = 1;
        }
    }
    way.resize(goals.size() * tastes), far.resize(goals.size() * tastes);
    std::vector<std::jthread> each_one;
    for (size_t k = 0; k < way.size(); k++) each_one.emplace_back([this, k] { find_ways(k); });
  }

  // How much more this taste minds each cell than it should: slow drifts across the floor, and favourite gate lanes.
  std::vector<float> dislikes(size_t taste) const {
    auto dice = [&](size_t a, size_t b) {
      uint32_t v = static_cast<uint32_t>(a * 73856093u ^ b * 19349663u ^ taste * 83492791u);
      v ^= v >> 13, v *= 2246822519u, v ^= v >> 16;
      return static_cast<float>(v >> 8) / 16777216.f;
    };
    std::vector<float> d(open.size());
    for (size_t i = 0; i < d.size(); i++) {
      float u = static_cast<float>(i % static_cast<size_t>(w)) / 22, v = static_cast<float>(i / static_cast<size_t>(w)) / 22;
      size_t a = static_cast<size_t>(u), b = static_cast<size_t>(v);
      u -= static_cast<float>(a), v -= static_cast<float>(b);
      d[i] = 1 + .9f * ((dice(a, b) * (1 - u) + dice(a + 1, b) * u) * (1 - v) + (dice(a, b + 1) * (1 - u) + dice(a + 1, b + 1) * u) * v);
      float x = x0 + static_cast<float>(i % static_cast<size_t>(w)) * CELL, z = z0 + static_cast<float>(i / static_cast<size_t>(w)) * CELL;
      for (size_t g = 0; g < gates.size(); g++)
        if (std::fabs(gates[g].x - x) < .5f && std::fabs(gates[g].z - z) < .8f) d[i] += dice(g, 977) * 9;
    }
    return d;
  }

  void find_ways(size_t k) {
    const Goal &g = goals[k / tastes];
    const size_t taste = k % tastes;
    std::vector<int> from;
    for (size_t i = 0; i < g.spots.size(); i++) {
      // Each taste heads for its own part of the train, or everyone would squeeze in at the first door.
      if (taste && g.train >= 0 && i * (tastes - 1) / g.spots.size() != taste - 1) continue;
      from.push_back(cell(g.spots[i].x, g.spots[i].z));
    }
    std::vector<float> mind = taste ? dislikes(taste) : std::vector<float>{}, d = spread(from, false, taste ? &mind : nullptr);
    std::vector<uint8_t> dir(open.size(), STUCK);
    for (int z = 0; z < h; z++)
      for (int x = 0; x < w; x++) {
        size_t i = static_cast<size_t>(z * w + x);
        if (!open[i] || d[i] > 1e8f) continue;
        // slope over two cells, so the compass turns smoothly
        float gx = 0, gz = 0;
        for (int b = -2; b <= 2; b++)
          for (int a = -2; a <= 2; a++) {
            size_t n = static_cast<size_t>(at(x + a, z + b));
            if ((!a && !b) || d[n] > 1e8f) continue;
            float s = (d[i] - d[n]) / static_cast<float>(a * a + b * b);
            gx += s * static_cast<float>(a), gz += s * static_cast<float>(b);
          }
        float a = std::atan2(gx, gz) / 6.2831853f;
        dir[i] = static_cast<uint8_t>(std::lround((a - std::floor(a)) * 254) % 254);
      }
    way[k] = std::move(dir), far[k] = std::move(d);
  }

  // Reads what tools/new_york.py wrote.  The file measures d away from the first platform, which is -z here.
  static FloorPlan read(const std::string &path) {
    std::vector<std::vector<std::string>> lines;
    std::ifstream f(path);
    for (std::string l; std::getline(f, l);) {
      std::istringstream in(l);
      std::vector<std::string> words{std::istream_iterator<std::string>(in), {}};
      if (!words.empty() && words[0][0] != '#') lines.push_back(std::move(words));
    }
    auto num = [](const std::string &s) { return std::stof(s); };
    float ax = 1e9f, az = 1e9f, bx = -1e9f, bz = -1e9f;
    for (auto &l : lines)
      if (l[0] == "floor") ax = std::min(ax, num(l[1])), bz = std::max(bz, -num(l[2])), bx = std::max(bx, num(l[3])), az = std::min(az, -num(l[4]));
    FloorPlan p(ax - 1, az - 1, bx + 1, bz + 1);
    p.zones.clear(), p.sees.clear(), p.car.clear();
    auto zone_of = [&](const std::string &n) { return static_cast<size_t>(std::find(p.zones.begin(), p.zones.end(), n) - p.zones.begin()); };
    for (auto &l : lines)
      if (l[0] == "zone") p.sees.push_back(1u << p.zones.size()), p.zones.push_back(l[1]), p.car.push_back(-1);
    for (auto &l : lines) {
      if (l[0] == "sees") {
        for (size_t i = 2; i < l.size(); i++) p.sees[zone_of(l[1])] |= 1u << zone_of(l[i]), p.sees[zone_of(l[i])] |= 1u << zone_of(l[1]);
      } else if (l[0] == "floor") {
        float x_a = num(l[1]), d_a = num(l[2]), x_b = num(l[3]), d_b = num(l[4]), lo = num(l[5]), hi = num(l[6]);
        bool along_x = l[7] == "x";
        uint8_t zone = static_cast<uint8_t>(zone_of(l[8]));
        p.each(x_a, -d_b, x_b, -d_a, [&](size_t c, float x, float z) {
          float t = along_x ? (x - x_a) / (x_b - x_a) : (-z - d_a) / (d_b - d_a);
          p.open[c] = 1, p.zone[c] = zone, p.rise[c] = lo + (hi - lo) * t, p.steep[c] = hi != lo;
          if (hi != lo) p.lane[c] = along_x ? (z > -(d_a + d_b) / 2 ? 2 : -2) : (x > (x_a + x_b) / 2 ? 1 : -1);
        });
      } else if (l[0] == "train") {
        p.car[zone_of(l[5])] = static_cast<int8_t>(p.trains.size());
        p.trains.push_back({l[1], num(l[2]), -num(l[3]), num(l[4]), static_cast<int>(zone_of(l[5])), {}});
      } else if (l[0] == "lane") {
        float x_a = num(l[1]), d_a = num(l[2]), x_b = num(l[3]), d_b = num(l[4]);
        p.each(x_a, -d_b, x_b, -d_a, [&](size_t c, float x, float z) { p.lane[c] = l[5] == "x" ? (z > -(d_a + d_b) / 2 ? 2 : -2) : (x > (x_a + x_b) / 2 ? 1 : -1); });
      } else if (l[0] == "gate") {
        p.gates.push_back({num(l[1]), -num(l[2])});
      }
    }
    for (auto &l : lines) {
      if (l[0] == "block") p.fill(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), 0);
      if (l[0] != "door") continue;
      size_t t = 0;
      while (p.trains[t].name != l[1]) t++;
      p.trains[t].doors.push_back({(num(l[2]) + num(l[4])) / 2, -(num(l[3]) + num(l[5])) / 2});
      p.each(num(l[2]), -num(l[5]), num(l[4]), -num(l[3]), [&](size_t c, float, float) { p.open[c] = 1, p.door[c] = static_cast<uint8_t>(t + 1), p.zone[c] = static_cast<uint8_t>(p.trains[t].zone); });
    }
    for (auto &l : lines) {
      if (l[0] != "goal") continue;
      Goal g{l[1], num(l[2]), {}, -1};
      if (l[3] == "spot") g.spots.push_back({num(l[4]), -num(l[5])});
      else {
        g.train = p.car[zone_of(l[4])];
        for (auto &s : lines)
          if (s[0] == "seat" && s[1] == l[4]) g.spots.push_back({num(s[2]), -num(s[3])});
      }
      p.goals.push_back(std::move(g));
    }
    p.tastes = 7;
    p.finish();
    return p;
  }
};

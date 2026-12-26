#pragma once
// Where people can stand, how high the floor is there, and which way to walk to everywhere worth going.
//
// Floors sit on top of each other, so the plan is not laid out like the station. Every floor and every staircase is its
// own sheet, set side by side, and each zone knows how far its sheet was moved. Sheets meet along an edge: step over it
// and you hop to the same spot on the other one. People near an edge are also felt on the far side of it, so nobody
// walks through anybody there.
#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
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
using Zones = std::bitset<128>;  // some of the parts of the station

// Somewhere people are headed: a way out to the street, or a place inside a train.
struct Goal {
  std::string name;
  float busy = 1;  // how many people want it, next to the others
  std::vector<Spot> spots;
  int train = -1;
  std::string label;  // what the sign says, for a way out
  Spot front{};       // the top of its stairs, which is as far as you have to go
  int street = -1;    // and the zone past that. People go on until they are out of sight
};

struct Service {  // what a sign says about a train
  std::string letter, color, ring, ink, toward, bound;
  int row = 0;        // its line on the sheet of train signs
};

struct Chair { float x, z, to_x, to_z; };  // and which way you look from it

struct Car {  // one kind of subway car
  std::string name;
  float pitch = 18.75f, half = 1.5f;  // from one car to the next, and half its width
  std::vector<float> doors;           // how far along the car the middle of each is
  std::vector<Chair> chairs;          // x across the car and z along it
};

struct Frame {  // where something stands and which way it is turned, the way the rooms turn things
  float x, z, turn;
  Spot at(float right, float ahead) const {
    const float s = std::sin(turn), c = std::cos(turn);
    return {x + c * right - s * ahead, z - s * right - c * ahead};
  }
};

struct Ride {  // how far a moving train has carried whatever is in it. On a curve that is a turn about a point
  Spot by{0, 0}, about{0, 0};
  float turn = 0;  // clockwise
  Spot at(Spot p) const {
    const float s = std::sin(turn), c = std::cos(turn), dx = p.x - about.x, dz = p.z - about.z;
    return {about.x + dx * c - dz * s + by.x, about.z + dx * s + dz * c + by.z};
  }
};

struct Berth {  // where trains stop
  static constexpr float BETWEEN = .35f, WHEELS = 5.5f;  // two cars, and the middle of one and its wheels
  std::string name, stop;
  float x = 0, z = 0;        // the middle of the track, at the back of the last car
  float turn = 0, bend = 0;  // which way the cars point there, clockwise from uptown, and one over the radius of the curve, positive to the right
  float drives = 1;          // whether it goes the way the cars point, or the other way
  float side = 1;            // which side of the cars the platform is on
  int cars = 4, zone = -1, car = 0;
  std::vector<Spot> doors;
  std::vector<Service> services;
  int shares = -1;           // another kind of train that stops on the same track. They take turns
  uint8_t into = 0;          // the hop from the platform into this one, if it has a sheet of its own
  Spot home{0, 0};           // and what to add to get from there back to the platform's sheet

  // The middle of the track this far along, turned the way it runs there.
  Frame track(float s) const {
    const float h = bend * s;
    const Spot p = Frame{x, z, -turn}.at(bend != 0 ? (1 - std::cos(h)) / bend : 0, bend != 0 ? std::sin(h) / bend : s);
    return {p.x, p.z, -turn - h};
  }
  // The back of a car, when the train is this far past its stop. The wheels are on the track, so on a curve its middle is a little inside.
  Frame car_at(int k, const Car &c, float gone = 0) const {
    const float ln = c.pitch - BETWEEN, s = static_cast<float>(k) * c.pitch + ln / 2 + gone;
    const Frame a = track(s - WHEELS), b = track(s + WHEELS), mid{(a.x + b.x) / 2, (a.z + b.z) / 2, track(s).turn};
    const Spot back = mid.at(0, -ln / 2);
    return {back.x, back.z, mid.turn};
  }
  float how_far(Spot p) const {  // along the track, to the nearest part of it
    const float s = std::sin(turn), c = std::cos(turn), dx = p.x - x, dz = p.z - z, ahead = dx * s - dz * c, right = dx * c + dz * s;
    return bend != 0 ? std::atan2(ahead * bend, 1 - right * bend) / bend : ahead;
  }
  Spot out(Spot p) const {  // which way the platform is from here, straight across
    const float a = track(how_far(p)).turn;
    return {std::cos(a) * side, -std::sin(a) * side};
  }
  Ride ride(float gone) const {
    if (std::fabs(gone) > 400) return {{1e6f, 0}};
    if (bend != 0) return {{0, 0}, Frame{x, z, -turn}.at(1 / bend, 0), bend * gone};
    return {{std::sin(turn) * gone, -std::cos(turn) * gone}};
  }
};

struct Doors {  // how every train's doors are at the moment
  std::array<bool, 16> shut{};
  std::array<float, 16> opened{};    // seconds since they opened
  std::array<int8_t, 16> showing{};  // and which of its services is in, or -1
};

struct FloorPlan {
  static constexpr float CELL = .25f, FINE = .02f;
  static constexpr uint8_t STUCK = 255;
  static constexpr float STAIRS = .62f;  // how fast people climb, next to walking
  static constexpr float LOST = 1300;    // further than anything
  static constexpr size_t LEFTIES = 2;   // of the tastes below, this many keep to the wrong side
  struct Hop { float x, z; int cells; };

  float x0 = 0, z0 = 0;
  int w = 0, h = 0;
  std::vector<uint8_t> open;              // 1 where there is floor
  std::vector<uint8_t> door;              // which train's doorway this is, counting from 1
  std::vector<uint8_t> zone, steep;       // which part of the station, and 1 on stairs
  std::vector<int8_t> lane;               // on stairs and in tunnels: which half this is, +-1 across x or +-2 across z
  std::vector<uint8_t> hop, twin, belt;   // steps over an edge, is felt across an edge, is carried by an escalator
  std::vector<std::array<uint8_t, 2>> onto;  // just past a platform edge: the trains a step leads into, counting from 1, whichever has its doors open
  std::vector<uint8_t> beside;            // close to that edge: one of those trains, because people are felt through open doors
  std::vector<float> rise;                // height of the floor
  std::vector<float> wall;                // metres to the nearest wall, up to 2
  std::vector<int8_t> side_x, side_z;     // where this is between the walls, -127 to 127, going along x and along z
  std::vector<Hop> hops{1};               // hop and twin point in here, 0 is nowhere
  std::vector<Spot> belts{1};             // and belt in here, metres a second
  std::vector<Goal> goals;
  std::vector<Berth> trains;
  std::vector<Car> cars;
  struct Gate {  // the middle of a turnstile's lane
    float x, z;
    Spot out;                             // one step the way that leaves the station
    float past(float px, float pz) const { return (px - x) * out.x + (pz - z) * out.z; }     // how far out somebody is
    float aside(float px, float pz) const { return (px - x) * out.z - (pz - z) * out.x; }    // and how far off the middle of the lane
  };
  std::vector<Gate> gates;
  struct Stool { size_t zone; Chair at; };  // a place to sit on a platform bench
  std::vector<Stool> stools;
  std::vector<std::string> zones;
  std::vector<Zones> sees;                // for each zone, the zones that can be seen from it
  std::vector<int8_t> car;                // for each zone, the train it is inside, or -1
  std::vector<uint8_t> splits;            // for each zone, 1 if there is a choice of ways to go on
  std::vector<Spot> shift;                // for each zone, what to add to get to where it really is
  size_t tastes = 1;                      // ways to each goal, because people do not agree on the best one. 0 is the shortest, the last few keep left

  FloorPlan(float x_min, float z_min, float x_max, float z_max)
      : x0(std::floor(x_min / CELL) * CELL), z0(std::floor(z_min / CELL) * CELL), w(static_cast<int>(std::ceil((x_max - x0) / CELL))), h(static_cast<int>(std::ceil((z_max - z0) / CELL))),
        open(cells(), 0), door(cells(), 0), zone(cells(), 0), steep(cells(), 0), lane(cells(), 0), hop(cells(), 0), twin(cells(), 0), belt(cells(), 0), onto(cells(), {0, 0}), beside(cells(), 0), rise(cells(), 0),
        zones{"room"}, sees{1}, car{-1}, shift{{0, 0}} {}

  size_t cells() const { return static_cast<size_t>(w) * static_cast<size_t>(h); }
  int at(int cx, int cz) const { return std::clamp(cz, 0, h - 1) * w + std::clamp(cx, 0, w - 1); }
  int cell(float x, float z) const { return at(static_cast<int>((x - x0) / CELL), static_cast<int>((z - z0) / CELL)); }
  bool walkable(float x, float z) const {
    if (!(x >= x0 && z >= z0 && x < x0 + static_cast<float>(w) * CELL && z < z0 + static_cast<float>(h) * CELL)) return false;
    return open[static_cast<size_t>(cell(x, z))];
  }
  bool walkable(float x, float z, const Doors &d) const {
    if (!walkable(x, z)) return false;
    const size_t c = static_cast<size_t>(cell(x, z));
    if (onto[c][0]) return leads_into(c, d) > 0;
    return !door[c] || !d.shut[door[c] - 1u];
  }
  // The train a step past the edge of the platform takes you into, counting from 1.
  uint8_t leads_into(size_t c, const Doors &d) const {
    for (uint8_t t : onto[c])
      if (t && !d.shut[t - 1u]) return t;
    return 0;
  }
  // Where stepping here takes you: over the edge of a sheet, or through the doors of a train.
  uint8_t hop_at(size_t c, const Doors &d) const {
    const uint8_t t = leads_into(c, d);
    return t ? trains[t - 1u].into : hop[c];
  }
  // The other sheet people here are felt on. For a train that is only while its doors are open.
  uint8_t twin_at(size_t c, const Doors &d) const {
    if (const int t = car[zone[c]]; t >= 0 && d.shut[static_cast<size_t>(t)]) return 0;
    if (const int t = beside[c] - 1; t >= 0)
      for (int one : {t, trains[static_cast<size_t>(t)].shares})
        if (one >= 0 && !d.shut[static_cast<size_t>(one)]) return trains[static_cast<size_t>(one)].into;
    return twin[c];
  }
  Spot shift_at(float x, float z) const { return shift[zone[static_cast<size_t>(cell(x, z))]]; }

  // Which way to walk, 0 to 254 around the circle, and how far it still is, counting stairs as longer.
  uint8_t way(size_t route, size_t c) const { return slot[c] < 0 ? STUCK : ways[route][static_cast<size_t>(slot[c])]; }
  float left(size_t route, size_t c) const { return slot[c] < 0 ? LOST : static_cast<float>(lefts[route][static_cast<size_t>(slot[c])]) * FINE; }

  // One of the tastes for somebody who keeps to this side. luck is 0 to 1.
  size_t taste(float luck, bool left) const {
    if (tastes <= LEFTIES + 1) return 0;
    const size_t n = left ? LEFTIES : tastes - 1 - LEFTIES;
    return (left ? tastes - LEFTIES : 1) + std::min(n - 1, static_cast<size_t>(luck * static_cast<float>(n)));
  }

  // How far over to the right somebody heading this way is, -1 to 1. People meet left shoulder to left shoulder.
  float right_side(size_t c, float hx, float hz) const { return (static_cast<float>(side_z[c]) * hx - static_cast<float>(side_x[c]) * hz) / 127; }

  // How far it still is, for telling two spots in one cell apart.
  float left_from(size_t route, float x, float z) const {
    const size_t c = static_cast<size_t>(cell(x, z));
    const uint8_t to = way(route, c);
    if (to == STUCK) return LOST;
    const float a = static_cast<float>(to) / 254 * 6.2831853f, mx = x0 + (static_cast<float>(c % static_cast<size_t>(w)) + .5f) * CELL, mz = z0 + (static_cast<float>(c / static_cast<size_t>(w)) + .5f) * CELL;
    return left(route, c) - ((x - mx) * std::sin(a) + (z - mz) * std::cos(a)) * (steep[c] && !belt[c] ? 1 / STAIRS : 1.f);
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
          if (known[i]) continue;
          for (int n : {at(x + 1, z), at(x - 1, z), at(x, z + 1), at(x, z - 1)})
            if (!known[i] && was[static_cast<size_t>(n)]) rise[i] = rise[static_cast<size_t>(n)], known[i] = 1;
        }
    }
    find_sides(), find_splits();
    slot.assign(open.size(), -1);
    int floor = 0;
    for (size_t i = 0; i < open.size(); i++)
      if (open[i]) slot[i] = floor++;
    ways.assign(goals.size() * tastes, {}), lefts.assign(goals.size() * tastes, {});
    std::atomic<size_t> next{0};
    std::vector<std::jthread> helpers;
    for (unsigned k = 0; k < std::max(2u, std::thread::hardware_concurrency()) - 1; k++)
      helpers.emplace_back([&] {
        for (size_t i = next++; i < ways.size(); i = next++) find_ways(i, static_cast<size_t>(floor));
      });
  }

  static FloorPlan read(const std::string &path);

private:
  std::vector<int> slot;                      // open cells, numbered
  std::vector<std::vector<uint8_t>> ways;     // one compass for each open cell, for each goal and taste
  std::vector<std::vector<uint16_t>> lefts;   // and how far it is, in steps of FINE

  // The way splits in every part of the station that leads on to at least two others, besides the one you came from.
  void find_splits() {
    std::vector<Zones> joins(zones.size());
    std::vector<uint8_t> climbs(zones.size(), 0);
    auto join = [&](size_t a, size_t b) { joins[zone[a]].set(zone[b]), joins[zone[b]].set(zone[a]); };
    for (int z = 0; z < h; z++)
      for (int x = 0; x < w; x++) {
        const size_t i = static_cast<size_t>(z * w + x);
        if (!open[i]) continue;
        climbs[zone[i]] |= steep[i];
        for (const size_t n : {static_cast<size_t>(at(x + 1, z)), static_cast<size_t>(at(x, z + 1))})
          if (open[n] && zone[n] != zone[i]) join(i, n);
        const size_t over = i + static_cast<size_t>(hops[hop[i]].cells);
        if (hop[i] && over < open.size() && open[over]) join(i, over);
      }
    splits.assign(zones.size(), 0);
    for (size_t i = 0; i < zones.size(); i++) splits[i] = !climbs[i] && car[i] < 0 && joins[i].count() > 2;
  }

  // Columns and benches are not walls, and the sides of a big hall matter less.
  void find_sides() {
    side_x.assign(open.size(), 0), side_z.assign(open.size(), 0);
    auto sweep = [&](int lines, int length, auto index, std::vector<int8_t> &to) {
      for (int l = 0; l < lines; l++)
        for (int a = 0; a < length; a++) {
          if (!open[index(l, a)]) continue;
          int b = a, gap = 0;
          for (int k = a; k < length && gap <= 3; k++) gap = open[index(l, k)] ? 0 : gap + 1, b = gap ? b : k + 1;
          const float half = static_cast<float>(b - a) / 2, much = std::min(1.f, 6 / (half * CELL));
          for (int k = a; k < b; k++)
            if (const size_t c = index(l, k); !lane[c] && !door[c] && !onto[c][0] && car[zone[c]] < 0) to[c] = static_cast<int8_t>((static_cast<float>(k - a) + .5f - half) / half * much * 127);
          a = b;
        }
    };
    sweep(h, w, [&](int l, int a) { return static_cast<size_t>(l * w + a); }, side_x);
    sweep(w, h, [&](int l, int a) { return static_cast<size_t>(a * w + l); }, side_z);
  }

  // Walks outward from a set of cells, longer on diagonals and stairs, and leaves the distance in every open cell.
  // People keep right on stairs and in tunnels, so the left half counts as further. Nobody walks down an up escalator.
  // Unless they are the kind who keeps left. Nobody gets anywhere through not_through, which is on the same track as their train.
  std::vector<float> spread(const std::vector<int> &from, bool through_walls, const std::vector<float> *dislike = nullptr, bool left = false, int not_through = -1) const {
    const float hand = left ? -1.f : 1.f;
    std::vector<float> d(open.size(), 1e9f);
    using Item = std::pair<float, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<>> q;
    for (int c : from) d[static_cast<size_t>(c)] = 0, q.push({0, c});
    while (!q.empty()) {
      auto [t, c] = q.top();
      q.pop();
      if (t > d[static_cast<size_t>(c)]) continue;
      if (!through_walls) {
        const size_t here = static_cast<size_t>(c);
        auto also = [&](uint8_t k) {  // the same spot on another sheet
          const size_t n = static_cast<size_t>(c + hops[k].cells);
          if (k && n < d.size() && open[n] && t < d[n]) d[n] = t, q.push({t, static_cast<int>(n)});
        };
        also(hop[here]), also(twin[here]);
        for (uint8_t train : onto[here])
          if (train && train - 1 != not_through) also(trains[train - 1u].into);
        if (const int train = beside[here] - 1; train >= 0)
          for (int one : {train, trains[static_cast<size_t>(train)].shares})
            if (one >= 0) also(trains[static_cast<size_t>(one)].into);
      }
      int cx = c % w, cz = c / w;
      for (int k = 0; k < 8; k++) {
        static constexpr int DX[] = {1, -1, 0, 0, 1, 1, -1, -1}, DZ[] = {0, 0, 1, -1, 1, -1, 1, -1};
        int nx = cx + DX[k], nz = cz + DZ[k];
        if (nx < 0 || nz < 0 || nx >= w || nz >= h) continue;
        size_t n = static_cast<size_t>(nz * w + nx);
        float s = t + CELL * (k > 3 ? 1.4142f : 1.f);
        if (!through_walls) {
          if (!open[n] || (k > 3 && (!open[static_cast<size_t>(cz * w + nx)] || !open[static_cast<size_t>(nz * w + cx)]))) continue;
          // they will walk from n to c, which is the other way from how we are spreading
          Spot carry = belts[belt[n]];
          if (carry.x * static_cast<float>(DX[k]) + carry.z * static_cast<float>(DZ[k]) > 0) continue;
          int on = lane[n], right = on == 0 ? 0 : std::abs(on) == 1 ? DZ[k] : -DX[k];
          float hug = 1 + std::max(0.f, .8f - wall[n]) * 1.2f;  // stay off the walls a little
          float wrong = 1;
          if (dislike) wrong += 3 * std::max(0.f, .1f - hand * right_side(n, static_cast<float>(-DX[k]) * (k > 3 ? .7071f : 1.f), static_cast<float>(-DZ[k]) * (k > 3 ? .7071f : 1.f)));
          s = t + (s - t) * hug * (steep[n] && !belt[n] ? 1 / STAIRS : 1.f) * (static_cast<float>(on * right) * hand < 0 ? 1.7f : 1.f) * (dislike ? (*dislike)[n] * wrong : 1.f);
        }
        if (s < d[n]) d[n] = s, q.push({s, static_cast<int>(n)});
      }
    }
    return d;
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
      if (!open[i]) continue;
      float u = static_cast<float>(i % static_cast<size_t>(w)) / 22, v = static_cast<float>(i / static_cast<size_t>(w)) / 22;
      size_t a = static_cast<size_t>(u), b = static_cast<size_t>(v);
      u -= static_cast<float>(a), v -= static_cast<float>(b);
      d[i] = 1 + .9f * ((dice(a, b) * (1 - u) + dice(a + 1, b) * u) * (1 - v) + (dice(a, b + 1) * (1 - u) + dice(a + 1, b + 1) * u) * v);
      float x = x0 + static_cast<float>(i % static_cast<size_t>(w)) * CELL, z = z0 + static_cast<float>(i / static_cast<size_t>(w)) * CELL;
      for (size_t g = 0; g < gates.size(); g++)
        if (std::fabs(gates[g].aside(x, z)) < .5f && std::fabs(gates[g].past(x, z)) < .8f) d[i] += dice(g, 977) * 9;
    }
    return d;
  }

  void find_ways(size_t k, size_t floor) {
    const Goal &g = goals[k / tastes];
    const size_t taste = k % tastes;
    const bool left = taste && taste >= tastes - LEFTIES;
    const size_t parts = left ? LEFTIES : tastes - 1 - LEFTIES, part = left ? taste - (tastes - LEFTIES) : taste - 1;
    std::vector<int> from;
    for (size_t i = 0; i < g.spots.size(); i++) {
      // Each taste heads for its own part of the train, or everyone would squeeze in at the first door.
      if (taste && g.train >= 0 && i * parts / g.spots.size() != part) continue;
      from.push_back(cell(g.spots[i].x, g.spots[i].z));
    }
    std::vector<float> mind = taste ? dislikes(taste) : std::vector<float>{}, d = spread(from, false, taste ? &mind : nullptr, left, g.train < 0 ? -1 : trains[static_cast<size_t>(g.train)].shares);
    std::vector<uint8_t> dir(floor, STUCK);
    std::vector<uint16_t> far(floor, 65535);
    for (int z = 0; z < h; z++)
      for (int x = 0; x < w; x++) {
        size_t i = static_cast<size_t>(z * w + x);
        if (!open[i] || d[i] > LOST) continue;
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
        size_t to = static_cast<size_t>(slot[i]);
        dir[to] = static_cast<uint8_t>(std::lround((a - std::floor(a)) * 254) % 254), far[to] = static_cast<uint16_t>(d[i] / FINE);
      }
    ways[k] = std::move(dir), lefts[k] = std::move(far);
  }
};

// Reads what the station tools write. The file measures d the other way round from z, and is already set out in sheets.
inline FloorPlan FloorPlan::read(const std::string &path) {
  std::vector<std::vector<std::string>> lines;
  std::ifstream f(path);
  for (std::string l; std::getline(f, l);) {
    std::istringstream in(l);
    std::vector<std::string> words{std::istream_iterator<std::string>(in), {}};
    if (!words.empty() && words[0][0] != '#') lines.push_back(std::move(words));
  }
  auto num = [](const std::string &s) { return std::stof(s); };
  auto plain = [](std::string s) { return std::replace(s.begin(), s.end(), '_', ' '), s; };
  float ax = 1e9f, az = 1e9f, bx = -1e9f, bz = -1e9f;
  for (auto &l : lines)
    if (l[0] == "floor") ax = std::min(ax, num(l[1])), bz = std::max(bz, -num(l[2])), bx = std::max(bx, num(l[3])), az = std::min(az, -num(l[4]));
  FloorPlan p(ax - 3, az - 3, bx + 3, bz + 3);
  p.zones.clear(), p.sees.clear(), p.car.clear(), p.shift.clear();
  auto zone_of = [&](const std::string &n) { return static_cast<size_t>(std::find(p.zones.begin(), p.zones.end(), n) - p.zones.begin()); };
  auto train_of = [&](const std::string &n) {
    size_t t = 0;
    while (t < p.trains.size() && p.trains[t].name != n) t++;
    return t;
  };
  auto hop_of = [&](float x, float z) {
    size_t k = 1;
    while (k < p.hops.size() && (p.hops[k].x != x || p.hops[k].z != z)) k++;
    if (k == p.hops.size()) p.hops.push_back({x, z, static_cast<int>(std::lround(z / CELL)) * p.w + static_cast<int>(std::lround(x / CELL))});
    return static_cast<uint8_t>(k);
  };
  for (auto &l : lines)
    if (l[0] == "car") {
      p.cars.push_back({l[1], num(l[2]), num(l[3])});
      for (size_t i = 4; i < l.size(); i++) p.cars.back().doors.push_back(num(l[i]));
    }
  for (auto &l : lines)
    if (l[0] == "chair")
      for (Car &c : p.cars)
        if (c.name == l[1]) c.chairs.push_back({num(l[2]), num(l[3]), num(l[4]), num(l[5])});
  for (auto &l : lines)
    if (l[0] == "zone") p.sees.push_back(Zones{}.set(p.zones.size())), p.zones.push_back(l[1]), p.car.push_back(-1), p.shift.push_back({l.size() > 3 ? num(l[2]) : 0, l.size() > 3 ? -num(l[3]) : 0});
  for (auto &l : lines) {
    auto each = [&](auto fn) { p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), fn); };
    if (l[0] == "sees") {
      for (size_t i = 2; i < l.size(); i++) p.sees[zone_of(l[1])].set(zone_of(l[i])), p.sees[zone_of(l[i])].set(zone_of(l[1]));
    } else if (l[0] == "floor") {
      float x_a = num(l[1]), d_a = num(l[2]), x_b = num(l[3]), d_b = num(l[4]), lo = num(l[5]), hi = num(l[6]);
      bool along_x = l[7] == "x";
      uint8_t zone = static_cast<uint8_t>(zone_of(l[8]));
      each([&](size_t c, float x, float z) {
        float t = along_x ? (x - x_a) / (x_b - x_a) : (-z - d_a) / (d_b - d_a);
        p.open[c] = 1, p.zone[c] = zone, p.rise[c] = lo + (hi - lo) * t, p.steep[c] = hi != lo;
        if (hi != lo) p.lane[c] = along_x ? (z > -(d_a + d_b) / 2 ? 2 : -2) : (x > (x_a + x_b) / 2 ? 1 : -1);
      });
    } else if (l[0] == "lane") {
      float x_mid = (num(l[1]) + num(l[3])) / 2, d_mid = (num(l[2]) + num(l[4])) / 2;
      each([&](size_t c, float x, float z) { p.lane[c] = l[5] == "x" ? (z > -d_mid ? 2 : -2) : (x > x_mid ? 1 : -1); });
    } else if (l[0] == "hop" || l[0] == "twin") {
      uint8_t k = hop_of(num(l[5]), -num(l[6]));
      each([&](size_t c, float, float) { (l[0] == "hop" ? p.hop : p.twin)[c] = k; });
    } else if (l[0] == "belt") {
      p.belts.push_back({num(l[5]), -num(l[6])});
      each([&](size_t c, float, float) { p.belt[c] = static_cast<uint8_t>(p.belts.size() - 1), p.lane[c] = 0; });
    } else if (l[0] == "train") {  // name, back of the last car, the way the cars point, platform side, cars, the way it drives, zone, stop
      Berth b{l[1], plain(l[9]), num(l[2]), -num(l[3]), l[4] == "x" ? 1.5707963f : 0.f};
      b.side = num(l[5]), b.cars = std::stoi(l[6]), b.drives = num(l[7]), b.zone = static_cast<int>(zone_of(l[8]));
      while (b.car + 1 < static_cast<int>(p.cars.size()) && p.cars[static_cast<size_t>(b.car)].name != l[10]) b.car++;
      p.car[static_cast<size_t>(b.zone)] = static_cast<int8_t>(p.trains.size());
      p.trains.push_back(std::move(b));
    } else if (l[0] == "arc") {  // name, one over the radius, and how many degrees to the right the cars already point at the back of the train
      Berth &b = p.trains[train_of(l[1])];
      b.bend = num(l[2]), b.turn += num(l[3]) * .01745329f;
    } else if (l[0] == "service") {
      p.trains[train_of(l[1])].services.push_back({l[2], l[3], l[4], l[5], plain(l[6]), plain(l[7]), std::stoi(l[8])});
    } else if (l[0] == "stool") {
      p.stools.push_back({zone_of(l[1]), {num(l[2]), -num(l[3]), num(l[4]), -num(l[5])}});
    } else if (l[0] == "gate") {
      p.gates.push_back({num(l[1]), -num(l[2]), l.size() > 4 ? Spot{num(l[3]), -num(l[4])} : Spot{0, -num(l[3])}});
    }
  }
  for (auto &l : lines) {
    if (l[0] == "block") p.fill(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), 0);
    if (l[0] == "share") p.trains[train_of(l[1])].shares = static_cast<int>(train_of(l[2])), p.trains[train_of(l[2])].shares = static_cast<int>(train_of(l[1]));
    if (l[0] == "beside") p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), [&](size_t c, float, float) { p.beside[c] = static_cast<uint8_t>(train_of(l[5]) + 1); });
    if (l[0] == "onto") {  // a piece of the platform's sheet past its edge, how far it is to the train's sheet, and which train
      const uint8_t t = static_cast<uint8_t>(train_of(l[7]));
      Berth &b = p.trains[t];
      b.into = hop_of(num(l[5]), -num(l[6])), b.home = {-num(l[5]), num(l[6])};
      const Spot middle{(num(l[1]) + num(l[3])) / 2, -(num(l[2]) + num(l[4])) / 2}, out = b.out({middle.x - b.home.x, middle.z - b.home.z});
      const size_t edge = static_cast<size_t>(p.cell(middle.x + out.x, middle.z + out.z));  // on the platform
      p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), [&](size_t c, float, float) {
        if (!p.open[c]) p.open[c] = 1, p.zone[c] = p.zone[edge], p.rise[c] = p.rise[edge];
        if (p.onto[c][0] != t + 1) p.onto[c][p.onto[c][0] ? 1 : 0] = static_cast<uint8_t>(t + 1);
      });
    }
    if (l[0] != "door") continue;
    size_t t = train_of(l[1]);
    p.trains[t].doors.push_back({(num(l[2]) + num(l[4])) / 2, -(num(l[3]) + num(l[5])) / 2});
    const Spot door = p.trains[t].doors.back(), out = p.trains[t].out(door);
    const float level = p.rise[static_cast<size_t>(p.cell(door.x + out.x * .6f, door.z + out.z * .6f))];  // the platform's
    p.each(num(l[2]), -num(l[5]), num(l[4]), -num(l[3]), [&](size_t c, float, float) { p.open[c] = 1, p.rise[c] = level, p.door[c] = static_cast<uint8_t>(t + 1), p.zone[c] = static_cast<uint8_t>(p.trains[t].zone); });
  }
  for (auto &l : lines) {
    if (l[0] != "goal") continue;
    Goal g{l[1], num(l[2])};
    if (l[3] == "spot") {
      g.front = {num(l[4]), -num(l[5])};
      if (l.size() > 7) g.label = plain(l[6]), g.street = static_cast<int>(zone_of(l[7]));
      for (auto &s : lines)
        if (l.size() > 7 && s[0] == "away" && s[1] == l[7]) g.spots.push_back({num(s[2]), -num(s[3])});
      if (g.spots.empty()) g.spots = {g.front};
    } else {
      g.train = static_cast<int>(train_of(l[4]));
      for (auto &s : lines)
        if (s[0] == "seat" && s[1] == l[4]) g.spots.push_back({num(s[2]), -num(s[3])});
    }
    p.goals.push_back(std::move(g));
  }
  p.tastes = 1 + 8 + LEFTIES;  // the shortest, and about one for each car of a train
  p.finish();
  return p;
}

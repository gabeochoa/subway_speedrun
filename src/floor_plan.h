#pragma once
// Where people can stand, how high the floor is there, and which way to walk to everywhere worth going.
//
// Floors sit on top of each other, so the plan is not laid out like the station. Every floor and every staircase is its
// own sheet, set side by side, and each zone knows how far its sheet was moved. Sheets meet along an edge: step over it
// and you hop to the same spot on the other one. People near an edge are also felt on the far side of it, so nobody
// walks through anybody there.
#include "by_the_seed.h"
#include "loading_times.h"
#include "exact.h"
#include "paths.h"
#include "small.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <bitset>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <format>
#include <fstream>
#include <functional>
#include <iterator>
#include <map>
#include <queue>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

struct Spot { float x, z; };
using Zones = std::bitset<256>;  // some of the parts of the station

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
  int car = -1;       // the kind of car this service runs, when a track has more than one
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
    const float s = exact::sin(turn), c = exact::cos(turn);
    return {x + c * right - s * ahead, z - s * right - c * ahead};
  }
};

struct Stand { Frame at; float y = 0, tilt = 0; };  // and how high, and how fast it climbs going forward

struct Berth {  // where trains stop
  static constexpr float BETWEEN = .35f, WHEELS = 5.5f;  // two cars, and the middle of one and its wheels
  static constexpr float EVERY = 2;
  struct Knot { float x, y, z; };
  std::string name, stop;
  std::vector<Knot> path;    // the middle of the track every few metres. y is how high the platform is beside it
  float before = 0;          // how much of the path comes before the back of the last car
  float drives = 1;          // whether it goes the way the cars point, or the other way
  float side = 1;            // which side of the cars the platform is on
  int cars = 4, zone = -1, car = 0;
  std::vector<Spot> doors;
  std::vector<Service> services;
  int shares = -1;           // another kind of train that stops on the same track. They take turns
  uint8_t into = 0;          // the hop from the platform into this one, if it has a sheet of its own
  Spot home{0, 0};           // and what to add to get from there back to the platform's sheet

  // This far along the track, turned the way it runs there. Past either end of the path it goes straight on.
  Stand track(float s) const {
    const float k = (s + before) / EVERY;
    const size_t last = path.size() - 1, i = static_cast<size_t>(std::clamp(k, 0.f, static_cast<float>(last) - .001f));
    const float t = k - static_cast<float>(i);
    auto way = [&](size_t j) {
      const Knot &a = path[j ? j - 1 : 0], &b = path[std::min(j + 1, last)];
      return exact::atan2(a.x - b.x, a.z - b.z);
    };
    const Knot &a = path[i], &b = path[i + 1];
    const float from = way(i);
    return {{a.x + (b.x - a.x) * t, a.z + (b.z - a.z) * t, from + std::remainder(way(i + 1) - from, 6.2831853f) * std::clamp(t, 0.f, 1.f)}, a.y + (b.y - a.y) * t, (b.y - a.y) / EVERY};
  }
  // The back of a car, when the train is this far past its stop. The wheels are on the track, so on a curve its middle is a little inside.
  Stand car_at(int k, const Car &c, float gone = 0) const {
    const float ln = c.pitch - BETWEEN, s = static_cast<float>(k) * c.pitch + ln / 2 + gone;
    const Stand a = track(s - WHEELS), b = track(s + WHEELS);
    const Frame mid{(a.at.x + b.at.x) / 2, (a.at.z + b.at.z) / 2, exact::atan2(a.at.x - b.at.x, a.at.z - b.at.z)};
    const Spot back = mid.at(0, -ln / 2);
    const float tilt = (b.y - a.y) / (2 * WHEELS);
    return {{back.x, back.z, mid.turn}, (a.y + b.y) / 2 - tilt * ln / 2, tilt};
  }
  float how_far(Spot p) const {  // along the track, to the nearest part of it
    float least = 1e18f, distance = 0;
    for (size_t i = 0; i + 1 < path.size(); i++) {
      const Knot &a = path[i], &b = path[i + 1];
      const float dx = b.x - a.x, dz = b.z - a.z, t = std::clamp(((p.x - a.x) * dx + (p.z - a.z) * dz) / (dx * dx + dz * dz), 0.f, 1.f), ox = p.x - a.x - dx * t, oz = p.z - a.z - dz * t, d = ox * ox + oz * oz;
      if (d < least) least = d, distance = (static_cast<float>(i) + t) * EVERY;
    }
    return distance - before;
  }
  Spot out(Spot p) const {  // which way the platform is from here, straight across
    const float a = track(how_far(p)).at.turn;
    return {exact::cos(a) * side, -exact::sin(a) * side};
  }
  // Where somebody inside is by now, who would be at p if the train were at its stop.
  struct Moved { Spot at; float up = 0, turn = 0; };
  Moved carry(Spot p, float gone) const {
    if (gone == 0) return {p};
    if (std::fabs(gone) > 400) return {{p.x + 1e6f, p.z}};
    const float s = how_far(p);
    const Stand a = track(s), b = track(s + gone);
    const float turn = b.at.turn - a.at.turn, co = exact::cos(turn), si = exact::sin(turn), dx = p.x - a.at.x, dz = p.z - a.at.z;
    return {{b.at.x + co * dx + si * dz, b.at.z - si * dx + co * dz}, b.y - a.y, turn};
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
  std::vector<uint8_t> lane;              // on stairs and at the gates: which half this is, pointing into sides. 0 is neither
  std::vector<uint8_t> slit;              // a gap one cell wide, narrower than anybody's shoulders
  std::vector<uint8_t> hop, twin, belt;   // steps over an edge, is felt across an edge, is carried by an escalator
  std::vector<std::array<uint8_t, 2>> onto;  // just past a platform edge: the trains a step leads into, counting from 1, whichever has its doors open
  std::vector<uint8_t> beside;            // close to that edge: one of those trains, because people are felt through open doors
  std::vector<float> rise;                // height of the floor
  std::vector<float> wall;                // metres to the nearest wall, up to 2
  std::vector<float> edge;                // metres back from the nearest platform edge. 2.6 anywhere else, and under .62 is the yellow strip
  std::vector<int8_t> edge_train;         // which train that edge belongs to, the first of two that share a track, or -1
  std::vector<int8_t> edge_x, edge_z;     // and which way the platform is from there, -127 to 127
  std::vector<uint8_t> belt_file;         // on an escalator or in the four metres before it: which one, counting from 1
  std::vector<float> belt_off, belt_run;  // metres to the right of its middle, and along it from the foot
  std::vector<int8_t> belt_x, belt_z;     // and which way is right when you ride it, -127 to 127
  std::vector<int8_t> side_x, side_z;     // where this is between the walls, -127 to 127, going along x and along z
  std::vector<Hop> hops{1};               // hop and twin point in here, 0 is nowhere
  std::vector<Spot> sides{1};             // from the middle of some stairs towards one side of them
  std::vector<Spot> belts{1};             // and belt in here, metres a second
  std::vector<Goal> goals;
  // hard PEOPLE TIMES EXTRA in the head of the plan: the crowd when nobody asked for a number, and the train
  // leaves at ceil((best * times + extra) / 5) * 5. No people means it is not hard, and the clock is the usual one.
  struct Hard { int people = 0; float times = 1.5f, extra = 8; } hard;
  std::vector<std::pair<size_t, size_t>> trips;  // trip FROM TO lines, by goal. When there are any, they are the only trips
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
  struct Sign { float x, z, fx, fz; };  // a hanging sign, and which way it faces. Reading it is the game
  std::vector<Sign> signs;
  std::vector<std::string> zones;
  std::vector<Zones> sees;                // for each zone, the zones that can be seen from it
  std::vector<int8_t> car;                // for each zone, the train it is inside, or -1
  std::vector<uint8_t> splits;            // for each zone, 1 if there is a choice of ways to go on
  std::vector<int8_t> place;              // for each zone, what people would call it, out of places, or -1
  std::vector<std::string> places;        // letters of trains are in brackets
  std::vector<Spot> shift;                // for each zone, what to add to get to where it really is
  size_t tastes = 1;                      // ways to each goal, because people do not agree on the best one. 0 is the shortest, the last few keep left
  struct InTheWay { std::array<std::string, 4> where; Some some; };  // a round block from a things file, some days or every day
  std::vector<InTheWay> blocks;
  std::vector<uint8_t> clear_floor, blocks_now, belts_now;  // and the belts the ways were found with, because a dead escalator is not a block
  std::vector<float> clear_rise;  // and its heights, before they were carried into any walls a block made  // the floor with no some-day blocks on it, and which of them are on it now

  FloorPlan(float x_min, float z_min, float x_max, float z_max)
      : x0(std::floor(x_min / CELL) * CELL), z0(std::floor(z_min / CELL) * CELL), w(static_cast<int>(std::ceil((x_max - x0) / CELL))), h(static_cast<int>(std::ceil((z_max - z0) / CELL))),
        open(cells(), 0), door(cells(), 0), zone(cells(), 0), steep(cells(), 0), lane(cells(), 0), hop(cells(), 0), twin(cells(), 0), belt(cells(), 0), onto(cells(), {0, 0}), beside(cells(), 0), rise(cells(), 0),
        zones{"room"}, sees{1}, car{-1}, place{-1}, shift{{0, 0}} {}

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
  // A train is only got into or out of through its own open doors. The floor of a car and the floor of a curved
  // platform meet in a cell or two beside a few door sills, because the plan is quarter-metre cells, and a step
  // from one to the other there looks like ordinary floor to everything that only asks where somebody is going.
  bool through_the_doors(float from_x, float from_z, float to_x, float to_z, const Doors &d) const {
    const size_t a = static_cast<size_t>(cell(from_x, from_z)), b = static_cast<size_t>(cell(to_x, to_z));
    const int in = car[zone[a]], on = car[zone[b]];
    if (in == on) return true;
    if (in >= 0 && on >= 0) return false;
    const int t = std::max(in, on);
    return !d.shut[static_cast<size_t>(t)] && (door[a] == t + 1 || door[b] == t + 1);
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
    if (t) return trains[t - 1u].into;
    // The strip inside a shared train's doors leads back to the platform, and only while they are open.
    // Left alone it put people who had stopped in the doorway out onto the tracks after the train had gone.
    if (const int in = car[zone[c]]; in >= 0 && d.shut[static_cast<size_t>(in)]) return 0;
    // An ordinary sheet edge never leads into a train. At the shuttle stair one lands in a car cell,
    // because the sheets meet exactly where the platform ends. The strip inside a shared train's open
    // doors is the way out of it, and the shut check above is what closes that one.
    if (const uint8_t k = hop[c]; k && car[zone[c]] < 0 && car[zone[static_cast<size_t>(static_cast<int>(c) + hops[k].cells)]] >= 0) return 0;
    return hop[c];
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
    return left(route, c) - ((x - mx) * exact::sin(a) + (z - mz) * exact::cos(a)) * (steep[c] && !belt[c] ? 1 / STAIRS : 1.f);
  }

  // Is somebody heading this way on their own right-hand side of the stairs? Above zero if so, and zero where there is no telling.
  float keeps_right(size_t c, float hx, float hz) const { return sides[lane[c]].z * hx - sides[lane[c]].x * hz; }

  // A real way out of here, cell by cell, for somebody the compass has stopped getting anywhere. The compass is
  // worked out once for a station with every door open and nobody in it, so it cannot know that the strip beside
  // a staircase is shut until the next train, that a friend has held somebody at the gates, or that a step has
  // put them in a cell with no way on at all. This searches only the floor that is there now, which fits says,
  // over sheet edges and through open doors, never against an escalator and never across a corner, until it
  // reaches a cell that is plainly further along the route. Going back the way they came and round the other
  // side is usually that way out, and it is the one thing following a compass can never do. The next step is at
  // the back, so following it is popping it. Empty when there is no floor to reach, or nowhere better on it.
  template <typename Fits> std::vector<Spot> way_out(size_t route, float x, float z, const Doors &d, Fits fits) const {
    const int start = cell(x, z);
    const float here = left(route, static_cast<size_t>(start)), enough = here - std::min(6.f, std::max(1.f, here - 1));
    auto middle = [&](int c) { return Spot{x0 + (static_cast<float>(c % w) + .5f) * CELL, z0 + (static_cast<float>(c / w) + .5f) * CELL}; };
    // One slot a cell, kept by the thread and stamped, because a map of twelve thousand cells a search
    // is what the frame was paying for, and hundreds of people a trip ask.
    struct Node { float distance; int from, stamp; };
    static thread_local std::vector<Node> slots;
    static thread_local int stamp = 0;
    if (slots.size() < cells()) slots.assign(cells(), {0, -1, 0});
    const int mine = ++stamp;
    size_t seen_count = 1;
    slots[static_cast<size_t>(start)] = {0, start, mine};
    auto seen = [&](int c) -> Node & { return slots[static_cast<size_t>(c)]; };
    // Aimed by how much route is left, or this would search the whole station in a circle every time
    // somebody stood still for three seconds, and the frame would pay for it.
    auto aim = [&](int c, float distance) { const float l = left(route, static_cast<size_t>(c)); return distance * .15f + (here >= LOST || l >= LOST ? 0.f : std::max(0.f, l - enough)); };  // greedy: a way out, not the best way out
    using Item = std::tuple<float, float, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<>> q;
    q.push({aim(start, 0), 0, start});
    if (here >= LOST || !open[static_cast<size_t>(start)])  // an isolated pocket or a cell that is not floor: the floor within a metre is where it starts
      for (int dz = -4; dz <= 4; dz++)
        for (int dx = -4; dx <= 4; dx++) {
          const int nx = start % w + dx, nz = start / w + dz;
          if ((!dx && !dz) || nx < 0 || nz < 0 || nx >= w || nz >= h) continue;
          const int n = nz * w + nx;
          if (fits(static_cast<size_t>(n), middle(n))) seen(n) = {exact::hypot(static_cast<float>(dx), static_cast<float>(dz)) * CELL, start, mine}, seen_count++, q.push({aim(n, seen(n).distance), seen(n).distance, n});
        }
    int target = -1, best = start;
    while (!q.empty() && seen_count < 3500) {
      const auto [_, distance, c] = q.top();
      q.pop();
      if (distance > seen(c).distance || distance > 20) continue;
      const float left_here = left(route, static_cast<size_t>(c));
      if (left_here < left(route, static_cast<size_t>(best))) best = c;
      if (c != start && (here >= LOST ? left_here < LOST : left_here <= enough)) { target = c; break; }
      auto go = [&](int n, float cost) {
        if (n < 0 || n >= static_cast<int>(cells())) return;
        if (seen(n).stamp == mine && distance + cost >= seen(n).distance) return;
        seen_count += seen(n).stamp != mine, seen(n) = {distance + cost, c, mine}, q.push({aim(n, distance + cost), distance + cost, n});
      };
      if (const uint8_t k = c == start ? 0 : hop_at(static_cast<size_t>(c), d)) {  // stepping here puts you over there, and nowhere else
        go(c + hops[k].cells, 0);
        continue;
      }
      const int cx = c % w, cz = c / w;
      for (int k = 0; k < 8; k++) {
        static constexpr int DX[] = {1, -1, 0, 0, 1, 1, -1, -1}, DZ[] = {0, 0, 1, -1, 1, -1, 1, -1};
        const int nx = cx + DX[k], nz = cz + DZ[k];
        if (nx < 0 || nz < 0 || nx >= w || nz >= h) continue;
        const int n = nz * w + nx;
        if (!fits(static_cast<size_t>(n), middle(n))) continue;
        if (k > 3 && (!fits(static_cast<size_t>(cz * w + nx), middle(cz * w + nx)) || !fits(static_cast<size_t>(nz * w + cx), middle(nz * w + cx)))) continue;
        const Spot carry = belts[belt[static_cast<size_t>(n)]];
        if (carry.x * static_cast<float>(DX[k]) + carry.z * static_cast<float>(DZ[k]) < 0) continue;
        // Down the middle of what room there is, rather than scraping the turnstiles that stopped them.
        go(n, CELL * (k > 3 ? 1.4142f : 1.f) * (steep[static_cast<size_t>(n)] && !belt[static_cast<size_t>(n)] ? 1 / STAIRS : 1.f) * (1 + std::max(0.f, .6f - wall[static_cast<size_t>(n)]) * 1.5f));
      }
    }
    if (target < 0) target = best;
    std::vector<Spot> out;
    for (int c = target; c != start; c = seen(c).from) out.push_back(middle(c));
    return out;
  }

  // The next step of a way out, given where somebody is now, or nothing when it is done. A step over a sheet
  // edge leaves the step before it behind on the other sheet, however near it was, so the one after it counts too.
  static const Spot *next_step(std::vector<Spot> &way, float x, float z) {
    auto close_by = [&](Spot s, float r) { return exact::hypot(s.x - x, s.z - z) < r; };
    while (!way.empty() && (close_by(way.back(), .16f) || (way.size() > 1 && close_by(way[way.size() - 2], .16f)) || (way.size() > 1 && exact::hypot(way.back().x - x, way.back().z - z) > 3 && close_by(way[way.size() - 2], 2)))) way.pop_back();
    return way.empty() ? nullptr : &way.back();
  }

  float height(float x, float z) const {
    size_t c = static_cast<size_t>(cell(x, z));
    float u = (x - x0) / CELL - .5f, v = (z - z0) / CELL - .5f;
    int i = static_cast<int>(std::floor(u)), j = static_cast<int>(std::floor(v));
    auto r = [&](int a, int b) {
      const float there = rise[static_cast<size_t>(at(i + a, j + b))];
      return std::fabs(there - rise[c]) < .45f ? there : rise[c];  // the floor beyond a wall is no business of ours
    };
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

  void put_block(const std::array<std::string, 4> &b) {
    const size_t z = static_cast<size_t>(std::find(zones.begin(), zones.end(), b[0]) - zones.begin());
    if (z >= zones.size()) return;
    const float x = std::stof(b[1]) - shift[z].x, at_z = -std::stof(b[2]) - shift[z].z, r = std::stof(b[3]);
    each(x - r - CELL, at_z - r - CELL, x + r + CELL, at_z + r + CELL, [&](size_t c, float cx, float cz) {
      if (exact::hypot(cx - x, cz - at_z) <= std::max(r, CELL * .71f) && zone[c] == z) open[c] = 0;
    });
  }
  // The blocks that are only there some days, for this seed. The ways are found again only when the floor changes,
  // and each different floor is kept the way the first one was, so a day seen before starts at once.
  // One rule for everything a seed picks. A thing that stands on the floor says so with a block, the
  // musicians and benches and bins that are there every day included. Groups are taken in name order:
  // a chosen group reserves its floor, and a later group that wants any of the same floor, or floor an
  // every-day thing already has, stays away that day instead of standing inside it.
  static bool same_floor(const InTheWay &a, const InTheWay &b) {
    return a.where[0] == b.where[0] &&
           std::hypot(std::stof(a.where[1]) - std::stof(b.where[1]), std::stof(a.where[2]) - std::stof(b.where[2])) < std::stof(a.where[3]) + std::stof(b.where[3]) + .25f;
  }
  std::vector<std::string> chosen(std::string_view seed, unsigned number) const {
    std::vector<Some> groups;
    for (const InTheWay &b : blocks)
      if (!b.some.group.empty() && std::ranges::none_of(groups, [&](const Some &g) { return g.group == b.some.group; })) groups.push_back(b.some);
    std::ranges::sort(groups, {}, &Some::group);
    std::vector<std::string> out;
    std::vector<const InTheWay *> taken;
    for (const InTheWay &b : blocks)
      if (b.some.group.empty()) taken.push_back(&b);
    for (const Some &g : groups) {
      if (!there_today(g, seed, number)) continue;
      bool free = true;
      for (const InTheWay &b : blocks)
        if (b.some.group == g.group)
          for (const InTheWay *t : taken) free &= !same_floor(b, *t);
      if (!free) continue;
      out.push_back(g.group);
      for (const InTheWay &b : blocks)
        if (b.some.group == g.group) taken.push_back(&b);
    }
    return out;
  }
  bool by_the_seed(std::string_view seed, unsigned number, bool routes = true) {
    const std::vector<std::string> groups = chosen(seed, number);
    return seeded([&](const Some &some) { return std::ranges::contains(groups, some.group); }, routes);
  }
  bool worst_day() { return seeded([](const Some &) { return true; }); }  // everything in the way at once, for a test
  bool seeded(const std::function<bool(const Some &)> &there, bool routes = true) {
    std::vector<uint8_t> want;
    for (const InTheWay &b : blocks)
      if (!b.some.group.empty()) want.push_back(there(b.some));
    if (want == blocks_now && belt == belts_now) {
      if (routes && !floor_ready) finish();
      return false;
    }
    const bool same_floor = want == blocks_now;
    blocks_now = want;
    if (!same_floor) open = clear_floor, rise = clear_rise;
    if (!same_floor) {
      size_t k = 0;
      for (const InTheWay &b : blocks)
        if (!b.some.group.empty() && want[k++]) put_block(b.where);
    }
    floor_ready = false;
    if (routes) finish();
    return true;
  }

  // Floor height carries on a little way into the walls, so the edge of a staircase is not a cliff.
  void carry_heights() {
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
  }

  // The floor itself, without any routes over it. The shortest routes are enough to name a
  // trip and put somebody in the right car, and everybody else's tastes can wait in the
  // background while the train is in the tunnel.
  void finish_floor() {
    loading_times::Span timed_all("plan finish floor");
    belts_now = belt;
    std::vector<int> blocked;
    for (size_t i = 0; i < open.size(); i++)
      if (!open[i]) blocked.push_back(static_cast<int>(i));
    wall.assign(open.size(), 2.f);
    { loading_times::Span timed("plan wall spread"); if (!blocked.empty()) wall = spread(blocked, true); }
    for (float &v : wall) v = std::min(v, 2.f);
    carry_heights();
    { loading_times::Span timed("plan slits sides splits leaps edges"); find_slits(), find_sides(), find_splits(), find_leaps(), find_edges(), find_files(); }
    floors.clear();   // a floor that changes with the seed is found again, not laid over the last one
    slot.assign(open.size(), -1);
    for (int i = 0; i < w * h; i++)
      if (open[static_cast<size_t>(i)]) slot[static_cast<size_t>(i)] = static_cast<int>(floors.size()), floors.push_back({i, clear_around(i % w, i / w)});
    const size_t all = goals.size() * tastes;
    ways.assign(all, {}), lefts.assign(all, {}), routes_done.assign(all, 0), route_minds.clear(), routes_found = false;
    loading_times::mark("plan floors listed");
    routes_kept = remember && goals.size() * floors.size() > 100000 ? shelf() : "";
    { loading_times::Span timed("plan recall routes"); route_steps = routes_kept.empty() ? std::vector<std::string>{} : recall(routes_kept); }
    if (route_steps.size() != all) route_steps.assign(all, {});
    floor_ready = true;
  }

  // Routes for the goals, either only the shortest one to each or everything still missing.
  // The work is the same however it is split: a route depends on the floor and its own taste,
  // and the kept file is written only once the whole set is there.
  void find_routes(bool shortest_only = false) {
    if (!floor_ready) finish_floor();
    std::vector<size_t> jobs;
    for (size_t i = 0; i < routes_done.size(); i++)
      if (!routes_done[i] && (!shortest_only || i % tastes == 0)) jobs.push_back(i);
    if (jobs.empty()) return;
    if (std::ranges::any_of(jobs, [&](size_t i) { return i % tastes; }) && (route_minds.size() <= 1 || route_minds[1].empty())) {
      route_minds.assign(tastes, {});
      loading_times::Span timed("plan taste minds");
      share_out(tastes, [&](size_t i, Desk &) { if (i) route_minds[i] = dislikes(i); });
    }
    if (route_minds.empty()) route_minds.assign(tastes, {});
    std::atomic<bool> found{false};
    { loading_times::Span timed("plan routes " + std::to_string(jobs.size())); share_out(jobs.size(), [&](size_t j, Desk &desk) { const size_t i = jobs[j]; if (find_ways(i, route_minds[i % tastes], route_steps[i], desk)) found = true; }); }
    routes_found |= found;
    for (size_t i : jobs) routes_done[i] = 1;
    loading_times::mark(found ? "plan routes found fresh" : "plan routes recalled");
    if (std::ranges::all_of(routes_done, [](char done) { return done; })) {
      loading_times::Span timed("plan keep routes");
      if (!routes_kept.empty() && routes_found) keep(routes_kept, route_steps);
      route_steps.clear(), route_minds.clear();
    }
  }
  bool routes_ready() const { return floor_ready && std::ranges::all_of(routes_done, [](char done) { return done; }); }
  void finish() { finish_floor(), find_routes(); }

  static FloorPlan read(const std::string &path, bool routes = true);
  static inline bool remember = true;  // for a test

private:
  // Finding every way to everywhere is most of the work of starting the game, and it comes out the same every time. So it is
  // done once for each floor plan. All that is kept is where people go next from each cell, a few MB for a station, because how
  // far it is follows from that. FINDER has to go up when spread would find something else, or when pack writes it differently.
  static constexpr uint64_t FINDER = 6;   // 6: floors are no longer laid over the last seed's, so ways kept before are not these ways. The shelf name also covers door cells, because slits depend on them
  static constexpr size_t KEPT = 6;
  std::filesystem::path shelf() const {
    uint64_t h64 = FINDER;
    auto mix = [&](const auto &v) {
      const char *from = reinterpret_cast<const char *>(v.data());
      const size_t n = v.size() * sizeof(v[0]);
      for (size_t i = 0; i < n; i += 8) {
        uint64_t k = 0;
        std::memcpy(&k, from + i, std::min<size_t>(8, n - i));
        h64 = (h64 ^ k) * 0x9E3779B97F4A7C15u, h64 ^= h64 >> 29;
      }
      h64 += n;
    };
    mix(open), mix(door), mix(steep), mix(lane), mix(belt), mix(hop), mix(onto), mix(zone), mix(car), mix(wall), mix(side_x), mix(side_z), mix(hops), mix(sides), mix(belts), mix(gates);
    mix(std::array<double, 5>{x0, z0, static_cast<double>(w), static_cast<double>(h), static_cast<double>(tastes)});
    for (const Goal &g : goals) mix(g.spots), mix(std::array<int, 2>{g.train, 0});
    for (const Berth &b : trains) mix(std::array<int, 2>{b.shares, b.into});
    return paths::cache() / std::format("{:016x}.ways", h64);
  }
  static std::vector<std::string> recall(const std::filesystem::path &from) {
    std::ifstream f(from, std::ios::binary | std::ios::ate);
    const std::streampos whole = f.tellg();
    uint32_t n = 0, size = 0;
    f.seekg(0), f.read(reinterpret_cast<char *>(&n), 4);
    if (!f || whole < 4 || n >= 100000 || static_cast<uint64_t>(whole) < 4ull + 4ull * n) return {};
    std::vector<std::string> steps(n);
    for (std::string &s : steps) {
      if (!f.read(reinterpret_cast<char *>(&size), 4) || size >= 1u << 26 || static_cast<std::streamoff>(size) > whole - f.tellg()) return {};  // a bad length is not a shorter table, it is a file to find again
      s.resize(size);
      if (!f.read(s.data(), static_cast<std::streamsize>(s.size()))) return {};
    }
    if (f.tellg() != whole) return {};
    std::error_code no;
    std::filesystem::last_write_time(from, std::filesystem::file_time_type::clock::now(), no);
    return steps;
  }
  static void keep(const std::filesystem::path &to, const std::vector<std::string> &steps) {
    std::error_code no;
    std::filesystem::create_directories(to.parent_path(), no);
    const std::filesystem::path half = to.string() + std::format(".{}", std::hash<std::thread::id>{}(std::this_thread::get_id()) ^ static_cast<size_t>(std::chrono::steady_clock::now().time_since_epoch().count()));
    {
      std::ofstream f(half, std::ios::binary);
      const auto number = [&](size_t v) { const uint32_t n = static_cast<uint32_t>(v); f.write(reinterpret_cast<const char *>(&n), 4); };
      number(steps.size());
      for (const std::string &s : steps) number(s.size()), f.write(s.data(), static_cast<std::streamsize>(s.size()));
      if (!f.flush()) return void(std::filesystem::remove(half, no));
    }
    std::filesystem::rename(half, to, no);
    std::vector<std::pair<std::filesystem::file_time_type, std::filesystem::path>> all;
    for (const auto &e : std::filesystem::directory_iterator(to.parent_path(), no))
      if (e.path().extension() == ".ways") {
        if (e.file_size(no) > 50'000'000) std::filesystem::remove(e.path(), no);  // from when it kept everything
        else all.emplace_back(e.last_write_time(no), e.path());
      }
    std::ranges::sort(all, std::greater<>{});
    for (size_t i = KEPT; i < all.size(); i++) std::filesystem::remove(all[i].second, no);
  }

  // What one helper works on, set out once for all of its tables. Where there is no floor it stays as it is.
  struct Desk { std::vector<uint8_t> next; std::vector<float> distance; };
  bool floor_ready = false, routes_found = false;
  std::vector<char> routes_done;
  std::vector<std::string> route_steps;
  std::vector<std::vector<float>> route_minds;
  std::filesystem::path routes_kept;
  template <class Job> static void share_out(size_t jobs, Job &&job) {
    std::atomic<size_t> next{0};
    std::vector<std::jthread> helpers;
    for (unsigned k = 0; k < std::max(2u, std::thread::hardware_concurrency()) - 1; k++)
      helpers.emplace_back([&] {
        Desk desk;
        for (size_t i = next++; i < jobs; i = next++) job(i, desk);
      });
  }

  // Goes through the cells in order. Where people go next is nearly always what it is in the cell beside or the one above.
  template <class Bit, class Number> void each_step(std::vector<uint8_t> &next, Bit &&bit, Number &&number) const {
    struct Room { Odds same, above; Odds which[16]; };
    std::vector<Room> rooms(256);
    for (const Floor &f : floors) {
      const int i = f.cell;
      auto close_by = [&](int a, int b) { return f.clear & RIM && (i / w + b < 0 || i % w + a < 0 || i % w + a >= w) ? NOWHERE : next[static_cast<size_t>(i + b * w + a)]; };
      const uint8_t beside = close_by(-1, 0), above = close_by(0, -1), corner = close_by(-1, -1), guess = beside == NOWHERE ? above : beside;
      Room &r = rooms[static_cast<size_t>(guess * 16 + (beside == above) + 2 * (above == corner) + 4 * (above == close_by(1, -1)) + 8 * (beside == corner))];
      uint8_t &n = next[static_cast<size_t>(i)];
      n = bit(r.same, n == guess) ? guess : above != guess && bit(r.above, n == above) ? above : number(r.which, n);
    }
  }
  std::string pack(std::vector<uint8_t> &next) const {
    Packer p;
    each_step(next, [&](Odds &o, bool one) { return p.bit(o, one), one; }, [&](Odds *o, uint8_t n) { return p.number(o, 4, n), n; });
    return p.done();
  }
  bool unpack(const std::string &from, std::vector<uint8_t> &next) const {
    Unpacker p(from);
    each_step(next, [&](Odds &o, bool) { return p.bit(o); }, [&](Odds *o, uint8_t) { return static_cast<uint8_t>(p.number(o, 4)); });
    // Four bits can say more than the finder ever does. A step past NOWHERE means the cache is damaged, not that people have a new way to go.
    return p.whole() && std::ranges::all_of(floors, [&](const Floor &f) { return next[static_cast<size_t>(f.cell)] <= NOWHERE; });
  }

  std::vector<int> slot;                      // open cells, numbered
  std::vector<std::vector<uint8_t>> ways;     // one compass for each open cell, for each goal and taste
  std::vector<std::vector<uint16_t>> lefts;   // and how far it is, in steps of FINE

  struct Leap { int to, from, train; };  // stepping on this cell puts you on that one. Through the doors of a train, or -1
  std::vector<Leap> leaps;                // in order of where they land
  std::vector<uint8_t> lands;             // 1 where one does

  void find_leaps() {
    leaps.clear();
    for (size_t i = 0; i < open.size(); i++) {
      if (!open[i]) continue;
      if (hop[i]) leaps.push_back({static_cast<int>(i) + hops[hop[i]].cells, static_cast<int>(i), -1});
      for (uint8_t t : onto[i])
        if (t) leaps.push_back({static_cast<int>(i) + hops[trains[t - 1u].into].cells, static_cast<int>(i), t - 1});
    }
    std::ranges::sort(leaps, {}, [](const Leap &l) { return std::pair{l.to, l.from}; });
    lands.assign(open.size(), 0);
    for (const Leap &l : leaps) lands[static_cast<size_t>(l.to)] = 1;
  }

  // How far back from each platform edge a cell is, and which way the platform is. The track says where the
  // edge runs, but not quite how far across it is, because a curved platform stands a little further off and
  // two kinds of train on one track stand further off still, so the plan is asked: along the train, the first
  // plain platform floor you meet walking out of the track is the edge, and the middle of those answers is the
  // one for the whole platform. Wall distance cannot say this, because a doorway is a hole in that wall and a
  // column is another wall a metre behind it, and both are exactly where people wait.
  void find_edges() {
    edge.assign(open.size(), 2.6f), edge_train.assign(open.size(), -1), edge_x.assign(open.size(), 0), edge_z.assign(open.size(), 0);
    for (size_t t = 0; t < trains.size(); t++) {
      const Berth &b = trains[t];
      if (b.path.size() < 2 || (b.shares >= 0 && b.shares < static_cast<int>(t))) continue;  // one track, one edge
      const Car &kind = cars[static_cast<size_t>(b.car)];
      const float length = static_cast<float>(b.cars) * kind.pitch;
      auto across = [&](float s, float r) {
        const Stand at = b.track(s);
        const Spot out{exact::cos(at.at.turn) * b.side, -exact::sin(at.at.turn) * b.side};
        return std::pair{Spot{at.at.x + b.home.x + out.x * r, at.at.z + b.home.z + out.z * r}, out};
      };
      std::vector<float> found;
      for (float s = 0; s <= length; s += 2)
        for (float r = kind.half - .25f; r < kind.half + .75f; r += .02f) {
          const Spot at = across(s, r).first;
          if (!walkable(at.x, at.z)) continue;
          const size_t c = static_cast<size_t>(cell(at.x, at.z));
          if (!door[c] && !onto[c][0] && car[zone[c]] < 0) { found.push_back(r); break; }
        }
      if (found.empty()) continue;
      std::ranges::sort(found);
      const float lip = found[found.size() / 2];
      for (float s = -15; s <= length + 15; s += .1f)
        for (float r = lip - .6f; r <= lip + 2.4f; r += .1f) {
          const auto [at, out] = across(s, r);
          if (!(at.x >= x0 && at.z >= z0 && at.x < x0 + static_cast<float>(w) * CELL && at.z < z0 + static_cast<float>(h) * CELL)) continue;
          const size_t c = static_cast<size_t>(cell(at.x, at.z));
          if (!open[c]) continue;
          // Measured to the middle of the cell, so two samples in one cell agree about it.
          const float cx = x0 + (static_cast<float>(c % static_cast<size_t>(w)) + .5f) * CELL, cz = z0 + (static_cast<float>(c / static_cast<size_t>(w)) + .5f) * CELL;
          const float back = r - lip + (cx - at.x) * out.x + (cz - at.z) * out.z;
          if (back >= edge[c]) continue;
          edge[c] = back, edge_train[c] = static_cast<int8_t>(t);
          edge_x[c] = static_cast<int8_t>(out.x * 127), edge_z[c] = static_cast<int8_t>(out.z * 127);
        }
    }
  }

  // Where the files for an escalator run, on it and for four metres before the comb, over the sheet
  // edge at its foot. The compass knows the way to a car, not which side of the steps to stand on, and
  // at Union Sq it arrives a third of a metre to the left of the middle. Asking a rider to slide over
  // after that is too late. The track of the belt gives the line, the middle of its cells across gives
  // the middle of the steps, and walking back from the foot says who is lining up for it.
  void find_files() {
    belt_file.assign(open.size(), 0), belt_off.assign(open.size(), 0), belt_run.assign(open.size(), 0), belt_x.assign(open.size(), 0), belt_z.assign(open.size(), 0);
    std::unordered_map<size_t, std::vector<size_t>> into;
    for (size_t i = 0; i < open.size(); i++)
      if (hop[i]) into[static_cast<size_t>(static_cast<int>(i) + hops[hop[i]].cells)].push_back(i);
    auto middle = [&](size_t c) { return Spot{x0 + (static_cast<float>(c % static_cast<size_t>(w)) + .5f) * CELL, z0 + (static_cast<float>(c / static_cast<size_t>(w)) + .5f) * CELL}; };
    uint8_t file = 0;
    for (size_t start = 0; start < open.size(); start++) {
      if (!belt[start] || belt_file[start]) continue;
      file++;
      const Spot carry = belts[belt[start]], along = [&] { const float l = exact::hypot(carry.x, carry.z); return Spot{carry.x / l, carry.z / l}; }(), right{-along.z, along.x};
      std::vector<size_t> steps;
      std::queue<size_t> q;
      q.push(start), belt_file[start] = file;
      while (!q.empty()) {
        const size_t c = q.front();
        q.pop(), steps.push_back(c);
        for (int dz = -1; dz <= 1; dz++)
          for (int dx = -1; dx <= 1; dx++) {
            const size_t n = static_cast<size_t>(at(static_cast<int>(c % static_cast<size_t>(w)) + dx, static_cast<int>(c / static_cast<size_t>(w)) + dz));
            if (belt[n] && !belt_file[n] && belts[belt[n]].x * carry.x + belts[belt[n]].z * carry.z > 0) belt_file[n] = file, q.push(n);
          }
      }
      float foot = 1e9f, side_lo = 1e9f, side_hi = -1e9f;
      for (size_t c : steps) foot = std::min(foot, middle(c).x * along.x + middle(c).z * along.z), side_lo = std::min(side_lo, middle(c).x * right.x + middle(c).z * right.z), side_hi = std::max(side_hi, middle(c).x * right.x + middle(c).z * right.z);
      const float centre = (side_lo + side_hi) / 2;  // the foot's own cells are a staircase on a diagonal, and their middle is not the escalator's
      for (size_t c : steps) {
        belt_off[c] = middle(c).x * right.x + middle(c).z * right.z - centre, belt_run[c] = middle(c).x * along.x + middle(c).z * along.z - foot;
        belt_x[c] = static_cast<int8_t>(right.x * 127), belt_z[c] = static_cast<int8_t>(right.z * 127);
      }
      struct Back { size_t at; Spot shift; int steps; };
      std::queue<Back> back;
      for (size_t c : steps)
        if (belt_run[c] < .3f) back.push({c, {0, 0}, 0});
      while (!back.empty()) {
        const Back b = back.front();
        back.pop();
        if (b.steps >= 16) continue;
        std::vector<std::pair<size_t, Spot>> next;
        for (size_t n : {b.at + 1, b.at - 1, b.at + static_cast<size_t>(w), b.at - static_cast<size_t>(w)}) next.push_back({n, b.shift});
        for (size_t n : into[b.at]) next.push_back({n, {b.shift.x + hops[hop[n]].x, b.shift.z + hops[hop[n]].z}});
        for (auto [n, shift] : next) {
          if (n >= open.size() || !open[n] || belt[n] || belt_file[n]) continue;
          const Spot m = middle(n), at{m.x + shift.x, m.z + shift.z};
          const float run = at.x * along.x + at.z * along.z - foot;
          if (run > .05f) continue;
          const float off = at.x * right.x + at.z * right.z - centre;
          if (std::fabs(off) > (hard.people ? .75f : 2.5f)) continue;  // paired lanes share a landing; the first one found must not claim the other lane approach too
          belt_file[n] = file, belt_off[n] = off, belt_run[n] = run, belt_x[n] = static_cast<int8_t>(right.x * 127), belt_z[n] = static_cast<int8_t>(right.z * 127);
          back.push({n, shift, b.steps + 1});
        }
      }
    }
  }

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

  static constexpr int DX[] = {1, -1, 0, 0, 1, 1, -1, -1}, DZ[] = {0, 0, 1, -1, 1, -1, 1, -1};
  static constexpr uint8_t OVER = 8, ABOARD = 9, NOWHERE = 11;  // after the eight steps: over an edge, or into the first or second train there
  uint8_t leap_of(const Leap &s) const { return s.train < 0 ? OVER : static_cast<uint8_t>(ABOARD + (onto[static_cast<size_t>(s.from)][0] != s.train + 1)); }
  // People walk from n to its neighbour, which is the other way from how we are spreading.
  bool against_belt(size_t n, int k) const { return belts[belt[n]].x * static_cast<float>(DX[k]) + belts[belt[n]].z * static_cast<float>(DZ[k]) > 0; }
  // People go round a slit, unless that is a long way.
  static constexpr float AROUND_IT = 24;
  float past(size_t n) const { return slit[n] ? AROUND_IT * CELL : 0.f; }
  void find_slits() {
    slit.assign(open.size(), 0);
    for (int z = 0; z < h; z++)
      for (int x = 0; x < w; x++) {
        const size_t i = static_cast<size_t>(z * w + x);
        const auto shut = [&](int a, int b) { const size_t n = static_cast<size_t>(at(x + a, z + b)); return !open[n]; };
        slit[i] = open[i] && !onto[i][0] && !door[i] && !belt[i] && car[zone[i]] < 0 && ((shut(-1, 0) && shut(1, 0)) || (shut(0, -1) && shut(0, 1)));
      }
  }

  // How far it is from n, when it is t from its neighbour.
  float farther(float t, size_t n, int k, const std::vector<float> *dislike, bool left) const {
    const float hand = left ? -1.f : 1.f, s = t + CELL * (k > 3 ? 1.4142f : 1.f);
    const float right = keeps_right(n, static_cast<float>(-DX[k]), static_cast<float>(-DZ[k])) * hand;
    const float hug = 1 + std::max(0.f, .8f - wall[n]) * 1.2f;  // stay off the walls a little
    float wrong = 1;
    if (dislike) wrong += 3 * std::max(0.f, .1f - hand * right_side(n, static_cast<float>(-DX[k]) * (k > 3 ? .7071f : 1.f), static_cast<float>(-DZ[k]) * (k > 3 ? .7071f : 1.f)));
    return t + (s - t) * hug * (steep[n] && !belt[n] ? 1 / STAIRS : 1.f) * (right < -.3f ? steep[n] ? 1.7f : 8.f : 1.f) * (car[zone[n]] >= 0 ? 2.f : 1.f) * (dislike ? (*dislike)[n] * wrong : 1.f) + past(n);
  }

  // Walks outward from a set of cells, longer on diagonals and stairs, and leaves the distance in every open cell.
  // People keep right on stairs and in tunnels, so the left half counts as further, and nobody wants to meet somebody in a
  // turnstile. Nobody walks down an up escalator.
  // Unless they are the kind who keeps left. Walking through a train is slow. Nobody gets anywhere through not_through, which is on the same track as their train.
  // next, if it is wanted, gets where people go from each cell: one of the eight steps, or one of its leaps.
  std::vector<float> spread(const std::vector<int> &from, bool through_walls, const std::vector<float> *dislike = nullptr, bool left = false, int not_through = -1, std::vector<uint8_t> *next = nullptr) const {
    std::vector<float> d(open.size(), 1e9f);
    using Item = std::pair<float, int>;
    std::priority_queue<Item, std::vector<Item>, std::greater<>> q;
    for (int c : from) d[static_cast<size_t>(c)] = 0, q.push({0, c});
    while (!q.empty()) {
      auto [t, c] = q.top();
      q.pop();
      if (t > d[static_cast<size_t>(c)]) continue;
      if (!through_walls && lands[static_cast<size_t>(c)]) {
        for (auto s = std::lower_bound(leaps.begin(), leaps.end(), c, [](const Leap &a, int b) { return a.to < b; }); s != leaps.end() && s->to == c; ++s)
          if (const float over = t + past(static_cast<size_t>(s->from)); over < d[static_cast<size_t>(s->from)] && (s->train < 0 || s->train != not_through)) {
            d[static_cast<size_t>(s->from)] = over, q.push({over, s->from});
            if (next) (*next)[static_cast<size_t>(s->from)] = leap_of(*s);
          }
      }
      int cx = c % w, cz = c / w;
      for (int k = 0; k < 8; k++) {
        int nx = cx + DX[k], nz = cz + DZ[k];
        if (nx < 0 || nz < 0 || nx >= w || nz >= h) continue;
        size_t n = static_cast<size_t>(nz * w + nx);
        float s = t + CELL * (k > 3 ? 1.4142f : 1.f);
        if (!through_walls) {
          if (!open[n] || hop[n] || onto[n][0] || (k > 3 && (!open[static_cast<size_t>(cz * w + nx)] || !open[static_cast<size_t>(nz * w + cx)]))) continue;
          if (against_belt(n, k)) continue;
          s = farther(t, n, k, dislike, left);
        }
        if (s < d[n]) {
          d[n] = s, q.push({s, static_cast<int>(n)});
          if (next) (*next)[n] = static_cast<uint8_t>(k);
        }
      }
    }
    return d;
  }

  // The same distances again from where everybody goes next, which is a lot quicker than finding that out.
  void retrace(const std::vector<int> &from, const std::vector<uint8_t> &next, const std::vector<float> *dislike, bool left, std::vector<float> &d) const {
    for (const Floor &f : floors) d[static_cast<size_t>(f.cell)] = -1;
    for (int c : from) d[static_cast<size_t>(c)] = 0;
    std::vector<int> path;
    for (const Floor &f : floors) {
      int c = f.cell;
      while (d[static_cast<size_t>(c)] < 0) {  // follow it as far as is known, and then come back
        const size_t n = static_cast<size_t>(c);
        const uint8_t k = next[n];
        d[n] = 1e9f, path.push_back(c);
        if (k < 8) c -= DZ[k] * w + DX[k];
        else if (k == OVER && hop[n]) c += hops[hop[n]].cells;
        else if (k > OVER && k < NOWHERE && onto[n][k - ABOARD]) c += hops[trains[onto[n][k - ABOARD] - 1u].into].cells;
        if (c < 0 || c >= w * h) c = path.back();
      }
      float t = d[static_cast<size_t>(c)];
      for (; !path.empty(); path.pop_back()) {
        const size_t n = static_cast<size_t>(path.back());
        t = next[n] < 8 ? farther(t, n, next[n], dislike, left) : t + past(n);
        d[n] = t;
      }
    }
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

  // The cells around one that say which way is down, two steps each way. Never across a corner or a thin fence: whatever
  // lies between has to be floor too.
  struct Beside { int x, z; float by; };
  static constexpr auto AROUND = [] {
    std::array<Beside, 24> all{};
    size_t n = 0;
    for (int b = -2; b <= 2; b++)
      for (int a = -2; a <= 2; a++)
        if (a || b) all[n++] = {a, b, static_cast<float>(a * a + b * b)};
    return all;
  }();
  struct Floor { int cell; uint32_t clear; };  // an open cell, and which of those count
  std::vector<Floor> floors;
  static constexpr uint32_t ALL = (1u << 24) - 1, RIM = 1u << 24;  // all of them do, and this one is too close to the rim of the plan to count on
  uint32_t clear_around(int x, int z) const {
    auto floor = [&](int a, int b) { return open[static_cast<size_t>(at(a, b))]; };
    uint32_t bits = x < 2 || z < 2 || x >= w - 2 || z >= h - 2 ? RIM : 0;
    for (size_t j = 0; j < AROUND.size(); j++) {
      const int a = AROUND[j].x, b = AROUND[j].z, p = a / 2, q = b / 2, distance = a * a + b * b;
      if (distance == 2 ? floor(x + a, z) && floor(x, z + b) : distance < 2 || (floor(x + p, z + q) && floor(x + a - p, z + b - q))) bits |= 1u << j;
    }
    return bits;
  }

  // Says whether it had to look. steps is what it found, or what it has found before.
  bool find_ways(size_t k, const std::vector<float> &mind, std::string &steps, Desk &desk) {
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
    const std::vector<float> *dislike = taste ? &mind : nullptr;
    std::vector<uint8_t> &next = desk.next;
    if (next.empty()) next.assign(open.size(), NOWHERE), desk.distance.assign(open.size(), 1e9f);
    const bool look = steps.empty() || !unpack(steps, next);
    if (look) {
      for (const Floor &f : floors) next[static_cast<size_t>(f.cell)] = NOWHERE;
      desk.distance = spread(from, false, dislike, left, g.train < 0 ? -1 : trains[static_cast<size_t>(g.train)].shares, &next), steps = pack(next);
    } else retrace(from, next, dislike, left, desk.distance);
    const std::vector<float> &d = desk.distance;
    std::vector<uint8_t> dir(floors.size(), STUCK);
    std::vector<uint16_t> distance(floors.size(), 65535);
    std::array<int, AROUND.size()> jump;
    for (size_t j = 0; j < AROUND.size(); j++) jump[j] = AROUND[j].z * w + AROUND[j].x;
    auto step = [](float a) { return (a >= .5f) - (a <= -.5f); };
    auto free = [&](size_t to, int a, int b) {
      const int i = floors[to].cell, j = b * 5 + a;
      return !j || (floors[to].clear >> (j + 12 - (j > 0)) & 1 && open[static_cast<size_t>(at(i % w + a, i / w + b))]);
    };
    auto compass = [](float a) { return static_cast<uint8_t>(static_cast<int>(static_cast<double>((a - std::floor(a)) * 254) + .5) % 254); };
    auto point = [&](size_t to, float gx, float gz) {
      const int i = floors[to].cell;
      const float here = d[static_cast<size_t>(i)];
      if (here > LOST) return;
      const float len = exact::hypot(gx, gz) + 1e-9f;
      if (!free(to, step(gx / len), step(gz / len))) {  // it runs into a wall, so the best single step instead
        float best = here;
        for (int b = -1; b <= 1; b++)
          for (int a = -1; a <= 1; a++)
            if (free(to, a, b))
              if (const float there = d[static_cast<size_t>(at(i % w + a, i / w + b))]; there < best) best = there, gx = static_cast<float>(a), gz = static_cast<float>(b);
      }
      dir[to] = compass(exact::atan2(gx, gz) / 6.2831853f), distance[to] = static_cast<uint16_t>(here / FINE);
    };
    // The slope down over two cells, so the compass turns smoothly. Only cells that are nearer count: a gate
    // lane somebody minds, or the wrong half of the stairs, reads several metres further than the cell beside
    // it, and letting that cliff into an average turned the compass away from the one open channel and back
    // where they came from, for ever. Nearer cells always average downhill. Distances do not change.
    // Four of them at once where they lie side by side
    using Four = float __attribute__((ext_vector_type(4)));
    using Bits = uint32_t __attribute__((ext_vector_type(4)));
    for (size_t to = 0; to < floors.size();) {
      const Floor &f = floors[to];
      if (to + 3 < floors.size() && floors[to + 3].cell == f.cell + 3) {
        const Bits clear{f.clear, floors[to + 1].clear, floors[to + 2].clear, floors[to + 3].clear};
        if (!((clear[0] | clear[1] | clear[2] | clear[3]) & RIM)) {
          auto four = [&](int from) { Four v; std::memcpy(&v, &d[static_cast<size_t>(from)], sizeof v); return v; };
          const Four here = four(f.cell);
          Four gx = 0, gz = 0;
          for (size_t j = 0; j < AROUND.size(); j++) {
            const Four there = four(f.cell + jump[j]), slope = (clear & 1u << j) == 0 || there >= here ? Four(0) : (here - there) / AROUND[j].by;
            gx += slope * static_cast<float>(AROUND[j].x), gz += slope * static_cast<float>(AROUND[j].z);
          }
          const exact::Four a = __builtin_convertvector(gx, exact::Four), b = __builtin_convertvector(gz, exact::Four);
          const Four turn = __builtin_convertvector(exact::atan2(a, b), Four) / 6.2831853f, len = __builtin_convertvector(__builtin_elementwise_sqrt(a * a + b * b), Four) + 1e-9f, ux = gx / len, uz = gz / len;
          for (size_t n = 0; n < 4; n++, to++) {
            if (clear[n] != ALL && !free(to, step(ux[n]), step(uz[n]))) point(to, gx[n], gz[n]);
            else if (here[n] <= LOST) dir[to] = compass(turn[n]), distance[to] = static_cast<uint16_t>(here[n] / FINE);
          }
          continue;
        }
      }
      const float here = d[static_cast<size_t>(f.cell)];
      float gx = 0, gz = 0;
      for (size_t j = 0; j < AROUND.size(); j++) {
        if (!(f.clear >> j & 1)) continue;
        const float there = d[static_cast<size_t>(f.clear & RIM ? at(f.cell % w + AROUND[j].x, f.cell / w + AROUND[j].z) : f.cell + jump[j])];
        if (there >= here) continue;
        const float slope = (here - there) / AROUND[j].by;
        gx += slope * static_cast<float>(AROUND[j].x), gz += slope * static_cast<float>(AROUND[j].z);
      }
      point(to++, gx, gz);
    }
    for (int c : from)
      if (!open[static_cast<size_t>(c)]) desk.distance[static_cast<size_t>(c)] = 1e9f;  // a door in a wall
    ways[k] = std::move(dir), lefts[k] = std::move(distance);
    return look;
  }
};


// What is wrong with a plan, in words a builder can act on, or nothing. Only limits the code
// already has: sixteen trains because Doors holds sixteen, 256 zones because a zone is a byte
// and a bit, 64 places because splits keep a bitset of them, and a cell count an int can name.
// read() exits on anything this returns, so a missing file is a named error instead of an
// attempt to allocate the distance between two sentinels.
inline std::string plan_error(const std::string &path) {
  std::ifstream f(path);
  if (!f) return std::format("{}: there is no station plan here", path);
  std::vector<std::pair<int, std::vector<std::string>>> lines;
  for (std::string l; std::getline(f, l);) {
    std::istringstream in(l);
    std::vector<std::string> words{std::istream_iterator<std::string>(in), {}};
    if (!words.empty() && words[0][0] != '#') lines.push_back({static_cast<int>(lines.size()) + 1, std::move(words)});
  }
  auto bad = [&](const std::vector<std::string> &l, const std::string &what) { return std::format("{}: {} line {}: {}", path, l.empty() ? "?" : l[0], l.size() > 1 ? l[1] : std::string{}, what); };
  auto number = [](const std::string &s, float *out = nullptr) {
    try {
      size_t used = 0;
      const float v = std::stof(s, &used);
      if (out) *out = v;
      return used == s.size() && std::isfinite(v);
    } catch (...) { return false; }
  };
  // The least each line this file reads can have, and which fields are numbers.
  static const std::map<std::string, size_t> LEAST{{"car", 4}, {"chair", 6}, {"zone", 2}, {"sees", 3}, {"side", 3}, {"floor", 9}, {"stair", 10}, {"lane", 6}, {"hop", 7}, {"twin", 7}, {"belt", 7}, {"train", 8}, {"path", 6}, {"service", 9}, {"stool", 6}, {"sign", 5}, {"gate", 4}, {"block", 5}, {"share", 3}, {"beside", 6}, {"onto", 8}, {"place", 3}, {"door", 4}, {"sill", 6}, {"goal", 5}, {"away", 4}, {"seat", 4}};
  std::set<std::string> zones, trains, cars, places, hop_offsets;
  size_t floors = 0, sides = 1, belts = 1;
  float ax = 1e9f, az = 1e9f, bx = -1e9f, bz = -1e9f;
  for (const auto &[at, l] : lines) {
    (void)at;
    const auto least = LEAST.find(l[0]);
    if (least == LEAST.end()) continue;  // props, pieces and the rest belong to the station, not the plan
    if (l.size() < least->second) return bad(l, std::format("only {} fields, and this line needs at least {}", l.size(), least->second));
    // Numbers are every field the reader converts; names and letters are checked as references below.
    std::vector<size_t> numeric;
    if (l[0] == "floor" || l[0] == "stair") numeric = {1, 2, 3, 4, 5, 6};
    else if (l[0] == "hop" || l[0] == "twin" || l[0] == "belt" || l[0] == "onto") numeric = {1, 2, 3, 4, 5, 6};
    else if (l[0] == "lane" || l[0] == "beside" || l[0] == "sill") numeric = {1, 2, 3, 4};
    else if (l[0] == "car" || l[0] == "path") for (size_t i = 2; i < l.size(); i++) numeric.push_back(i);
    else if (l[0] == "chair" || l[0] == "stool") numeric = {2, 3, 4, 5};
    else if (l[0] == "train") numeric = {2, 3, 4};
    else if (l[0] == "service") numeric = {8};
    else if (l[0] == "side") numeric = {1, 2};
    else if (l[0] == "sign" || l[0] == "block" || l[0] == "gate") for (size_t i = 1; i < std::min<size_t>(l.size(), 5); i++) numeric.push_back(i);
    else if (l[0] == "door" || l[0] == "away" || l[0] == "seat") numeric = {2, 3};
    else if (l[0] == "goal") numeric = l[3] == "spot" && l.size() >= 6 ? std::vector<size_t>{2, 4, 5} : std::vector<size_t>{2};
    else if (l[0] == "zone" && l.size() > 3) numeric = {2, 3};
    for (size_t i : numeric)
      if (i < l.size() && !number(l[i])) return bad(l, std::format("'{}' is not a finite number", l[i]));
    if (l[0] == "zone") { if (!zones.insert(l[1]).second) return bad(l, "this zone is already in the plan"); }
    if (l[0] == "train") { if (!trains.insert(l[1]).second) return bad(l, "this train is already in the plan"); }
    if (l[0] == "car") { if (!cars.insert(l[1]).second) return bad(l, "this car is already in the plan"); }
    if (l[0] == "place") places.insert(l[2]);
    if (l[0] == "hop" || l[0] == "twin" || l[0] == "onto") hop_offsets.insert(l[5] + " " + l[6]);
    sides += l[0] == "side", belts += l[0] == "belt";
    if (l[0] == "floor" || l[0] == "stair") {
      floors++;
      float a = 0, b = 0, c = 0, d = 0;
      number(l[1], &a), number(l[2], &b), number(l[3], &c), number(l[4], &d);
      ax = std::min(ax, a), bz = std::max(bz, -b), bx = std::max(bx, c), az = std::min(az, -d);
    }
    if (l[0] == "path" && (l.size() - 3) % 3) return bad(l, "the path is not whole knots of three numbers");
    if (l[0] == "goal" && l[3] == "spot" && l.size() < 6) return bad(l, "a spot goal needs where it is");
  }
  if (!floors) return std::format("{}: the plan has no floor or stair lines", path);
  if (trains.size() > 16) return std::format("{}: {} trains, and Doors holds 16", path, trains.size());
  if (zones.size() > 256) return std::format("{}: {} zones, and a zone is one byte and one bit of 256", path, zones.size());
  if (places.size() > 64) return std::format("{}: {} places, and splits keep a bitset of 64", path, places.size());
  if (hop_offsets.size() >= 256) return std::format("{}: {} different hops, and a cell names one with a byte", path, hop_offsets.size());
  if (sides >= 256 || belts >= 256) return std::format("{}: {} sides and {} belts, and a cell names each with a byte", path, sides, belts);
  const double w = std::ceil((bx + 3 - std::floor((ax - 3) / FloorPlan::CELL) * FloorPlan::CELL) / FloorPlan::CELL), h = std::ceil((bz + 3 - std::floor((az - 3) / FloorPlan::CELL) * FloorPlan::CELL) / FloorPlan::CELL);
  if (!(w > 0 && h > 0 && w * h <= 2147483647.0)) return std::format("{}: the floor spans {:.0f} by {:.0f} cells, more than an int can name", path, w, h);
  for (const auto &[at, l] : lines) {
    (void)at;
    auto zone = [&](size_t i) { return zones.contains(l[i]) ? std::string{} : bad(l, std::format("there is no zone called {}", l[i])); };
    auto train = [&](size_t i) { return trains.contains(l[i]) ? std::string{} : bad(l, std::format("there is no train called {}", l[i])); };
    auto car = [&](size_t i) { return cars.contains(l[i]) ? std::string{} : bad(l, std::format("there is no car called {}", l[i])); };
    std::string wrong;
    if (l[0] == "sees") for (size_t i = 1; wrong.empty() && i < l.size(); i++) wrong = zone(i);
    else if (l[0] == "floor" || l[0] == "stair") wrong = zone(8);
    else if (l[0] == "train") wrong = zone(5).empty() ? car(7) : zone(5);
    else if (l[0] == "path" || l[0] == "door") wrong = train(1);
    else if (l[0] == "service") wrong = train(1).empty() && l.size() > 9 ? car(9) : train(1);
    else if (l[0] == "share") wrong = train(1).empty() ? train(2) : train(1);
    else if (l[0] == "beside" || l[0] == "sill") wrong = train(5);
    else if (l[0] == "onto") wrong = train(7);
    else if (l[0] == "stool" || l[0] == "place") wrong = zone(1);
    else if (l[0] == "chair") wrong = car(1);
    else if (l[0] == "goal") wrong = l[3] == "spot" ? (l.size() > 7 ? zone(7) : std::string{}) : train(4);
    else if (l[0] == "seat") wrong = train(1);
    if (!wrong.empty()) return wrong;
    // A lane or a stair half names a side by number.
    if (l[0] == "stair" || l[0] == "lane") {
      const std::string &half = l[l[0] == "stair" ? 9 : 5];
      float v = 0;
      if (!number(half, &v) || v < 0 || v >= static_cast<float>(sides) || std::floor(v) != v) return bad(l, std::format("side {} is not one of the {} sides", half, sides));
    }
  }
  return {};
}

// Reads what the station tools write. The file measures d the other way round from z, and is already set out in sheets.
inline FloorPlan FloorPlan::read(const std::string &path, bool routes) {
  loading_times::Span timed_all("plan read " + path);
  const std::string wrong = [&] { loading_times::Span timed("plan check"); return plan_error(path); }();
  if (!wrong.empty()) std::fprintf(stderr, "%s\n", wrong.c_str()), std::exit(2);
  std::vector<std::vector<std::string>> lines;
  std::ifstream f(path);
  for (std::string l; std::getline(f, l);) {
    std::istringstream in(l);
    std::vector<std::string> words{std::istream_iterator<std::string>(in), {}};
    if (!words.empty() && words[0][0] != '#') lines.push_back(std::move(words));
  }
  // Things with a file of their own may be in the way.
  std::vector<FloorPlan::InTheWay> in_the_way;
  if (const std::filesystem::path of(path), folder = of.parent_path().parent_path() / "things" / of.stem(); std::filesystem::is_directory(folder)) {
    std::vector<std::filesystem::path> files;
    for (const auto &e : std::filesystem::directory_iterator(folder))
      if (e.path().extension() == ".txt") files.push_back(e.path());
    std::ranges::sort(files);
    for (const auto &file : files) {
      std::ifstream things(file);
      Some some;
      for (std::string l, word; std::getline(things, l);)
        if (!some_days(l, some))
          if (std::array<std::string, 4> b; std::istringstream(l) >> word >> b[0] >> b[1] >> b[2] >> b[3] && word == "block") in_the_way.push_back({b, some});
    }
  }
  auto num = [](const std::string &s) { return std::stof(s); };
  auto plain = [](std::string s) { return std::replace(s.begin(), s.end(), '_', ' '), s; };
  float ax = 1e9f, az = 1e9f, bx = -1e9f, bz = -1e9f;
  for (auto &l : lines)
    if (l[0] == "floor" || l[0] == "stair") ax = std::min(ax, num(l[1])), bz = std::max(bz, -num(l[2])), bx = std::max(bx, num(l[3])), az = std::min(az, -num(l[4]));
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
    if (l[0] == "hard") p.hard = {std::stoi(l[1]), num(l[2]), num(l[3])};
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
  p.place.assign(p.zones.size(), -1);
  for (auto &l : lines) {
    auto each = [&](auto fn) { p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), fn); };
    if (l[0] == "sees") {
      for (size_t i = 2; i < l.size(); i++) p.sees[zone_of(l[1])].set(zone_of(l[i])), p.sees[zone_of(l[i])].set(zone_of(l[1]));
    } else if (l[0] == "side") {  // one half of some stairs, by which way it is from the middle of them
      p.sides.push_back({num(l[1]), -num(l[2])});
    } else if (l[0] == "floor" || l[0] == "stair") {  // how high it is at both ends, which way that runs, and for stairs which half this is
      const float x_a = num(l[1]), d_a = num(l[2]), x_b = num(l[3]), d_b = num(l[4]), lo = num(l[5]), hi = num(l[6]);
      const bool along_x = l[7] == "x", steep = l[0] == "stair";
      const uint8_t zone = static_cast<uint8_t>(zone_of(l[8])), half = steep ? static_cast<uint8_t>(std::stoi(l[9])) : uint8_t{0};
      each([&](size_t c, float x, float z) {
        const float t = along_x ? (x - x_a) / (x_b - x_a) : (-z - d_a) / (d_b - d_a);
        p.open[c] = 1, p.zone[c] = zone, p.rise[c] = lo + (hi - lo) * t, p.steep[c] = steep, p.lane[c] = half;
      });
    } else if (l[0] == "lane") {
      each([&](size_t c, float, float) { p.lane[c] = static_cast<uint8_t>(std::stoi(l[5])); });
    } else if (l[0] == "hop" || l[0] == "twin") {
      uint8_t k = hop_of(num(l[5]), -num(l[6]));
      each([&](size_t c, float, float) { (l[0] == "hop" ? p.hop : p.twin)[c] = k; });
    } else if (l[0] == "belt") {
      p.belts.push_back({num(l[5]), -num(l[6])});
      each([&](size_t c, float, float) { p.belt[c] = static_cast<uint8_t>(p.belts.size() - 1), p.lane[c] = 0; });
    } else if (l[0] == "train") {  // name, platform side, cars, the way it drives, zone, stop, kind of car
      Berth b;
      b.name = l[1], b.stop = plain(l[6]), b.side = num(l[2]), b.cars = std::stoi(l[3]), b.drives = num(l[4]), b.zone = static_cast<int>(zone_of(l[5]));
      while (b.car + 1 < static_cast<int>(p.cars.size()) && p.cars[static_cast<size_t>(b.car)].name != l[7]) b.car++;
      p.car[static_cast<size_t>(b.zone)] = static_cast<int8_t>(p.trains.size());
      p.trains.push_back(std::move(b));
    } else if (l[0] == "path") {  // name, how much of it comes before the back of the train, then where it goes
      Berth &b = p.trains[train_of(l[1])];
      b.before = num(l[2]);
      for (size_t i = 3; i + 2 < l.size(); i += 3) b.path.push_back({num(l[i]), num(l[i + 2]), -num(l[i + 1])});
    } else if (l[0] == "service") {
      Service v{l[2], l[3], l[4], l[5], plain(l[6]), plain(l[7]), std::stoi(l[8])};
      if (l.size() > 9) { v.car = 0; while (v.car + 1 < static_cast<int>(p.cars.size()) && p.cars[static_cast<size_t>(v.car)].name != l[9]) v.car++; }
      p.trains[train_of(l[1])].services.push_back(v);
    } else if (l[0] == "stool") {
      p.stools.push_back({zone_of(l[1]), {num(l[2]), -num(l[3]), num(l[4]), -num(l[5])}});
    } else if (l[0] == "sign" && l.size() >= 5) {
      p.signs.push_back({num(l[1]), -num(l[2]), num(l[3]), -num(l[4])});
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
      p.trains[t].into = hop_of(num(l[5]), -num(l[6])), p.trains[t].home = {-num(l[5]), num(l[6])};
      p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), [&](size_t c, float, float) {
        if (p.onto[c][0] != t + 1) p.onto[c][p.onto[c][0] ? 1 : 0] = static_cast<uint8_t>(t + 1);
      });
    }
    if (l[0] == "place" && zone_of(l[1]) < p.zones.size()) {
      const std::string name = plain(l[2]);
      const auto at = std::find(p.places.begin(), p.places.end(), name);
      p.place[zone_of(l[1])] = static_cast<int8_t>(at - p.places.begin());
      if (at == p.places.end()) p.places.push_back(name);
    }
    if (l[0] == "door") p.trains[train_of(l[1])].doors.push_back({num(l[2]), -num(l[3])});  // the middle of one
    if (l[0] == "sill") p.each(num(l[1]), -num(l[4]), num(l[3]), -num(l[2]), [&](size_t c, float, float) { p.door[c] = static_cast<uint8_t>(train_of(l[5]) + 1); });  // and the floor in it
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
  for (auto &l : lines) {
    if (l[0] != "trip") continue;
    auto goal_of = [&](const std::string &name) {
      size_t g = static_cast<size_t>(std::ranges::find(p.goals, name, &Goal::name) - p.goals.begin());
      if (g == p.goals.size()) throw std::runtime_error(std::format("{}: no goal is called {}", path, name));
      // Two kinds of train take turns on one track, and the first of them stands for both everywhere else. A trip
      // that names the second one is that track all the same, because which kind comes is the seed's to say.
      if (const int t = p.goals[g].train; t >= 0 && p.trains[static_cast<size_t>(t)].shares >= 0 && p.trains[static_cast<size_t>(t)].shares < t)
        while (p.goals[g].train != p.trains[static_cast<size_t>(t)].shares) g = (g + 1) % p.goals.size();
      return g;
    };
    if (const std::pair<size_t, size_t> trip{goal_of(l[1]), goal_of(l[2])}; !std::ranges::contains(p.trips, trip)) p.trips.push_back(trip);
  }
  p.blocks = in_the_way;
  for (const auto &b : p.blocks)  // a round piece of floor nobody can walk on. The some-day ones wait for a seed
    if (b.some.group.empty()) p.put_block(b.where);
  p.clear_floor = p.open, p.clear_rise = p.rise, p.blocks_now.assign(std::ranges::count_if(p.blocks, [](const auto &b) { return !b.some.group.empty(); }), 0);
  loading_times::mark("plan parsed");
  p.tastes = 1 + 8 + LEFTIES;  // the shortest, and about one for each car of a train
  if (routes) p.finish();
  return p;
}

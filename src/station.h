#pragma once
// The places we have so far. Each one sets out its pieces and marks where people can walk.
#include "floor_plan.h"
#include "rooms.h"
#include <memory>

struct Station {
  Rooms rooms;
  std::unique_ptr<FloorPlan> plan;
  LightGrid light;
  Spot start{};
  float start_yaw = 0;
};

static constexpr float BAY = 7.5f;

inline raylib::Vector3 to_world(const Placed &p, float x, float d) {
  float s = std::sin(p.turn), c = std::cos(p.turn), z = -d;
  return {p.x + c * x + s * z, p.y, p.z - s * x + c * z};
}

// A wide hall with a way out every few bays. Columns change colour as you cross it, so you can tell where you are.
inline std::unique_ptr<Station> big_hall(int across, int deep) {
  auto s = std::make_unique<Station>();
  static constexpr float DYE[][3] = {{.95f, .33f, .05f}, {.93f, .60f, .04f}, {.16f, .55f, .20f}, {.03f, .47f, .62f}, {.10f, .20f, .72f}, {.44f, .13f, .62f}, {.86f, .12f, .38f}, {.78f, .06f, .07f}};
  float w = static_cast<float>(across) * BAY, l = static_cast<float>(deep) * BAY;
  Piece &mid = s->rooms.load("hall_mid"), &wall = s->rooms.load("hall_wall"), &door = s->rooms.load("hall_door");
  auto dyed = [&](Placed p, int i) { return p.r = DYE[i % 8][0], p.g = DYE[i % 8][1], p.b = DYE[i % 8][2], p; };
  mid.reach = 6, wall.reach = 6, door.reach = 11;
  s->light = mid.grid;
  for (int i = 0; i < across; i++)
    for (int j = 0; j < deep; j++) mid.placed.push_back(dyed({static_cast<float>(i) * BAY, 0, static_cast<float>(-j) * BAY, 0}, i / 2));
  auto side = [&](int n, auto place) {
    for (int i = 0; i < n; i++) {
      Placed p = place(static_cast<float>(i));
      (i % 4 == 1 ? door : wall).placed.push_back(p);
    }
  };
  side(deep, [&](float i) { return dyed({0, 0, -i * BAY, 0}, 0); });
  side(deep, [&](float i) { return dyed({w, 0, -(i + 1) * BAY, PI_F}, (across - 1) / 2); });
  side(across, [&](float i) { return dyed({(i + 1) * BAY, 0, 0, PI_F / 2}, static_cast<int>(i) / 2); });
  side(across, [&](float i) { return dyed({i * BAY, 0, -l, -PI_F / 2}, static_cast<int>(i) / 2); });

  FloorPlan plan(-10, -l - 10, w + 10, 10);
  plan.fill(0, -l, w, 0, 1);
  for (int i = 0; i < across; i++)
    for (int j = 0; j < deep; j++) {
      float cx = (static_cast<float>(i) + .5f) * BAY, cz = -(static_cast<float>(j) + .5f) * BAY;
      plan.fill(cx - .5f, cz - .5f, cx + .5f, cz + .5f, 0);
    }
  for (const Placed &p : door.placed) {
    raylib::Vector3 a = to_world(p, -8.9f, 1.6f), b = to_world(p, .3f, 5.9f), e = to_world(p, -8.1f, 3.75f);
    plan.fill(std::min(a.x, b.x), std::min(a.z, b.z), std::max(a.x, b.x), std::max(a.z, b.z), 1);
    plan.exits.push_back({e.x, e.z});
  }
  plan.finish();
  s->plan = std::make_unique<FloorPlan>(std::move(plan));

  Piece &boards = s->rooms.make_boards();
  for (int i = 0; i < across; i++)
    for (int j = 0; j < deep; j++) {
      int n = i * 7 + j * 5;
      float x = static_cast<float>(i) * BAY, z = static_cast<float>(-j) * BAY;
      if ((i + j) % 2 == 0) boards.placed.push_back({x + 1.9f, 2.72f, z - .1f, 0, 1, 1, 1, static_cast<float>(n % 16)});
      if ((i + j) % 3 == 0) boards.placed.push_back({x + 5.6f, 2.72f, z - .1f, 0, 1, 1, 1, static_cast<float>((n + 6) % 16)});
      if ((i * 3 + j) % 4 == 1) boards.placed.push_back({x + .1f, 2.72f, z - 1.9f, PI_F / 2, 1, 1, 1, static_cast<float>((n + 11) % 16)});
    }
  Shine &h = s->rooms.shine;
  h.bay_x = BAY, h.bay_d = BAY, h.ceiling = 3.715f, h.x0 = 0, h.x1 = w, h.z0 = -l, h.z1 = 0;
  h.floor = {.17f, .165f, .155f}, h.wall = {.42f, .42f, .41f}, h.roof = {.26f, .26f, .25f}, h.lamp = {14, 13.6f, 12.9f};
  h.lamps = {{BAY * .25f, BAY * .5f, .08f, 3.2f}, {BAY * .75f, BAY * .5f, .08f, 3.2f}};
  s->start = {w * .5f, -2.2f};
  return s;
}

// One New York platform with a train in.
inline std::unique_ptr<Station> platform() {
  auto s = std::make_unique<Station>();
  Piece &p = s->rooms.load("platform");
  p.placed = {{0, 0, 0, 0}};
  s->light = p.grid;
  FloorPlan plan(-4, -64, 5, 1);
  plan.fill(-3.0f, -63, 3.35f, 0, 1);
  for (int b = 1; b < 14; b++)
    for (float x : {-2.2f, 1.9f}) {
      float z = -4.5f * static_cast<float>(b);
      if (x > 0 && z < -46.2f && z > -53.6f) continue;
      plan.fill(x - .2f, z - .2f, x + .2f, z + .2f, 0);
    }
  plan.fill(-1.8f, -53.4f, 1.45f, -47.2f, 0);
  plan.fill(3.0f, -20.6f, 3.4f, -18.4f, 0);
  plan.exits = {{-.2f, -.6f}, {2.6f, -62}, {-2.4f, -62}};
  plan.finish();
  s->plan = std::make_unique<FloorPlan>(std::move(plan));
  s->rooms.shine.lamps = {{-1.05f, 1.15f, .06f, .62f}, {-1.05f, 3.35f, .06f, .62f}, {.75f, 1.15f, .06f, .62f}, {.75f, 3.35f, .06f, .62f}, {3.0f, 2.25f, .06f, .62f}, {-2.78f, 2.25f, .06f, .62f}};
  s->start = {-.1f, -1.4f};
  return s;
}

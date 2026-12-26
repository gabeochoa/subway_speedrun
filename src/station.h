#pragma once
// The places we have so far. Each one sets out its pieces and marks where people can walk.
#include "escalator.h"
#include "floor_plan.h"
#include "rooms.h"
#include <memory>

struct Station {
  Rooms rooms;
  std::unique_ptr<FloorPlan> plan;
  LightGrid light;
  Spot start{};
  std::vector<Placed> escalators;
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
    plan.goals.push_back({"door", 1, {{e.x, e.z}}, -1});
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
  Shine &h = s->rooms.shines[0];
  h.bay_x = BAY, h.bay_d = BAY, h.ceiling = 3.715f, h.x0 = 0, h.x1 = w, h.z0 = -l, h.z1 = 0;
  h.floor = {.17f, .165f, .155f}, h.wall = {.42f, .42f, .41f}, h.roof = {.26f, .26f, .25f}, h.lamp = {14, 13.6f, 12.9f};
  h.lamps = {{BAY * .25f, BAY * .5f, .08f, 3.2f}, {BAY * .75f, BAY * .5f, .08f, 3.2f}};
  s->start = {w * .5f, -2.2f};
  return s;
}

// 14 St-Union Sq: the L, Broadway, Lexington, and everything between them.
inline std::unique_ptr<Station> union_sq() {
  auto s = std::make_unique<Station>();
  const std::string file = "resources/rooms/union_sq.plan";
  s->plan = std::make_unique<FloorPlan>(FloorPlan::read(file));
  Shine l, platforms, mezzanine;  // the lamps that shiny floors and tiles reflect
  l.x0 = -1000, l.x1 = 1000, l.ceiling = 2.66f, l.bay_x = 4.5f, l.bay_d = 1000;
  l.lamps = {{1.15f, 0, .62f, .06f}, {3.35f, 0, .62f, .06f}, {2.25f, -3.55f, .62f, .06f}, {2.25f, 3.55f, .62f, .06f}};
  platforms = l, platforms.level = 5.6f, platforms.bay_x = 13.7f, platforms.bay_d = 4.5f, platforms.lamps = {{6.85f, 1.15f, .06f, .62f}, {6.85f, 3.35f, .06f, .62f}};
  mezzanine = platforms, mezzanine.level = 9.8f, mezzanine.ceiling = 2.72f, mezzanine.bay_x = 4.75f, mezzanine.lamps = {{2.4f, 2.25f, .06f, .62f}};
  s->rooms.shines = {l, platforms, mezzanine};
  std::ifstream f(file);
  for (std::string line; std::getline(f, line);) {
    std::istringstream in(line);
    std::string word, name;
    in >> word >> name;
    if (word == "prop") {
      float x, d, turn, up;
      in >> x >> d >> turn >> up;
      const FloorPlan &p = *s->plan;
      const size_t c = static_cast<size_t>(p.cell(x, -d));
      const Spot to = p.shift[p.zone[c]];
      Placed q{x + to.x, p.rise[c] + up, -d + to.z, turn * DEG2RAD};
      q.sx = to.x, q.floor = p.rise[c], q.sz = to.z, q.own = static_cast<float>(p.zone[c] + 1);
      s->rooms.piece(name).placed.push_back(q);
      if (name == "escalator") s->escalators.push_back(q);
    }
    if (word != "piece") continue;
    Piece &p = s->rooms.load(name);
    p.placed = {{0, 0, 0, 0}}, p.zones = 0, p.shine = name == "us_l" ? 0 : name == "us_mezz" ? 2 : 1;
    if (p.grid.axis[0]) s->light = p.grid;
    for (std::string z; in >> z;)
      for (size_t i = 0; i < s->plan->zones.size(); i++)
        if (s->plan->zones[i] == z) p.zones |= uint64_t{1} << i;
  }
  s->rooms.load("car").reach = 20, s->rooms.load("car_leaf").reach = 2;
  s->rooms.repaint("car_blue", "car", {{"car_seat", "car_seat_blue"}, {"car_wall", "car_wall_blue"}});
  s->rooms.piece("escalator_step");
  return s;
}

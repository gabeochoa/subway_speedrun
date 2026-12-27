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
  struct Voice { std::string name; float x, y, z; size_t zone; float reach, volume, every; };  // something to hear: all the time, or every so many seconds
  std::vector<Voice> voices;

  // Things that have a file of their own, in a folder named after the station.
  //   thing NAME ZONE X D FACES [UP]             FACES is which way its front looks: 0 is uptown and 90 is east. UP is metres above the floor
  //   sound NAME ZONE X D REACH VOLUME [EVERY]   a loop, or a sound now and then
  //   block ZONE X D HOW_WIDE                    people walk round this. FloorPlan::read sees to that
  void add_things(const std::string &folder) {
    if (!std::filesystem::is_directory(folder)) return;
    std::vector<std::filesystem::path> files;
    for (const auto &e : std::filesystem::directory_iterator(folder))
      if (e.path().extension() == ".txt") files.push_back(e.path());
    std::ranges::sort(files);
    for (const auto &path : files) {
      std::ifstream f(path);
      for (std::string line; std::getline(f, line);) {
        std::istringstream in(line);
        std::string word, name, where;
        float x = 0, d = 0;
        if (!(in >> word >> name >> where >> x >> d) || (word != "thing" && word != "sound")) continue;
        const size_t z = static_cast<size_t>(std::ranges::find(plan->zones, where) - plan->zones.begin());
        if (z == plan->zones.size()) {
          log_warn("{}: no part of the station is called {}", path.string(), where);
          continue;
        }
        const Spot to = plan->shift[z];
        const float level = plan->height(x - to.x, -d - to.z);
        if (word == "sound") {
          Voice v{name, x, level, -d, z, 6, 1, 0};
          in >> v.reach >> v.volume >> v.every;
          voices.push_back(v);
          continue;
        }
        float faces = 0, up = 0;
        in >> faces >> up;
        Placed q{x, level + up, -d, (180 - faces) * DEG2RAD};
        q.sx = to.x, q.floor = level, q.sz = to.z, q.own = static_cast<float>(z + 1);
        rooms.piece(name).placed.push_back(q);
      }
    }
  }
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
  // The lamps that shiny floors and tiles reflect: a row along each platform edge, and rows down the mezzanine.
  // A shine line in the plan puts them where they really are.
  Shine l, broadway, lexington, mezzanine;
  l.x0 = -1000, l.x1 = 1000, l.ceiling = 2.94f, l.bay_x = 4.5f, l.bay_d = 1000;
  l.lamps = {{0, 0, .62f, .07f}, {0, 996.45f, 2.f, .07f}, {0, 3.55f, 2.f, .07f}};
  broadway = l, broadway.level = 4.94f, broadway.ceiling = 2.5f, broadway.bay_x = 12.79f, broadway.bay_d = 4.5f, broadway.lamps = {{3.975f, 3.75f, .07f, .62f}, {1.58f, 3.75f, .07f, 2.f}, {6.37f, 3.75f, .07f, 2.f}};
  lexington = broadway, lexington.level = 4.55f, lexington.ceiling = 2.49f, lexington.bay_x = 14.5f, lexington.lamps = {{7.25f, .25f, .07f, .62f}, {4.f, .25f, .07f, 2.f}, {10.5f, .25f, .07f, 2.f}};
  mezzanine = broadway, mezzanine.level = 8.05f, mezzanine.ceiling = 2.84f, mezzanine.bay_x = 3.918f, mezzanine.lamps = {{3.344f, .75f, .07f, 1.25f}};
  Shine train = l;  // rows of lamps on both sides
  train.bay_x = 1000, train.bay_d = 4.5f, train.lamps = {{2.1f, 2.25f, .07f, 2.f}, {997.9f, 2.25f, .07f, 2.f}}, train.x0 = -9, train.x1 = 9, train.inner = 1.40f;
  s->rooms.shines = {l, broadway, lexington, mezzanine, train};
  const auto shine_of = [](const std::string &piece) { return piece == "us_l" ? 0 : piece == "us_bway" ? 1 : piece == "us_lex" ? 2 : 3; };
  std::ifstream f(file);
  for (std::string line; std::getline(f, line);) {
    std::istringstream in(line);
    std::string word, name;
    in >> word >> name;
    if (word == "prop") {
      float x, d, turn, level, up;
      std::string zone;
      in >> x >> d >> turn >> level >> up >> zone;
      const std::vector<std::string> &names = s->plan->zones;
      const size_t z = static_cast<size_t>(std::find(names.begin(), names.end(), zone) - names.begin());
      const Spot to = s->plan->shift[z];
      Placed q{x + to.x, level + up, -d + to.z, turn * DEG2RAD};
      q.sx = to.x, q.floor = level, q.sz = to.z, q.own = static_cast<float>(z + 1);
      s->rooms.piece(name).placed.push_back(q);
      if (name == "escalator_long") s->escalators.push_back(q);
    }
    if (word == "shine") {  // floor, lamps over it, how often the pattern repeats across and along, then each lamp: where, and half its size
      Shine &m = s->rooms.shines[static_cast<size_t>(shine_of(name))];
      in >> m.level >> m.ceiling >> m.bay_x >> m.bay_d, m.lamps.clear();
      for (decltype(m.lamps)::value_type q{}; in >> q.x >> q.d >> q.half_w >> q.half_l;) m.lamps.push_back(q);
    }
    if (word == "lie") {  // which way the bays of a piece run, clockwise from uptown, and how the floor climbs going east and uptown
      Shine &m = s->rooms.shines[static_cast<size_t>(shine_of(name))];
      in >> m.turn >> m.lean_x >> m.lean_z, m.turn *= DEG2RAD, m.lean_z = -m.lean_z;
    }
    if (word != "piece") continue;
    Piece &p = s->rooms.load(name);
    p.placed = {{0, 0, 0, 0}}, p.zones.reset(), p.shine = shine_of(name);
    if (p.grid.axis[0]) s->light = p.grid;
    for (std::string z; in >> z;)
      for (size_t i = 0; i < s->plan->zones.size(); i++)
        if (s->plan->zones[i] == z) p.zones.set(i);
  }
  for (const Car &c : s->plan->cars) {
    for (const char *part : {"", "_leaf", "_front", "_headlight", "_taillight"}) {
      Piece &p = s->rooms.load(c.name + part);
      p.reach = *part ? 2 : c.pitch + 1, p.shine = 4;
    }
  }
  s->rooms.piece("escalator_step");
  s->add_things("resources/things/union_sq");
  return s;
}

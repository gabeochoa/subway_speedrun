#pragma once
// The places we have so far. Each one sets out its pieces and marks where people can walk.
#include "escalator.h"
#include "floor_plan.h"
#include "rooms.h"
#include <memory>

inline raylib::Vector3 to_world(const Placed &p, float x, float d);
struct Station {
  std::string name;
  Rooms rooms;
  std::shared_ptr<FloorPlan> plan;
  LightGrid light;
  Spot start{};
  struct Moving { Placed at; Escalator shape; float way; };  // way: 1 goes up, -1 comes down
  std::vector<Moving> escalators;
  struct Voice { std::string name; float x, y, z; size_t zone; float reach, volume, every; };  // something to hear: all the time, or every so many seconds
  std::vector<Voice> voices;
  struct SomeThing { std::string piece; Placed at; Some some; bool now = false; };
  struct SomeVoice { Voice at; Some some; };
  std::vector<SomeThing> some_things;
  std::vector<SomeVoice> some_voices;
  std::vector<Voice> every_voice;
  std::vector<Rooms::Countdown> countdowns;
  int dead_bank = -1; std::vector<uint8_t> belts_was;
  std::vector<std::string> plan_pieces;  // in the order the plan names them
  std::string light_piece;                // the one carrying the light grid people are lit by

  // What is there on this seed's day: the some-day things and sounds, and the floor their blocks leave.
  // Says whether anything changed, because clocks copied from placed things have to be copied again.
  // The floor for this seed, on a plan nobody is drawing yet. It returns which escalator
  // bank stands still, or -1, and says through changed whether the floor moved.
  int seed_floor(FloorPlan &p, std::string_view seed, unsigned number, bool routes, bool &changed) {
    loading_times::Span timed("station by the seed");
    if (belts_was.empty()) belts_was = p.belt;
    p.belt = belts_was;
    int dead = -1;
    {  // about one trip in eight a long escalator stands still, before the crowd is worked out
      uint32_t h = (number ^ 0x5eed) * 2654435769u; h ^= h >> 16; h *= 2246822519u; h ^= h >> 13;
      bool kept = false;
      for (std::string_view k : {"48", "8", "5", "11", "1", "4", "14", "51", "UNIONSQ", "K7MPXR", "ABCDEF"}) kept |= seed == k;
      if (!kept && !escalators.empty() && h % 8 == 0) {
        dead = static_cast<int>((h >> 8) % escalators.size());
        const Moving &e = escalators[static_cast<size_t>(dead)];
        for (size_t c = 0; c < p.belt.size(); c++) {
          if (!p.belt[c]) continue;
          const Spot shift = p.shift[p.zone[c]];
          const float x = p.x0 + (static_cast<float>(c % static_cast<size_t>(p.w)) + .5f) * FloorPlan::CELL + shift.x;
          const float z = p.z0 + (static_cast<float>(c / static_cast<size_t>(p.w)) + .5f) * FloorPlan::CELL + shift.z;
          // Close along the lane, and no wider than it. A metre between samples at 1.1 m
          // cleared strips of the lane beside a paired escalator while its steps kept
          // moving, and it left a few carried cells at the ends of the long one.
          for (float d = 0; d <= e.shape.run; d += p.hard.people ? .25f : 1.f) { const raylib::Vector3 q = to_world(e.at, 0, d); if (std::hypot(x - q.x, z - q.z) < (p.hard.people ? .8f : 1.1f)) p.belt[c] = 0; }  // older stations keep their exact belts; changing them moved old chains
        }
      }
    }
    changed = p.by_the_seed(seed, number, routes);
    return dead;
  }
  bool apply_seed(std::string_view seed, unsigned number, int dead, bool changed) {
    dead_bank = dead;
    const std::vector<std::string> groups = plan->chosen(seed, number);
    const auto today = [&](const Some &some) {
      // A group with floor to reserve is only there if it got the floor. A sound needs none.
      const bool stands = std::ranges::any_of(plan->blocks, [&](const FloorPlan::InTheWay &b) { return b.some.group == some.group; });
      return stands ? std::ranges::contains(groups, some.group) : there_today(some, seed, number);
    };
    for (SomeThing &t : some_things) {
      const bool want = today(t.some);
      if (want == t.now) continue;
      changed = true, t.now = want;
      std::vector<Placed> &placed = rooms.piece(t.piece).placed;
      if (want) placed.push_back(t.at);
      else if (const auto it = std::ranges::find_if(placed, [&](const Placed &q) { return std::memcmp(&q, &t.at, sizeof q) == 0; }); it != placed.end()) placed.erase(it);
    }
    std::vector<Voice> want = every_voice;
    for (const SomeVoice &v : some_voices)
      if (today(v.some)) want.push_back(v.at);
    changed |= want.size() != voices.size();
    voices = std::move(want);
    return changed;
  }

  bool by_the_seed(std::string_view seed, unsigned number, bool routes = true) {
    bool changed = false;
    const int dead = seed_floor(*plan, seed, number, routes, changed);
    return apply_seed(seed, number, dead, changed);
  }

  // Things that have a file of their own, in a folder named after the station.
  //   thing NAME ZONE X D FACES [UP]             FACES is which way its front looks: 0 is uptown and 90 is east. UP is metres above the floor
  //   sound NAME ZONE X D REACH VOLUME [EVERY]   a loop, or a sound now and then
  //   block ZONE X D HOW_WIDE                    people walk round this. FloorPlan::read sees to that
  //   some SHARE GROUP                           everything after it is only there on that share of the seeds. See by_the_seed.h
  //   musician NAME                              a musician's blocks, there the days the seed picks them. See musicians.h
  void add_things(const std::string &folder) {
    loading_times::Span timed("station things");
    if (!std::filesystem::is_directory(folder)) return;
    std::vector<std::filesystem::path> files;
    for (const auto &e : std::filesystem::directory_iterator(folder))
      if (e.path().extension() == ".txt") files.push_back(e.path());
    std::ranges::sort(files);
    for (const auto &path : files) {
      std::ifstream f(path);
      Some some;
      for (std::string line; std::getline(f, line);) {
        if (some_days(line, some)) continue;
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
          if (some.group.empty()) voices.push_back(v);
          else some_voices.push_back({v, some});
          continue;
        }
        float faces = 0, up = 0;
        in >> faces >> up;
        Placed q{x, level + up, -d, (180 - faces) * DEG2RAD};
        q.sx = to.x, q.floor = level, q.sz = to.z, q.own = static_cast<float>(z + 1);
        rooms.piece(name);  // loaded either way, so a day it is there does not stop to load it
        if (some.group.empty()) rooms.piece(name).placed.push_back(q);
        else some_things.push_back({name, q, some});
      }
    }
    every_voice = voices;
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
  s->name = "hall";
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

// A real station: what it is made of, where everything stands, and the lamps that shiny floors and tiles reflect.
inline void lay_out(Station &station) {
  Station *s = &station;
  const std::string &name = s->name;
  const std::string file = "resources/rooms/" + name + ".plan";
  s->rooms.own = name == "times_sq" ? "ts_" : name == "fulton_st" ? "fs_" : "";  // Union Sq came first, so its own pictures have no letters in front
  Shine plain;
  plain.x0 = -1000, plain.x1 = 1000;
  std::map<std::string, int> shine_of;  // most pieces have lamps of their own. The stairs to the street share the highest ones
  int highest = 0;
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
      if (name == "plain_door") s->rooms.doors.push_back({q.x, q.z, q.turn, q.floor}), s->rooms.door_zones.set(z);
      if (name == "escalator_long") s->escalators.push_back({q, {}, 1});
    }
    if (word == "countdown") {
      float x, d, turn, level, bottom, wide, tall;
      int lines;
      std::string zone, shows;
      in >> x >> d >> turn >> level >> bottom >> wide >> tall >> lines >> zone >> shows;
      const size_t z = static_cast<size_t>(std::find(s->plan->zones.begin(), s->plan->zones.end(), zone) - s->plan->zones.begin());
      const Spot to = s->plan->shift[z];
      s->countdowns.push_back({x + to.x, level + bottom, -d + to.z, turn * DEG2RAD, wide, tall, lines, shows, z});
    }
    if (word == "steps") {  // only the moving steps: how high they climb and how far they get, up or down, then where the climb starts and which way it looks
      float run, x, d, turn, level;
      std::string way, zone;
      in >> run >> way >> x >> d >> turn >> level >> zone;
      const size_t z = static_cast<size_t>(std::ranges::find(s->plan->zones, zone) - s->plan->zones.begin());
      const Spot to = s->plan->shift[z];
      Placed q{x + to.x, level, -d + to.z, turn * DEG2RAD};
      q.sx = to.x, q.floor = level, q.sz = to.z, q.own = static_cast<float>(z + 1);
      s->escalators.push_back({q, {std::stof(name), run}, way == "down" ? -1.f : 1.f});
    }
    if (word == "shine") {  // floor, lamps over it, how often the pattern repeats across and along, then each lamp: where, and half its size
      const auto [it, first] = shine_of.try_emplace(name, static_cast<int>(shine_of.size()));
      if (first) s->rooms.shines.resize(shine_of.size(), plain), s->rooms.shines.back() = plain;
      Shine &m = s->rooms.shines[static_cast<size_t>(it->second)];
      in >> m.level >> m.ceiling >> m.bay_x >> m.bay_d;
      for (Lamp q{}; in >> q.x >> q.d >> q.half_w >> q.half_l;) m.lamps.push_back(q);
      if (m.level > s->rooms.shines[static_cast<size_t>(highest)].level) highest = it->second;
    }
    if (word == "lie") {  // which way the bays of a piece run, clockwise from uptown, and how the floor climbs going east and uptown
      Shine &m = s->rooms.shines[static_cast<size_t>(shine_of.at(name))];
      in >> m.turn >> m.lean_x >> m.lean_z, m.turn *= DEG2RAD, m.lean_z = -m.lean_z;
    }
    if (word != "piece") continue;
    s->plan_pieces.push_back(name);
    if (std::ifstream head("resources/rooms/" + name + ".room", std::ios::binary); head) {
      head.seekg(40);
      uint32_t grid = 0;
      head.read(reinterpret_cast<char *>(&grid), 4);
      if (grid) s->light_piece = name;
    }
    Piece &p = s->rooms.piece(name);
    p.placed = {{0, 0, 0, 0}}, p.zones.reset(), p.shine = shine_of.contains(name) ? shine_of.at(name) : highest;
    if (p.grid.axis[0]) s->light = p.grid;
    for (std::string z; in >> z;)
      for (size_t i = 0; i < s->plan->zones.size(); i++)
        if (s->plan->zones[i] == z) p.zones.set(i);
  }
  loading_times::mark("station plan pieces done");
  Shine train = plain;  // rows of lamps on both sides
  train.ceiling = 2.94f, train.bay_x = 1000, train.bay_d = 4.5f, train.lamps = {{2.1f, 2.25f, .07f, 2.f}, {997.9f, 2.25f, .07f, 2.f}}, train.x0 = -9, train.x1 = 9, train.inner = 1.40f;
  s->rooms.shines.push_back(train);
  for (const Car &c : s->plan->cars) {
    for (const char *part : {"", "_leaf", "_front", "_headlight", "_taillight"}) {
      Piece &p = s->rooms.piece(c.name + part);
      p.reach = *part ? 2 : c.pitch + 1, p.shine = static_cast<int>(s->rooms.shines.size()) - 1;
    }
  }
  loading_times::mark("station cars done");
  s->rooms.piece("escalator_step");
  s->add_things("resources/things/" + s->name);
}

inline std::unique_ptr<Station> real_station(const std::string &name) {
  loading_times::Span timed_all("station " + name);
  auto s = std::make_unique<Station>();
  s->name = name;
  s->plan = std::make_unique<FloorPlan>(FloorPlan::read("resources/rooms/" + name + ".plan"));
  lay_out(*s);
  return s;
}

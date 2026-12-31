// Two floors, one on top of the other, joined by a staircase and an escalator.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "crowd_view.h"
#include "name.h"
#include "player.h"
#include <filesystem>

static int failures = 0;
static void check(bool ok, const char *what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what);
  failures += !ok;
}

int main() {
  {
    Some some;
    const bool valid = some_days("some .3 work", some) && some.group == "work" && some.share == .3f;
    const bool reset = some_days("some plenty work", some) && some.group.empty();
    some_days("some .3 work", some);
    const bool musician = some_days("musician nobody_by_that_name", some) && some.group.empty();
    some_days("musician sax_player", some);
    check(valid && reset && musician && some.group == "sax_player", "a malformed seeded line does not hand its props to the group before it");
  }
  {
    std::filesystem::create_directories("output");
    auto plan = [](const std::string &text) { std::ofstream("output/bad.plan") << text; return plan_error("output/bad.plan"); };
    check(plan_error("resources/rooms/union_sq.plan").empty() && plan_error("resources/rooms/times_sq.plan").empty(), "both shipped stations pass the plan check unchanged");
    check(!plan_error("output/there_is_no_station_here.plan").empty(), "a missing plan is a named error, not an enormous allocation");
    check(plan("zone room 0 0\nfloor 0 0 10 10 0 0 d room\n").empty(), "a small honest plan is fine");
    check(!plan("zone room 0 0\nfloor 0 0 10\n").empty(), "a short line says what it is missing");
    check(plan("zone room 0 0\nfloor 0 0 10 10 0 0 d nowhere\n").contains("nowhere"), "an unknown zone is named");
    check(plan("zone room 0 0\nfloor 0 0 10 10 0 0 d room\ndoor ghost 1 1\n").contains("ghost"), "an unknown train is named too");
    std::string many = "car c 10 1 5\nzone room 0 0\nfloor 0 0 10 10 0 0 d room\n";
    for (int i = 0; i < 17; i++) many += std::format("train t{} 1 4 1 room Stop c\n", i);
    check(plan(many).contains("17 trains"), "a seventeenth train cannot overrun the doors");
    check(!plan("zone room 0 0\nfloor 0 0 nan 10 0 0 d room\n").empty(), "a floor cannot be NaN metres wide");
  }
  {
    auto people = [](const std::string &text) { std::ofstream("output/people.txt") << text; return people_error("output/people.txt"); };
    check(people_error("resources/people/people.txt").empty(), "the real people list passes");
    check(people("A\nB A .5\nC nobody\n").empty(), "a kind, a stand-in and somebody asked for by name are fine");
    check(people("A\nB Nobody .5\n").contains("Nobody"), "a stand-in for a kind that is not there is named");
    check(!people("A\nA\n").empty() && !people("A\nB A 2\n").empty() && !people("").empty(), "duplicates, impossible shares and empty lists are errors");
    std::string many;
    for (int i = 0; i < 57; i++) many += std::format("Body{}\n", i);
    check(people(many).contains("57 bodies"), "more bodies than the shader holds is an error rather than a log line");
  }
  {
    auto picture = [](std::vector<uint32_t> h, size_t body) {
      std::ofstream f("output/bad.tex", std::ios::binary);
      f.write(reinterpret_cast<const char *>(h.data()), static_cast<std::streamsize>(h.size() * 4));
      f << std::string(body, '\0');
      f.close();
      return gpu::read_picture("output/bad.tex");
    };
    check(!gpu::read_picture("resources/tex/car_steel_r68.tex").data.empty(), "a real packed picture still reads");
    check(picture({827868500u, 0, 4, 4, 1}, 8).data.size() == 1, "and so does a small honest one");
    check(picture({827868500u, 0, 4, 4, 1}, 3).data.empty(), "a truncated picture degrades to nothing, not a wild allocation");
    check(picture({827868500u, 99, 4000000000u, 4, 30}, 8).data.empty(), "a huge count in a picture header is not believed");
    std::ofstream f("output/bad.bin", std::ios::binary);
    f << "1234";
    f.close();
    std::ifstream in("output/bad.bin", std::ios::binary);
    check(gpu::take<uint32_t>(in, 100000000).empty() && !in, "a packed count has to fit in the file that carries it");
  }
  {
    const char *was = std::getenv("HOME");
    const std::string kept = was ? was : "";
    setenv("HOME", "", 1);
    check(paths::home() == "." && !paths::support().string().starts_with("/"), "an empty home variable counts as a missing one");
    setenv("HOME", "/tmp/somebody", 1);
    check(paths::home() == "/tmp/somebody", "and a set one is still the home");
    if (kept.empty()) unsetenv("HOME"); else setenv("HOME", kept.c_str(), 1);
    std::filesystem::create_directories("output/steam");
    std::ofstream("output/steam/loginusers.vdf") << "\"users\" { \"1\" { \"PersonaName\" \"Mara\" \"MostRecent\" \"1\" } }";
    check(steam_name("output/steam") == "Mara", "a real sign-in file still says who you are");
    std::filesystem::resize_file("output/steam/loginusers.vdf", 2 * 1024 * 1024);
    check(steam_name("output/steam").empty(), "a corrupt huge sign-in file cannot stall startup");
  }
  // Downstairs is 20 by 30 at 0 0. Upstairs is really right above it, but its sheet sits 40 m to the side, the stairs
  // are on a sheet at 80 and the escalator at 100.
  std::filesystem::create_directories("output");
  {
    std::ofstream f("output/two_floors.plan");
    f << R"(
zone down 0 0
zone up -40 0
zone stairs -80 0
zone moving -100 0
floor 0 0 20 30 0 0 d down
floor 40 0 60 30 4.2 4.2 d up
block 43 10 47 16.25
block 53 10 55 16.25
side 1 0
side -1 0
stair 85 10 87 17.25 0 4.2 d stairs 1
stair 83 10 85 17.25 0 4.2 d stairs 2
stair 113 10 115 17.25 0 4.2 d moving 0
belt 113 10 115 17.25 0 0.45
floor 3 10 7 11 0 0 d down
hop 3 10 7 11 80 0
twin 3 7.5 7 11 80 0
floor 83 9 87 10 0 0 d stairs
hop 83 9 87 10 -80 0
twin 83 9 87 12.5 -80 0
floor 83 17.25 87 18.25 4.2 4.2 d stairs
hop 83 17.25 87 18.25 -40 0
twin 83 14.75 87 18.25 -40 0
floor 43 16.25 47 17.25 4.2 4.2 d up
hop 43 16.25 47 17.25 40 0
twin 43 16.25 47 19.75 40 0
floor 13 10 15 11 0 0 d down
hop 13 10 15 11 100 0
twin 13 7.5 15 11 100 0
floor 113 9 115 10 0 0 d moving
hop 113 9 115 10 -100 0
twin 113 9 115 12.5 -100 0
floor 113 17.25 115 18.25 4.2 4.2 d moving
hop 113 17.25 115 18.25 -60 0
twin 113 14.75 115 18.25 -60 0
floor 53 16.25 55 17.25 4.2 4.2 d up
hop 53 16.25 55 17.25 60 0
twin 53 16.25 55 19.75 60 0
block 3 11 7 17.25
block 13 11 15 17.25
block 2.5 9.75 3 11
block 7 9.75 7.5 11
block 12.5 9.75 13 11
block 15 9.75 15.5 11
goal low 1 spot 10 2
goal high 1 spot 50 28
)";
  }
  FloorPlan plan = FloorPlan::read("output/two_floors.plan");
  // floors declared after a block have to win over it at the edges
  auto cell = [&](float x, float d) { return static_cast<size_t>(plan.cell(x, -d)); };
  const size_t low = 0, high = plan.tastes;
  std::printf("      to the top from the bottom: %.1f m by the stairs side, %.1f m by the escalator side\n", plan.left(high, cell(5, 5)), plan.left(high, cell(14, 5)));
  check(plan.left(high, cell(5, 5)) < 60 && plan.left(low, cell(45, 25)) < 70, "both floors can reach each other");
  check(std::fabs(plan.left(high, cell(85, 17.1f)) - plan.left(high, cell(45, 17.4f))) < 1, "distance carries on across an edge");
  check(plan.left(low, cell(54, 18)) > plan.left(low, cell(114, 17)) - 60 && plan.left(high, cell(114, 13)) < 25, "the escalator goes up");
  { std::ofstream f("output/two_floors.plan", std::ios::app); f << "hard 1500 1.12 4\ntrip low high\ntrip high low\ntrip low high\n"; }
  { const FloorPlan plan = FloorPlan::read("output/two_floors.plan");
  check(plan.hard.people == 1500 && plan.hard.times == 1.12f && plan.hard.extra == 4 && plan.trips == std::vector<std::pair<size_t, size_t>>{{0, 1}, {1, 0}}, "the head of the plan can say how hard it is and which trips it offers, each of them once"); }
  {
    std::ofstream f("output/two_floors.plan", std::ios::app);
    f << "trip low moon\n";
  }
  bool named = false;
  try {
    FloorPlan::read("output/two_floors.plan");
  } catch (const std::runtime_error &e) {
    named = std::string(e.what()).contains("moon");
  }
  check(named, "and a trip to a goal that is not there says which name is wrong");

  // A way out when the compass cannot be followed: it uses only the floor it is told about, it crosses
  // sheet edges, and somebody in a cell with no way on at all still gets one.
  {
    const Doors open;
    const auto no_stairs = plan.way_out(high, 5, -5, open, [&](size_t c, Spot at) { return plan.walkable(at.x, at.z) && plan.zone[c] != 2; });
    const auto from_a_wall = plan.way_out(low, 5, -11.2f, open, [&](size_t, Spot at) { return plan.walkable(at.x, at.z); });
    auto sound = [&](const std::vector<Spot> &way) {
      return !way.empty() && std::ranges::all_of(way, [&](Spot at) { return plan.walkable(at.x, at.z); });
    };
    check(sound(no_stairs) && std::ranges::none_of(no_stairs, [&](Spot at) { return plan.zone[static_cast<size_t>(plan.cell(at.x, at.z))] == 2; }) &&
              plan.left(high, static_cast<size_t>(plan.cell(no_stairs.front().x, no_stairs.front().z))) < plan.left(high, cell(5, 5)) - 5,
          "with the stairs shut, a way out goes round by the escalator side");
    check(sound(from_a_wall), "and somebody in a cell with no way on gets one too");
  }

  auto run = [&](int cores, int steps, std::vector<int> *swaps = nullptr) {
    Workers w(cores - 1);
    Crowd c;
    c.plan = &plan;
    c.kinds.assign(8, {1.1f, 20.f, 1.4f});
    c.seed = 4;
    c.add(260);
    for (int i = 0; i < steps; i++) {
      c.step(w);
      if (!swaps) continue;
      int inside = 0;
      for (size_t k = 0; k < c.x.size(); k++) inside += !plan.walkable(c.x[k], c.z[k]);
      swaps->push_back(inside);
    }
    return c;
  };
  std::vector<int> stuck;
  Crowd one = run(1, 900, &stuck), many = run(6, 900);
  check(one.x == many.x && one.z == many.z, "same crowd on one core or six");
  check(std::ranges::max(stuck) == 0, "nobody leaves the floor");
  int up = 0, on_stairs = 0, close = 0;
  for (size_t i = 0; i < one.x.size(); i++) {
    int z = plan.zone[static_cast<size_t>(plan.cell(one.x[i], one.z[i]))];
    up += z == 1, on_stairs += z > 1;
    Spot a = plan.shift_at(one.x[i], one.z[i]);
    for (size_t j = i + 1; j < one.x.size(); j++) {  // in the real station, not on the plan
      Spot b = plan.shift_at(one.x[j], one.z[j]);
      float dy = plan.height(one.x[i], one.z[i]) - plan.height(one.x[j], one.z[j]);
      close += std::fabs(dy) < .5f && std::hypot(one.x[i] + a.x - one.x[j] - b.x, one.z[i] + a.z - one.z[j] - b.z) < .25f;
    }
  }
  std::printf("      after 30 s: %d upstairs, %d on the way, %d pairs overlapping\n", up, on_stairs, close);
  check(up > 60 && up < 220 && on_stairs > 3, "people use both");
  check(close < 6, "nobody walks through anybody, even at an edge");

  // And you, on your own.
  Workers w(0);
  Crowd none;
  none.plan = &plan, none.kinds.assign(8, {1.1f, 20.f, 1.4f}), none.seed = 1, none.add(1);
  Player you;
  you.x = you.last_x = 10, you.z = you.last_z = -4, you.goal = 1;
  float highest = 0, jump = 0;
  for (int i = 0; i < 120 * 40 && plan.left(high, static_cast<size_t>(plan.cell(you.x, you.z))) > 6.5f; i++) {
    Spot a = plan.shift_at(you.x, you.z);
    float x = you.x + a.x, y = plan.height(you.x, you.z), z = you.z + a.z;
    you.notice(none, 5), you.step(none, 1);
    Spot b = plan.shift_at(you.x, you.z);
    jump = std::max(jump, std::hypot(you.x + b.x - x, plan.height(you.x, you.z) - y, you.z + b.z - z)), highest = std::max(highest, plan.height(you.x, you.z));
  }
  std::printf("      you got to %.1f m up, and never moved more than %.0f mm at once\n", highest, jump * 1000);
  check(highest > 4.1f && jump < .08f, "you can climb to the floor above, smoothly");
  // A block that is only there some days: the share is the share, the kept seeds never see it, and taking
  // it away again gives back the floor and the ways there were before, exactly.
  {
    std::filesystem::create_directories("output/rooms"), std::filesystem::create_directories("output/things/seeded");
    std::ofstream("output/rooms/seeded.plan") << "zone room 0 0\nfloor 0 0 20 10 0 0 d room\ngoal far 1 spot 19 5\n";
    std::ofstream("output/things/seeded/work.txt") << "some .3 work\nblock room 10 5 1.5\n";
    FloorPlan seeded = FloorPlan::read("output/rooms/seeded.plan");
    const std::vector<uint8_t> clear = seeded.open;
    const std::vector<float> heights = seeded.rise;
    const float was = seeded.left(0, static_cast<size_t>(seeded.cell(1, -5)));
    int days = 0;
    unsigned on = 0, off = 0;
    for (unsigned seed = 100; seed < 2100; seed++) {
      const bool there = there_today({.3f, "work"}, std::to_string(seed), seed);
      days += there;
      if (there && !on) on = seed;
      if (!there && !off) off = seed;
    }
    bool kept = true;
    for (const char *seed : {"48", "8", "5", "11", "1", "4", "14", "51", "UNIONSQ", "K7MPXR", "ABCDEF"}) kept &= !there_today({1, "work"}, seed, 12345);
    seeded.by_the_seed(std::to_string(on), on);
    const bool blocked = !seeded.walkable(10, -5) && seeded.left(0, static_cast<size_t>(seeded.cell(1, -5))) > was;
    seeded.by_the_seed(std::to_string(off), off);
    check(days > 540 && days < 660 && kept, "some .3 is there about three days in ten, and never on a kept seed");
    check(blocked && seeded.open == clear && seeded.rise == heights && seeded.left(0, static_cast<size_t>(seeded.cell(1, -5))) == was, "its block moves people that day, and the floor comes back exactly");
  }
  // A dead escalator changes no block, so it used to leave the old ways in place. The same
  // seed then depended on whichever seed had been played before it.
  {
    const float running = plan.left(high, cell(114, 13));
    plan.belt.assign(plan.belt.size(), 0);
    const bool refound = plan.by_the_seed("48", 48);
    const float dead = plan.left(high, cell(114, 13));
    check(refound && dead != running, "a dead escalator finds the ways again, blocks or no blocks");
    check(!plan.by_the_seed("48", 48), "and the same day twice does no extra work");
  }
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

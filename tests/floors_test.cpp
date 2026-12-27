// Two floors, one on top of the other, joined by a staircase and an escalator.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "player.h"

static int failures = 0;
static void check(bool ok, const char *what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what);
  failures += !ok;
}

int main() {
  // Downstairs is 20 by 30 at 0 0. Upstairs is really right above it, but its sheet sits 40 m to the side, the stairs
  // are on a sheet at 80 and the escalator at 100.
  {
    std::ofstream f("output/two_floors.plan");
    f << R"(
hard 1500 1.12 4
trip low high
trip high low
trip low high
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
  check(plan.hard.people == 1500 && plan.hard.times == 1.12f && plan.hard.extra == 4 && plan.trips == std::vector<std::pair<size_t, size_t>>{{0, 1}, {1, 0}}, "the head of the plan can say how hard it is and which trips it offers, each of them once");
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
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

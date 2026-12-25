// Runs whole trips with nobody at the keys and nothing on the screen.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "run.h"

static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}

int main() {
  const std::string file = "resources/rooms/new_york.plan";
  FloorPlan plan = FloorPlan::read(file);
  const std::vector<PersonKind> kinds(8, {1.1f, 20.f, 1.4f});
  Workers seven(7), none(0);
  auto start = [&](unsigned seed, Workers &w) {
    Run r;
    r.begin(plan, file, kinds, seed, 600, .16f, {}, w);
    return r;
  };
  auto play = [&](Run &r, Workers &w, float seconds) {
    while (r.trip.clock < seconds && r.trip.state < Trip::MADE_IT) r.step(w);
  };

  int made = 0;
  float slowest = 0;
  for (unsigned seed = 1; seed <= 12; seed++) {
    Run r = start(seed, seven);
    play(r, seven, 240);
    made += r.trip.state == Trip::MADE_IT, slowest = std::max(slowest, r.trip.time);
  }
  std::printf("      %d of 12 trips finished, slowest %.0f s\n", made, slowest);
  check(made == 12, "every trip can be finished");

  Run one = start(5, seven), other = start(5, none);
  Run again = one;
  play(one, seven, 240), play(other, none, 240), play(again, seven, 240);
  check(one.trip.time == other.trip.time && one.crowd.x == other.crowd.x, "same trip, same run, however many cores");
  check(one.trip.time == again.trip.time && one.you.hits == again.you.hits && one.crowd.z == again.crowd.z, "starting again gives the same run");

  // Walking into the bar without tapping stops you, and tapping gets you through.
  auto walk_at_gate = [&](bool tap) {
    Run r = start(1, seven);
    r.crowd.clear(), r.crowd.add(1, 0), r.trip.state = Trip::WALKING, r.you.alone = false;
    Spot g = plan.gates[7];
    r.you.x = r.you.last_x = g.x, r.you.z = r.you.last_z = g.z + 2.6f, r.you.yaw = PI_F;
    for (int i = 0; i < 360; i++) r.you.keys = {1, 0, false, tap && std::fabs(r.you.z - g.z) < 1}, r.step(seven);
    return g.z - r.you.z;
  };
  check(walk_at_gate(false) < 0, "the gate stops you if you do not tap");
  check(walk_at_gate(true) > 1, "tapping lets you through");
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

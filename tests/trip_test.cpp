// Runs whole trips through Union Sq with nobody at the keys and nothing on the screen.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "run.h"
#include <chrono>
#include <map>

static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}

// Follow every arrow for a few steps: the train it promises has to get closer.
static void check_signs(const FloorPlan &plan, const std::string &file) {
  std::ifstream in(file);
  int signs = 0, lies = 0;
  for (std::string line; std::getline(in, line);) {
    std::istringstream l(line);
    std::string word, arrow, to;
    float x, d, fx, fd;
    l >> word >> x >> d >> fx >> fd >> arrow >> to;
    if (word != "sign") continue;
    signs++;
    const float ahead = std::atan2(fx, -fd), turn = arrow == "left" ? 90 : arrow == "right" ? -90 : arrow == "up_left" ? 45 : arrow == "up_right" ? -45 : 0, a = ahead + turn * PI_F / 180;
    float best = -99;
    for (size_t g = 0; g < plan.goals.size(); g++) {
      const Goal &goal = plan.goals[g];
      if (goal.train < 0 || !(to + ",").contains(Trip::platform(plan.trains[static_cast<size_t>(goal.train)]) + ",")) continue;
      auto far = [&](float px, float pz) { return plan.left(g * plan.tastes, static_cast<size_t>(plan.cell(px, pz))); };
      float from = far(x, -d);
      float px = x, pz = -d;
      for (int i = 0; i < 28; i++) {
        px += std::sin(a) * .25f, pz += std::cos(a) * .25f;
        if (uint8_t k = plan.hop[static_cast<size_t>(plan.cell(px, pz))]) px += plan.hops[k].x, pz += plan.hops[k].z;
        if (plan.walkable(px, pz)) best = std::max(best, from - far(px, pz));
      }
    }
    if (best > .8f) continue;
    Spot s = plan.shift_at(x, -d);
    std::printf("      sign at %.1f, %.1f (%s) pointing %s to %s: %.1f m closer\n", x + s.x, d - s.z, plan.zones[plan.zone[static_cast<size_t>(plan.cell(x, -d))]].c_str(), arrow.c_str(), to.c_str(), best), lies++;
  }
  check(signs > 40 && lies == 0, std::format("all {} arrows lead to the trains they promise", signs));
}

int main() {
  const std::string file = "resources/rooms/union_sq.plan";
  auto t = std::chrono::steady_clock::now();
  FloorPlan plan = FloorPlan::read(file);
  std::printf("      %d x %d cells, %zu zones, read in %.1f s\n", plan.w, plan.h, plan.zones.size(), std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count());
  const std::vector<PersonKind> kinds(8, {1.1f, 20.f, 1.4f});
  Workers seven(7), none(0);
  auto start = [&](unsigned seed, Workers &w) {
    Run r;
    r.begin(plan, kinds, seed, 1700, .16f, {}, w);
    return r;
  };
  auto play = [&](Run &r, Workers &w, float seconds) {
    while (r.trip.clock < seconds && r.trip.state < Trip::MADE_IT) r.step(w);
  };

  // Every train can be reached from every other, without going out and paying again.
  float longest = 0;
  bool all = true;
  for (const Berth &a : plan.trains)
    for (size_t g = 0; g < plan.goals.size(); g++) {
      Spot d = a.doors[a.doors.size() / 2];
      float left = plan.left(g * plan.tastes, static_cast<size_t>(plan.cell(d.x, d.z)));
      all &= left < 600, longest = std::max(longest, left);
    }
  check(all, std::format("every train leads to every other, {:.0f} m at the most", longest));
  check_signs(plan, file);

  int made = 0, hits = 0;
  float slowest = 0;
  double same = 0, other = 0, n = 0, held = 0;
  for (unsigned seed = 1; seed <= 16; seed++) {
    Run r = start(seed, seven);
    int k = 0;
    while (r.trip.clock < 300 && r.trip.state < Trip::MADE_IT) {
      r.step(seven);
      if (r.trip.state != Trip::WALKING || ++k % 12) continue;
      // how it feels: people close ahead of you, going your way or coming at you
      float a = static_cast<float>(plan.way(static_cast<size_t>(r.you.goal) * plan.tastes, r.here())) / 254.f * 2 * PI_F, hx = std::sin(a), hz = std::cos(a);
      for (size_t i = 0; i < r.crowd.x.size(); i++) {
        float dx = r.crowd.x[i] - r.you.x, dz = r.crowd.z[i] - r.you.z, d = std::hypot(dx, dz), v = std::hypot(r.crowd.vx[i], r.crowd.vz[i]);
        if (d > 6 || d < .1f || (dx * hx + dz * hz) / d < .64f || v < .2f) continue;
        ((r.crowd.vx[i] * hx + r.crowd.vz[i] * hz) / v > .5f ? same : other)++;
      }
      n++, held += std::hypot(r.you.vx, r.you.vz) < 1.2f;
    }
    std::printf("      trip %2u  %-20s to %-22s shortest %3.0f s, took %3.0f s%s, %d hits%s\n", seed, plan.goals[r.trip.from].name.c_str(), (r.trip.boards < 0 ? "" : plan.trains[static_cast<size_t>(r.trip.boards)].services[static_cast<size_t>(r.trip.want)].letter + " " ).append(plan.goals[r.trip.to].name).c_str(), r.trip.best, r.trip.time, r.trip.missed ? " after missing it" : "", r.you.hits, r.trip.state == Trip::MADE_IT ? "" : "  NOT FINISHED");
    made += r.trip.state == Trip::MADE_IT, slowest = std::max(slowest, r.trip.time), hits += r.you.hits;
  }
  std::printf("      %.1f people close ahead going your way (it was 7.3 in the first version), %.1f coming at you, held up %.0f%% of the time\n", same / n, other / n, 100 * held / n);
  check(made == 16, "every trip can be finished");
  check(same / n < 5.9, "a fifth fewer people going your way");

  Run one = start(5, seven), two = start(5, none);
  Run again = one;
  play(one, seven, 60), play(two, none, 60), play(again, seven, 60);
  check(one.you.x == two.you.x && one.crowd.x == two.crowd.x, "same trip, same run, however many cores");
  check(one.you.x == again.you.x && one.you.hits == again.you.hits && one.crowd.z == again.crowd.z, "starting again gives the same run");
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

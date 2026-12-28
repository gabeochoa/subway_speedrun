// Checks the crowd without drawing anything. Seeds, ghosts and the daily all depend on the first check.
#include "crowd.h"
#include <bit>
#include <cstdio>
#include <filesystem>
#include <map>

static FloorPlan hall() {
  FloorPlan f(-2, -62, 92, 2);
  f.fill(0, -60, 90, 0, 1);
  for (float x = 3.75f; x < 90; x += 7.5f)
    for (float z = -3.75f; z > -60; z -= 7.5f) f.fill(x - .5f, z - .5f, x + .5f, z + .5f, 0);
  for (Spot e : {Spot{4, -4}, {86, -4}, {4, -56}, {86, -56}, {45, -1}, {45, -59}}) f.goals.push_back({"door", 1, {e}, -1});
  f.finish();
  return f;
}

static Crowd run(const FloorPlan &plan, int cores, int people, unsigned seed, int steps) {
  Workers w(cores - 1);
  Crowd c;
  c.plan = &plan;
  c.kinds.assign(8, {1.1f, 20.f, 1.4f});
  c.seed = seed;
  c.add(people);
  for (int i = 0; i < steps; i++) {
    c.player = {45.f + static_cast<float>(i) * .02f, -30.f, .6f, 0, true};
    c.step(w);
  }
  return c;
}

static int failures = 0;
static void check(bool ok, const char *what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what);
  failures += !ok;
}

// The bodies are not the crowd. A seed draws the kinds it always drew, by their place in people.txt, and
// another body for a kind has to move exactly like it or the feet would slide and the phone would miss the hand.
static void bodies() {
  struct Listed { std::string name, stands_for; float share = 0; };
  std::vector<Listed> listed;
  for (std::ifstream in("resources/people/people.txt"); in;) {
    std::string line;
    std::getline(in, line);
    std::istringstream words(line.substr(0, line.find('#')));
    if (Listed one; words >> one.name) words >> one.stands_for >> one.share, listed.push_back(one);
  }
  std::string kinds;
  std::map<std::string, std::array<float, 3>> measures;
  bool whole = true;
  for (const Listed &one : listed) {
    if (one.stands_for.empty()) kinds += one.name + " ";
    for (const char *end : {".person", ".clothes", ".sitting", ".playing", ".tex"}) whole &= std::filesystem::exists("resources/people/" + one.name + end);
    std::ifstream f("resources/people/" + one.name + ".person", std::ios::binary);
    f.seekg(24), f.read(reinterpret_cast<char *>(measures[one.name].data()), 12);
  }
  check(kinds == "Business_Female_01 Business_Female_02 Business_Female_04 Business_Male_01 Business_Male_02 Business_Male_05 Business_Male_07 Delivery_Male_01 Female_Adult_02 Female_Adult_04 Female_Adult_05 Female_Adult_06 Female_Adult_07 Female_Adult_09 Female_Adult_11 Female_Adult_12 Female_Adult_13 Female_Adult_14 Female_Adult_15 Female_Adult_17 Male_Adult_02 Male_Adult_03 Male_Adult_04 Male_Adult_05 Male_Adult_06 Male_Adult_07 Male_Adult_08 Male_Adult_09 Male_Adult_10 Male_Adult_11 Male_Adult_12 Male_Adult_13 Male_Adult_17 Male_Adult_18 Male_Adult_20 ",
        "a seed still draws the same 35 kinds, in the same places");
  std::map<std::string, float> shares;
  bool same = true;
  for (const Listed &one : listed)
    if (!one.stands_for.empty() && one.stands_for != "nobody") same &= measures[one.name] == measures[one.stands_for] && one.share > 0, shares[one.stands_for] += one.share;
  for (const auto &[kind, share] : shares) same &= share <= 1;
  check(same, "and every other body walks, stands and strides exactly like its kind");
  check(whole, "and everybody has a body, clothes, a seat, an instrument and a photo");
}

int main() {
  bodies();
  {
    Workers w(7);
    std::vector<int> ran(5000);
    for (int job = 0; job < 20000; job++) {
      int n = 1 + job * 37 % 5000, chunk = 1 + job * 13 % 60;
      w.each(n, chunk, [&](int a, int b) { for (int i = a; i < b; i++) ran[static_cast<size_t>(i)]++; });
    }
    std::vector<int> should(5000);
    for (int job = 0; job < 20000; job++)
      for (int i = 0; i < 1 + job * 37 % 5000; i++) should[static_cast<size_t>(i)]++;
    check(ran == should, "every piece of work runs exactly once");
  }
  FloorPlan plan = hall();
  Crowd one = run(plan, 1, 6000, 7, 300), many = run(plan, 8, 6000, 7, 300), other = run(plan, 8, 6000, 8, 300);
  check(one.x == many.x && one.z == many.z && one.yaw == many.yaw && one.phase == many.phase, "same seed, same crowd, on one core or eight");
  check(one.x != other.x, "another seed, another crowd");

  // A build that rounds in its own way ends up with another crowd, and a seed has to be the same for everybody. If you changed
  // how people walk this number changes, and so does every best run there is.
  const Crowd here = run(plan, 8, 1200, 7, 600);
  uint32_t all = 0;
  for (size_t i = 0; i < here.x.size(); i++) all += Crowd::scramble(std::bit_cast<uint32_t>(here.x[i]) ^ Crowd::scramble(std::bit_cast<uint32_t>(here.z[i]) + here.dice[i]));
  std::printf("      the crowd after 20 seconds: %08x\n", all);
  check(all == 0x81175864, "and the same crowd on every computer");
  double off = 0;
  for (int k = -4000; k <= 4000; k++) {
    const double a = k * .0137;
    off = std::max({off, std::fabs(exact::sin(a) - std::sin(a)), std::fabs(exact::cos(a) - std::cos(a)), std::fabs(exact::atan2(std::sin(a) * k, std::cos(a) * k) - std::atan2(std::sin(a) * k, std::cos(a) * k)), std::fabs(exact::exp(-std::fabs(a)) - std::exp(-std::fabs(a)))});
  }
  check(off < 2e-7, "our own sine and the rest are as good as the system's");

  Crowd copy = one;
  Workers w(7);
  for (int i = 0; i < 60; i++) one.step(w), copy.step(w);
  check(one.x == copy.x && one.z == copy.z, "a copied crowd carries on the same way, so a restart is exact");

  int outside = 0, touching = 0, bad = 0;
  double walked = 0;
  for (size_t i = 0; i < many.x.size(); i++) {
    outside += !plan.walkable(many.x[i], many.z[i]);
    bad += !std::isfinite(many.x[i]) || !std::isfinite(many.yaw[i]);
    walked += std::hypot(many.vx[i], many.vz[i]);
    for (size_t j = i + 1; j < many.x.size(); j++) touching += std::hypot(many.x[i] - many.x[j], many.z[i] - many.z[j]) < .25f;
  }
  std::printf("      %d inside a wall, %d pairs overlapping, average speed %.2f m/s\n", outside, touching, walked / static_cast<double>(many.x.size()));
  check(outside == 0 && bad == 0, "nobody ends up inside a wall");
  check(touching < 60, "people do not walk through each other");
  check(walked / static_cast<double>(many.x.size()) > .6, "the crowd keeps moving");
  // Friends stay level with each other, a shoulder apart, as long as there is room for it.
  const Crowd c = run(plan, 8, 1200, 7, 500);
  int pairs = 0, level = 0;
  for (size_t i = 0; i < c.x.size(); i++)
    for (size_t j = i + 1; c.group[i] && j < c.x.size(); j++) {
      if (c.group[i] != c.group[j]) continue;
      const float a = static_cast<float>(plan.way(c.route(i, c.goal[i]), static_cast<size_t>(plan.cell(c.x[i], c.z[i])))) / 254 * 2 * PI_F, dx = c.x[j] - c.x[i], dz = c.z[j] - c.z[i];
      pairs++, level += std::fabs(dx * std::sin(a) + dz * std::cos(a)) < .5f && std::fabs(dx * std::cos(a) - dz * std::sin(a)) < 1.8f;
    }
  std::printf("      %d of %d pairs of friends are side by side\n", level, pairs);
  check(level * 2 > pairs, "most friends walk side by side");
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

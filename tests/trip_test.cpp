// Runs whole trips through Union Sq with nobody at the keys and nothing on the screen.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "test_home.h"
#include "perfect.h"
#include "seed.h"
#include "tape.h"
#include <chrono>
#include <deque>
#include <queue>
#include <map>
#include <set>

static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}

// Follow every arrow for a few steps: what it promises has to get closer. Most arrows name a platform or a
// way out, and the plan already knows how far those are. A signplace line names somewhere nobody takes a trip
// to, like the closed Bryant Park gate, so the test walks the floor out from it here.
static void check_signs(const FloorPlan &plan, const std::string &file) {
  std::map<std::string, std::vector<float>> places;
  {
    std::ifstream in(file);
    for (std::string line; std::getline(in, line);) {
      std::istringstream l(line);
      std::string word, name;
      float x, d;
      l >> word >> name >> x >> d;
      if (word != "signplace") continue;
      std::vector<float> far(plan.cells(), FloorPlan::LOST);
      std::deque<int> queue{plan.cell(x, -d)};
      far[static_cast<size_t>(queue.front())] = 0;
      std::map<int, std::vector<int>> hops_into;
      for (size_t c = 0; c < plan.cells(); c++)
        if (plan.hop[c]) hops_into[static_cast<int>(c) + plan.hops[plan.hop[c]].cells].push_back(static_cast<int>(c));
      while (!queue.empty()) {
        int c = queue.front();
        queue.pop_front();
        auto reach = [&](int n, float step) {
          if (n < 0 || n >= static_cast<int>(plan.cells()) || !plan.open[static_cast<size_t>(n)] || far[static_cast<size_t>(n)] <= far[static_cast<size_t>(c)] + step) return;
          far[static_cast<size_t>(n)] = far[static_cast<size_t>(c)] + step, step ? queue.push_back(n) : queue.push_front(n);
        };
        for (int n : {c - 1, c + 1, c - plan.w, c + plan.w})
          if (std::abs(n % plan.w - c % plan.w) <= 1) reach(n, FloorPlan::CELL);
        for (int n : hops_into[c]) reach(n, 0);
      }
      places[name] = std::move(far);
    }
  }
  std::ifstream in(file);
  int signs = 0, lies = 0;
  for (std::string line; std::getline(in, line);) {
    std::istringstream l(line);
    std::string word, arrow, to;
    float x, d, fx, fd;
    l >> word >> x >> d >> fx >> fd >> arrow >> to;
    if (word != "sign") continue;
    signs++;
    // Every place an arrow names gets checked on its own. This used to keep one best
    // score across every destination, so a board could be right about the 1 2 3 and
    // wrong about the shuttle and still pass.
    //
    // Following an arrow means walking the floor. The reader commits to the arrow
    // for a couple of metres, then walks round columns and with the corridor the
    // way a person does, without coming back behind the sign. The old straight
    // line scored floor on the far side of walls and stopped dead at a column,
    // which said more about the line than about the sign.
    const float ahead = std::atan2(fx, -fd), turn = arrow == "left" ? 90 : arrow == "right" ? -90 : arrow == "up_left" ? 45 : arrow == "up_right" ? -45 : arrow == "uturn" ? 180 : 0, a = ahead + turn * PI_F / 180;
    std::vector<std::string> named;
    for (size_t i = 0; i < to.size();) {
      size_t j = to.find(',', i);
      named.push_back(to.substr(i, j - i));
      if (j == std::string::npos) break;
      i = j + 1;
    }
    for (const std::string &want : named) {
      float best = -99;
      auto follow = [&](auto far) {
        // A reader can stand anywhere under a board several metres wide, not only on its exact centre,
        // where an escalator bank or a column row is often what is standing there.
        for (float aside : {-1.2f, -.6f, 0.f, .6f, 1.2f}) {
          // The sign spot is just in front of the face, where a stair hole or a fence can be.
          // A person reads it on the way in, so take the first floor back along that approach
          // that can actually follow the arrow. This only finds the reader; the 3 m bar stays.
          float sx = 0, sz = 0, px = 0, pz = 0;
          int seed = -1;
          for (float back = 0; back <= 6.f && seed < 0; back += .25f) {
            sx = x + std::cos(ahead) * aside - std::sin(ahead) * back, sz = -d - std::sin(ahead) * aside - std::cos(ahead) * back;
            if (!plan.walkable(sx, sz)) continue;
            px = sx, pz = sz;
            int gap = 0;
            for (int i = 0; i < 10; i++) {
              px += std::sin(a) * .25f, pz += std::cos(a) * .25f;
              if (uint8_t k = plan.hop[static_cast<size_t>(plan.cell(px, pz))]) px += plan.hops[k].x, pz += plan.hops[k].z;
              if (!plan.walkable(px, pz)) { if (++gap > 4) break; continue; }
              gap = 0, seed = plan.cell(px, pz);
            }
          }
          if (seed < 0) continue;
          const float from = far(sx, sz);
          std::map<int, float> seen{{seed, 0}};
          std::deque<int> queue{seed};
          const bool hopped = std::abs(px - sx) > 10 || std::abs(pz - sz) > 10;
          while (!queue.empty()) {
            int c = queue.front(); queue.pop_front();
            const float cx = plan.x0 + (static_cast<float>(c % plan.w) + .5f) * FloorPlan::CELL, cz = plan.z0 + (static_cast<float>(c / plan.w) + .5f) * FloorPlan::CELL;
            best = std::max(best, from - far(cx, cz));
            if (seen[c] >= 14) continue;
            std::vector<int> next{c - 1, c + 1, c - plan.w, c + plan.w};
            if (uint8_t k = plan.hop[static_cast<size_t>(c)]) next.push_back(c + plan.hops[k].cells);
            for (int n : next) {
              if (n < 0 || n >= static_cast<int>(plan.cells()) || !plan.open[static_cast<size_t>(n)] || seen.contains(n)) continue;
              if (std::abs(n - c) == 1 && n / plan.w != c / plan.w) continue;
              const float nx = plan.x0 + (static_cast<float>(n % plan.w) + .5f) * FloorPlan::CELL, nz = plan.z0 + (static_cast<float>(n / plan.w) + .5f) * FloorPlan::CELL;
              // No coming back behind the sign, unless a stair has put you on another sheet.
              if (!hopped && std::abs(nx - sx) < 10 && std::abs(nz - sz) < 10 && (nx - sx) * std::sin(a) + (nz - sz) * std::cos(a) < -1) continue;
              seen[n] = seen[c] + FloorPlan::CELL, queue.push_back(n);
            }
          }
        }
      };
      for (auto &[name, far] : places) if (name == want) follow([&](float px, float pz) { return far[static_cast<size_t>(plan.cell(px, pz))]; });
      for (size_t g = 0; g < plan.goals.size(); g++) {
        const Goal &goal = plan.goals[g];
        std::string platform = goal.train < 0 ? goal.name : Trip::platform(plan.trains[static_cast<size_t>(goal.train)]);
        bool named_goal = false;
        for (size_t i = 0; i < want.size();) {  // a plus is any of a named set, like the 14 St & 4 Av stairs
          const size_t j = want.find('+', i);
          const std::string one = want.substr(i, j - i);
          named_goal |= one == platform || one == goal.name || (one == "exit" && goal.train < 0);
          if (j == std::string::npos) break;
          i = j + 1;
        }
        if (!named_goal) continue;
        follow([&](float px, float pz) { return plan.left(g * plan.tastes, static_cast<size_t>(plan.cell(px, pz))); });
      }
      if (best > 3.f) continue;
      Spot s = plan.shift_at(x, -d);
      std::printf("      sign at %.1f, %.1f [plan %.3f, %.3f] (%s) pointing %s to %s: %.2f m closer\n", x + s.x, d - s.z, x, d, plan.zones[plan.zone[static_cast<size_t>(plan.cell(x, -d))]].c_str(), arrow.c_str(), want.c_str(), best), lies++;
    }
  }
  check(signs > 40 && lies == 0, std::format("all {} arrows lead where they promise", signs));
}

static void check_sign_faces(const std::string &file) {
  std::ifstream in(file); int faces=0, black=0, unsworn=0;
  for (std::string line; std::getline(in,line);) { std::istringstream l(line); std::string w,kind,era,zone,tag,claims,arrows,sworn; float n[8]; l>>w; if(w!="boardface")continue; for(float &x:n)l>>x; l>>kind>>era>>zone>>tag>>claims>>arrows>>sworn; faces++; black+=era=="black"; unsworn+=arrows!="-"&&claims!="-"&&sworn=="-"; }
  if (!faces) return;
  check(black==0, std::format("no hanging sign has a black back ({} do)",black));
  check(unsworn==0, std::format("every arrow face with a train or Exit on it promises somewhere ({} don't)",unsworn));
}

// Two kinds of train that take turns on one track: every door lets you on and off while it is open, and is a wall when it is not.
static void check_turns(const FloorPlan &plan) {
  int doors = 0, bad = 0;
  for (size_t t = 0; t < plan.trains.size(); t++) {
    const Berth &b = plan.trains[t];
    if (b.shares < 0) continue;
    for (Spot d : b.doors) {
      const Spot out = b.out(d);
      auto walk = [&](Spot at, float way, const Doors &now) {
        for (int i = 0; i < 40; i++) {
          const float x = at.x + out.x * way * .05f, z = at.z + out.z * way * .05f;
          if (!plan.walkable(x, z, now)) break;
          at = {x, z};
          if (const uint8_t k = plan.hop_at(static_cast<size_t>(plan.cell(x, z)), now)) at.x += plan.hops[k].x, at.z += plan.hops[k].z;
        }
        return at;
      };
      auto train_at = [&](Spot at) { return static_cast<int>(plan.car[plan.zone[static_cast<size_t>(plan.cell(at.x, at.z))]]); };
      Doors shut, mine, other;
      shut.shut.fill(true), mine.shut.fill(true), other.shut.fill(true);
      mine.shut[t] = false, other.shut[static_cast<size_t>(b.shares)] = false;
      const Spot platform{d.x + b.home.x + out.x * .6f, d.z + b.home.z + out.z * .6f}, aboard = walk(platform, -1, mine);
      bad += train_at(walk(platform, -1, shut)) >= 0 || train_at(walk(platform, -1, other)) == static_cast<int>(t) || train_at(aboard) != static_cast<int>(t) || train_at(walk(aboard, 1, mine)) >= 0;
      doors++;
    }
  }
  check((doors == 0 || doors > 100) && bad == 0, std::format("all {} doors of the trains that share a track work, and only when they are open", doors));
}

// Watches everybody for five minutes: do they get where they are going, and does each kind of person act like it?
static void check_people(const FloorPlan &plan, Run r, Workers &cores) {
  struct Life { uint8_t who, goal; bool wrong; };
  double busy_right = 0, busy = 0, quiet_right = 0, quiet = 0;  // on the stairs, on the right half of them
  struct Tally { double people = 0, made_it = 0, wrong_turns = 0, seconds = 0, still = 0, metres = 0, walking = 0; };
  std::array<Tally, PERSONAS.size()> by{};
  std::map<float, Life> life;  // luck is as good as a name
  auto riding = [&](size_t i) { return static_cast<int>(plan.car[plan.zone[static_cast<size_t>(plan.cell(r.crowd.x[i], r.crowd.z[i]))]]); };
  struct Stop { std::map<float, int> then; std::vector<int> off; int on = 0; bool open = false; };
  std::vector<Stop> stops(plan.trains.size());
  int visits = 0, fewest_on = 999, fewest_off = 999, cars = 0, cars_off = 0;
  r.you.alone = false;
  for (const Goal &g : plan.goals)  // you stay out of it, up on the street
    if (g.train < 0) r.you.x = r.you.last_x = g.spots[0].x, r.you.z = r.you.last_z = g.spots[0].z;
  for (int t = 0; t < 300 * 30; t++) {
    r.trip.state = Trip::WALKING;
    r.tick(Crowd::TICK, cores);
    const Crowd &c = r.crowd;
    if (t == 0)
      for (size_t i = 0; i < c.x.size(); i++)
        if (riding(i) < 0) life[c.luck[i]] = {c.who[i], c.goal[i], false}, by[c.who[i]].people++;
    for (size_t i = 0; i < c.x.size(); i++) {
      auto it = life.find(c.luck[i]);
      if (it == life.end()) continue;
      Tally &q = by[c.who[i]];
      if (plan.goals[c.goal[i]].train >= 0 && riding(i) == plan.goals[c.goal[i]].train && !plan.door[static_cast<size_t>(plan.cell(c.x[i], c.z[i]))]) {
        q.made_it++, life.erase(it);
        continue;
      }
      const bool wrong = c.heading[i] != c.goal[i];
      q.wrong_turns += wrong && !it->second.wrong, it->second.wrong = wrong;
      const float speed = std::hypot(c.vx[i], c.vz[i]);
      q.seconds += Crowd::TICK, q.still += c.pause[i] > 0 ? Crowd::TICK : 0;
      if (speed > .3f && !plan.steep[static_cast<size_t>(plan.cell(c.x[i], c.z[i]))]) q.metres += speed, q.walking++;
    }
    for (size_t i = 0; t % 10 == 0 && i < c.x.size(); i++) {
      const size_t cell = static_cast<size_t>(plan.cell(c.x[i], c.z[i]));
      const float along = plan.keeps_right(cell, c.vx[i], c.vz[i]);
      if (!plan.steep[cell] || std::fabs(along) < .2f) continue;
      if (c.packed[i] > .5f) busy++, busy_right += along > 0;
      if (c.packed[i] < .15f) quiet++, quiet_right += along > 0;
    }
    for (size_t k = 0; k < plan.trains.size(); k++) {
      const Berth &b = plan.trains[k];
      Stop &s = stops[k];
      auto car_of = [&](size_t i) { return static_cast<size_t>(std::clamp(static_cast<int>(b.how_far({c.x[i], c.z[i]}) / plan.cars[static_cast<size_t>(b.car)].pitch), 0, b.cars - 1)); };
      if (t == 0) {
        s.open = !r.crowd.doors.shut[k];  // half way through a stop, so it does not count
      } else if (!r.crowd.doors.shut[k] && !s.open) {
        s = {{}, std::vector<int>(static_cast<size_t>(b.cars)), 0, true};
        for (size_t i = 0; i < c.x.size(); i++)
          if (riding(i) == static_cast<int>(k)) s.then[c.luck[i]] = static_cast<int>(car_of(i));
      } else if (r.crowd.doors.shut[k] && s.open) {
        s.open = false;
        if (s.off.empty()) continue;
        for (size_t i = 0; i < c.x.size(); i++)
          if (riding(i) == static_cast<int>(k) && !s.then.erase(c.luck[i])) s.on++;
        for (auto &[name, car] : s.then) s.off[static_cast<size_t>(car)]++;
        visits++, fewest_on = std::min(fewest_on, s.on), fewest_off = std::min(fewest_off, static_cast<int>(s.then.size())), cars += b.cars;
        for (int off : s.off) cars_off += off > 0;
      }
    }
    if (t % 30) continue;  // whoever is nowhere to be found went up to the street
    std::map<float, bool> here;
    for (float name : c.luck) here[name] = true;
    std::erase_if(life, [&](auto &l) { return !here.contains(l.first) && (by[l.second.who].made_it++, true); });
  }
  Tally all;
  for (size_t w = 0; w < by.size(); w++) {
    const Tally &q = by[w];
    std::printf("      %-15s %4.0f people, %3.0f%% got there, %.2f wrong turns each, standing around %2.0f%% of the time, %.2f m/s\n", PERSONAS[w].name, q.people, 100 * q.made_it / q.people, q.wrong_turns / q.people, 100 * q.still / q.seconds, q.metres / q.walking);
    all.people += q.people, all.made_it += q.made_it;
  }
  std::printf("      %d trains stopped. At the quietest one %d people got on and %d got off, and somebody got off %d of %d cars\n", visits, fewest_on, fewest_off, cars_off, cars);
  std::printf("      on quiet stairs %.0f%% are on the right half, on busy ones %.0f%%\n", 100 * quiet_right / quiet, 100 * busy_right / busy);
  check(busy > 0 && quiet > 0 && busy_right > .92 * busy && busy_right / busy > quiet_right / quiet + .03, "the busier the stairs, the more everybody keeps right");
  check(visits > 0 && cars > 0 && fewest_on >= 5 && fewest_off >= 5 && cars_off >= .98 * cars, "people get on and off every train, and off nearly every car");
  check(all.people > 0 && all.made_it > .95 * all.people, "people get where they are going");
  const Tally &local = by[LOCAL], &tourist = by[TOURIST];
  check(tourist.wrong_turns / tourist.people > 5 * local.wrong_turns / local.people && tourist.still / tourist.seconds > 3 * local.still / local.seconds && tourist.metres / tourist.walking < .85 * local.metres / local.walking, "tourists get lost, stop and dawdle. Locals do not");
}

// Nobody waits for a train on top of its doors, and nobody gets into a train whose doors are shut. The
// route to a seat still reads ten or fifteen at the lip of the platform, so waiting on that number alone
// left most of the crowd standing on the yellow strip, and the way out they found after three seconds of
// getting nowhere took some of them through the closed doors and onto the tracks.
static void check_platform_edge(const FloorPlan &plan, const std::string &name, Workers &cores) {
  int crossed = 0, at_the_doors = 0, samples = 0, trips = 0;
  for (unsigned n = 1; trips < (name == "fulton_st" ? 6 : 2); n++) {  // Fulton has quiet down banks; two trips can catch only the people who keep left
    const Seed made = name == "fulton_st" ? Seed::hard_seed(n) : Seed(std::to_string(n));
    if (made.station() != name) continue;
    const unsigned seed = made.number();
    trips++;
    Run r;
    r.begin(plan, std::vector<PersonKind>(8, {1.1f, 20.f, 1.4f}), seed, plan.hard.people ? plan.hard.people : 1200, {}, cores);
    r.you.alone = false;
    for (const Goal &g : plan.goals)
      if (g.train < 0) r.you.x = r.you.last_x = g.spots[0].x, r.you.z = r.you.last_z = g.spots[0].z;
    struct Was { uint32_t dice = 0; int place = -1, car = -2; bool door = false, onto = false; };
    std::vector<Was> was(r.crowd.x.size());
    // Doors closing on somebody in the doorway is the station working, so the seconds round a departure do not count.
    auto shut_for_a_while = [&](int t) {
      if (t < 0 || !r.crowd.doors.shut[static_cast<size_t>(t)]) return false;
      for (const Train::Visit &v : r.trip.trains[static_cast<size_t>(t)].visits)
        if (r.trip.clock > v.leaves - 5 && r.trip.clock < v.leaves + 2) return false;
      return true;
    };
    for (int t = 0; r.trip.clock < 150; t++) {
      r.trip.state = Trip::WALKING;
      r.tick(Crowd::TICK, cores);
      if (r.trip.clock < 0) continue;
      const Crowd &c = r.crowd;
      for (size_t i = 0; i < c.x.size(); i++) {
        const size_t cell = static_cast<size_t>(plan.cell(c.x[i], c.z[i]));
        const int car = plan.car[plan.zone[cell]];
        const bool door = plan.door[cell], onto = plan.onto[cell][0];
        if (was[i].dice == c.dice[i] && was[i].place == c.place[i] && was[i].car != -2) {
          crossed += door && !was[i].door && shut_for_a_while(plan.door[cell] - 1);
          crossed += onto && !was[i].onto && !plan.leads_into(cell, c.doors) && shut_for_a_while(plan.onto[cell][0] - 1);
          crossed += was[i].car < 0 && car >= 0 && shut_for_a_while(car);
        }
        was[i] = {c.dice[i], c.place[i], car, door, onto};
        const int bound = plan.goals[c.goal[i]].train;
        if (t % 30 || car >= 0 || bound < 0 || !c.doors.shut[static_cast<size_t>(bound)] || std::hypot(c.vx[i], c.vz[i]) > .15f) continue;
        const Berth &b = plan.trains[static_cast<size_t>(bound)];
        float nearest = 1e9f;
        for (Spot d : b.doors) nearest = std::min(nearest, std::hypot(c.x[i] - d.x - b.home.x, c.z[i] - d.z - b.home.z));
        at_the_doors += nearest < .55f;
      }
      samples += t % 30 == 0;
    }
  }
  std::printf("      %s: %d steps through shut doors or onto the tracks, %.2f people standing on a closed door at a time\n", name.c_str(), crossed, static_cast<double>(at_the_doors) / samples);
  check(crossed == 0, std::format("{}: nobody walks into a train that is not boarding, or onto its tracks", name));
  check(at_the_doors < samples, std::format("{}: people wait back from the yellow strip, not on the doors", name));
}

// You cannot walk onto the tracks. Every door in the station, with every train's doors shut, walked at head
// on and at an angle and held there: the slide along the edge is fine, and the slow squeeze through a gap
// with floor behind it is not, because beside a few sills on the curves that floor was the inside of a car.
static void check_you_at_the_edge(const FloorPlan &plan, const std::string &name) {
  Crowd c;
  c.plan = &plan, c.doors.shut.fill(true);
  int tries = 0, through = 0;
  for (const Berth &b : plan.trains)
    for (Spot d : b.doors)
      for (float deg : {0.f, 30.f, -45.f}) {
        const Spot out = b.out(d);
        Player you;
        you.alone = false, you.x = you.last_x = d.x + b.home.x + out.x * 2.2f, you.z = you.last_z = d.z + b.home.z + out.z * 2.2f;
        if (!c.walkable(you.x, you.z)) continue;
        you.yaw = exact::atan2(-out.x, -out.z) + deg * PI_F / 180, you.keys = {1, 0, false, false};
        tries++;
        bool bad = false;
        for (int k = 0; k < 6 * 120; k++) {
          you.step(c, 1);
          const size_t cell = static_cast<size_t>(plan.cell(you.x, you.z));
          bad |= plan.car[plan.zone[cell]] >= 0 || plan.door[cell] || plan.onto[cell][0] || !plan.open[cell];
        }
        through += bad;
      }
  std::printf("      %s: %d walks at shut doors, %d of them got onto the tracks\n", name.c_str(), tries, through);
  check(tries > 500 && through == 0, std::format("{}: holding forward at the edge never puts you on the tracks", name));
}

// Stand on the right, walk on the left. Just pushing riders right once they were on the steps left the
// one-metre escalator at Union Sq full of people at 21 cm, too close to the middle for anybody to pass,
// and at Times Sq it pushed them past the metre of steps and onto the inner deck. A file is a body clear
// of the skirt and clear of the file beside it.
static void check_escalators(const FloorPlan &plan, const std::string &name, Workers &cores) {
  struct Belt { Spot along, right; std::vector<size_t> cells; float foot = 1e9f, top = -1e9f; };
  std::vector<Belt> belts;
  std::vector<int> at(plan.cells(), -1);
  std::vector<float> off(plan.cells());
  auto middle = [&](size_t c) { return Spot{plan.x0 + (static_cast<float>(c % static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL, plan.z0 + (static_cast<float>(c / static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL}; };
  for (size_t start = 0; start < plan.cells(); start++) {
    if (!plan.belt[start] || at[start] >= 0) continue;
    const Spot carry = plan.belts[plan.belt[start]], along{carry.x / std::hypot(carry.x, carry.z), carry.z / std::hypot(carry.x, carry.z)};
    Belt belt{along, {-along.z, along.x}};
    std::queue<size_t> q;
    q.push(start), at[start] = static_cast<int>(belts.size());
    float lo = 1e9f, hi = -1e9f;
    while (!q.empty()) {
      const size_t c = q.front();
      q.pop(), belt.cells.push_back(c);
      belt.foot = std::min(belt.foot, middle(c).x * along.x + middle(c).z * along.z), belt.top = std::max(belt.top, middle(c).x * along.x + middle(c).z * along.z);
      lo = std::min(lo, middle(c).x * belt.right.x + middle(c).z * belt.right.z), hi = std::max(hi, middle(c).x * belt.right.x + middle(c).z * belt.right.z);
      for (int dz = -1; dz <= 1; dz++)
        for (int dx = -1; dx <= 1; dx++) {
          const size_t n = static_cast<size_t>(plan.at(static_cast<int>(c % static_cast<size_t>(plan.w)) + dx, static_cast<int>(c / static_cast<size_t>(plan.w)) + dz));
          if (plan.belt[n] && at[n] < 0 && plan.belts[plan.belt[n]].x * carry.x + plan.belts[plan.belt[n]].z * carry.z > 0) at[n] = static_cast<int>(belts.size()), q.push(n);
        }
    }
    for (size_t c : belt.cells) off[c] = middle(c).x * belt.right.x + middle(c).z * belt.right.z - (lo + hi) / 2;
    belts.push_back(std::move(belt));
  }
  {  // a tape from before the files is proven under its own rules, set out the old way from the start
    Run now, then;
    then.crowd.files = false;
    for (Run *r : {&now, &then}) r->begin(plan, std::vector<PersonKind>(8, {1.1f, 20.f, 1.4f}), name == "union_sq" ? 162 : name == "fulton_st" ? Seed::hard_seed(29).number() : 29, plan.hard.people ? plan.hard.people : 1200, {}, cores);
    const bool changed = now.crowd.x != then.crowd.x || now.crowd.z != then.crowd.z;
    const std::vector<float> filed = now.crowd.x;
    now.walked(1);
    check(changed && !now.crowd.files && now.crowd.x == then.crowd.x && now.crowd.z == then.crowd.z, std::format("{}: a trip can be set out again the way people walked before the files", name));
    now.walked(2);
    check(now.crowd.files && now.crowd.x == filed, std::format("{}: and back again with the files", name));
  }
  std::vector<double> right(belts.size()), standing(belts.size()), free(belts.size()), riders(belts.size()), skirt(belts.size()), mean(belts.size());
  std::vector<int> exits(belts.size());
  int trips = 0;
  for (unsigned n = 1; trips < (name == "fulton_st" ? 6 : 2); n++) {  // Fulton has quiet down banks; two trips can catch only the people who keep left
    const Seed made = name == "fulton_st" ? Seed::hard_seed(n) : Seed(std::to_string(n));
    if (made.station() != name) continue;
    const unsigned seed = made.number();
    trips++;
    Run r;
    r.begin(plan, std::vector<PersonKind>(8, {1.1f, 20.f, 1.4f}), seed, plan.hard.people ? plan.hard.people : 1200, {}, cores);
    r.you.alone = false;
    for (const Goal &g : plan.goals)
      if (g.train < 0) r.you.x = r.you.last_x = g.spots[0].x, r.you.z = r.you.last_z = g.spots[0].z;
    std::map<uint64_t, bool> gone;
    while (r.trip.clock < 90) {
      r.trip.state = Trip::WALKING;
      r.tick(Crowd::TICK, cores);
      if (r.trip.clock < 0) continue;
      std::vector<bool> blocked(belts.size()), any(belts.size());
      for (size_t i = 0; i < r.crowd.x.size(); i++) {
        const size_t cell = static_cast<size_t>(plan.cell(r.crowd.x[i], r.crowd.z[i]));
        const int b = at[cell];
        if (b < 0) continue;
        const float x = off[cell] + (r.crowd.x[i] - middle(cell).x) * belts[b].right.x + (r.crowd.z[i] - middle(cell).z) * belts[b].right.z;
        if (std::fabs(x) > .32f) skirt[b] += Crowd::TICK;
        if (r.crowd.luck[i] < Crowd::RIDES) {
          any[b] = true, blocked[b] = blocked[b] || x < .22f;
          standing[b] += Crowd::TICK, mean[b] += x * Crowd::TICK, right[b] += x >= .21f && x <= .32f ? Crowd::TICK : 0;
        }
        const uint64_t who = static_cast<uint64_t>(r.crowd.dice[i]) << 8 | r.crowd.place[i] | static_cast<uint64_t>(b) << 40 | static_cast<uint64_t>(seed) << 44;
        if (!gone[who] && r.crowd.x[i] * belts[b].along.x + r.crowd.z[i] * belts[b].along.z > belts[b].top - 1) gone[who] = true, exits[b]++;
      }
      for (size_t b = 0; b < belts.size(); b++)
        if (any[b]) riders[b] += Crowd::TICK, free[b] += blocked[b] ? 0 : Crowd::TICK;
    }
  }
  bool files = !belts.empty();
  for (size_t b = 0; b < belts.size(); b++) {
    std::printf("      %zu on a %s escalator %.0f%% of the standing time is in the right file, the left is free %.0f%% of the time, %d got to the top, %.2f s in a skirt, %.0f s standing, mean %.2f\n", b, plan.zones[plan.zone[belts[b].cells[0]]].c_str(), 100 * right[b] / standing[b], 100 * free[b] / riders[b], exits[b], skirt[b], standing[b], mean[b] / standing[b]);
    files &= standing[b] > 20 && right[b] > .75 * standing[b] && free[b] > .25 * riders[b] && skirt[b] == 0 && exits[b] >= 5;
  }
  check(files, std::format("{}: people stand in one file on the right of every escalator, and still get to the top", name));
}

// The computer plays each trip as well as it can. That has to work, never wait for a train, and be the same every time.
static void check_perfect(auto start, Workers &cores) {
  int made = 0, waited = 0, top = 0, medals[5]{};
  float ratio = 0, walking = 0, tight = 0, cut = 0;
  for (unsigned seed = 1; seed <= 12; seed++) {
    const Run r = start(seed, cores);
    const Perfect p = find_perfect(r, 4);
    auto play = [&](std::vector<uint8_t> moves) {
      Run q = r;
      q.trip.perfect = p.time, q.you.moves = std::move(moves);
      while (q.trip.clock < 300 && q.trip.state < Trip::MADE_IT) {
        q.step(cores);
        if (q.trip.state == Trip::WALKING) walking++, tight += !Player::fits(q.crowd, q.you.x, q.you.z, 0, 0, .12f), cut = q.you.moves.size() > 1 ? std::max(cut, Player::GIRTH - Player::solid_clear(q.crowd, q.you.x, q.you.z)) : cut;
      }
      return q;
    };
    const Run again = play(p.moves), once = play({0});
    made += p.time > 0, top += again.trip.time == p.time && again.trip.medal() == Trip::Top, medals[once.trip.medal()]++;
    if (r.trip.boards >= 0)
      for (const Train::Visit &v : r.trip.trains[static_cast<size_t>(r.trip.boards)].visits)
        if (v.service == r.trip.want && v.leaves > p.time) {
          waited += v.due + 1.5f > p.time;
          break;
        }
    ratio += p.time / r.trip.best / 12;
  }
  std::printf("      a perfect run takes %.1f%% of the time a good walk would with nobody in the way\n", 100 * ratio);
  std::printf("      one ordinary good run at each: %d top, %d gold, %d silver, %d bronze, %d nothing\n", medals[Trip::Top], medals[Trip::Gold], medals[Trip::Silver], medals[Trip::Bronze], medals[Trip::NoMedal]);
  check(made == 12 && top == 12, "the computer finds a perfect run for every trip, and it plays back exactly");
  check(waited == 0, "your train is there before a perfect run is");
  check(ratio < .70f, std::format("and the search is faster than the narrow one it replaced ({:.1f}% of a good walk)", 100 * ratio));
  check(cut <= .02f, std::format("a perfect run never puts more than two centimetres of the body inside anything solid ({:.1f} cm at the worst)", cut * 100));
  check(tight < .005f * walking, std::format("nobody cuts a corner through what is in the way ({:.2f}% of the time nearer than 12 cm)", 100 * tight / walking));
  const Run r = start(5, cores);
  check(find_perfect(r, 1).moves == find_perfect(r, 6).moves, "and it is the same perfect run, however many cores");
}

// Of all the people walking past each other in opposite directions, how many go by on each other's left. On stairs, on
// the flat, and for two locals on the flat.
static std::array<double, 3> on_the_right(const FloorPlan &plan, const Crowd &c) {
  std::array<double, 3> right{}, all{};
  for (size_t i = 0; i < c.x.size(); i++)
    for (size_t j = 0; j < c.x.size(); j++) {
      const float s = std::hypot(c.vx[i], c.vz[i]), t = std::hypot(c.vx[j], c.vz[j]), dx = c.x[j] - c.x[i], dz = c.z[j] - c.z[i];
      if (std::hypot(dx, dz) > 1.6f || s < .5f || t < .5f || c.vx[i] * c.vx[j] + c.vz[i] * c.vz[j] > -.7f * s * t) continue;
      const size_t cell = static_cast<size_t>(plan.cell(c.x[i], c.z[i]));
      const float front = (dx * c.vx[i] + dz * c.vz[i]) / s, left = (dx * c.vz[i] - dz * c.vx[i]) / s;
      if (std::fabs(front) > .5f || std::fabs(left) < .2f || plan.car[plan.zone[cell]] >= 0) continue;
      right[plan.steep[cell]] += left > 0, all[plan.steep[cell]]++;
      if (!plan.steep[cell] && c.who[i] <= HURRIED && c.who[j] <= HURRIED) right[2] += left > 0, all[2]++;
    }
  return {right[1] / all[1], right[0] / all[0], right[2] / all[2]};
}

// Staying on has to know where every train goes next. Those lines match a service by its letter and the
// word its plan uses for the direction, and a word that drifts from the plan fails silently: the strip just
// draws no stops. Fulton St had four of them wrong, because they were written before its services were.
static void check_rides(const std::string &name, const FloorPlan &plan) {
  std::ifstream in("src/more/ride_between.h");
  std::vector<std::array<std::string, 3>> lines;
  for (std::string line; std::getline(in, line);) {
    if (line.find("{\"") == std::string::npos) continue;
    std::array<std::string, 3> said;
    size_t at = 0;
    for (std::string &word : said) {
      const size_t a = line.find('"', at), b = a == std::string::npos ? a : line.find('"', a + 1);
      if (b == std::string::npos) break;
      word = line.substr(a + 1, b - a - 1), at = b + 1;
    }
    if (said[0] == name) lines.push_back(said);
  }
  int services = 0, missing = 0;
  for (const Berth &b : plan.trains)
    for (const Service &v : b.services) {
      services++;
      if (!std::ranges::any_of(lines, [&](const auto &l) { return l[1].contains(v.letter) && l[2] == v.bound; }))
        missing++, std::printf("      no stops for the %s %s at %s\n", v.letter.c_str(), v.bound.c_str(), name.c_str());
    }
  check(missing == 0, std::format("staying on knows the next stops of all {} services there", services));
}

// What has to be true in any station: everything can be reached, the signs do not lie, and every trip can be finished.
// From everywhere somebody can stand next to something, and from every gap, there is a way out again for somebody who only pushes.
static void check_way_out(const FloorPlan &plan, const std::string &name) {
  Workers few(4);
  Run r;
  r.begin(plan, std::vector<PersonKind>(8, {1.1f, 20.f, 1.4f}), 1, 1, {}, few);
  const auto spot = [&](size_t i) { return Spot{plan.x0 + (static_cast<float>(i % static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL, plan.z0 + (static_cast<float>(i / static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL}; };
  // how much floor hangs together there while no train is in. A pocket behind a shut door is not a place to be
  std::vector<int> room(plan.cells(), 0);
  std::vector<size_t> heap;
  for (size_t i = 0; i < plan.cells(); i++) {
    if (room[i] || !r.crowd.walkable(spot(i).x, spot(i).z)) continue;
    heap = {i}, room[i] = 1;
    for (size_t k = 0; k < heap.size(); k++)
      for (const size_t n : {heap[k] + 1, heap[k] - 1, heap[k] + static_cast<size_t>(plan.w), heap[k] - static_cast<size_t>(plan.w)})
        if (n < plan.cells() && !room[n] && r.crowd.walkable(spot(n).x, spot(n).z)) room[n] = 1, heap.push_back(n);
    for (const size_t c : heap) room[c] = static_cast<int>(heap.size());
  }
  int tried = 0, gaps = 0, shut = 0;
  for (size_t i = 0; i < plan.cells(); i++) {
    if (room[i] < 40 || plan.wall[i] > .3f || (!plan.slit[i] && i % 5) || plan.left(0, i) > 600) continue;
    const Spot at = spot(i);
    bool out = false;
    for (int k = 0; k < 8 && !out; k++) out = r.you.shove(r.crowd, at.x, at.z, exact::sin(static_cast<float>(k) * PI_F / 4) * 1.4f, exact::cos(static_cast<float>(k) * PI_F / 4) * 1.4f, 120) > .2f;
    tried++, gaps += plan.slit[i], shut += !out;
  }
  check(tried > 1000 && shut == 0, std::format("{}: there is a way out of everywhere you can stand, {} places and {} narrow gaps among them", name, tried, gaps) + (shut ? std::format(", but not of {}", shut) : ""));
}
// Everything that is only there some days, all of it in the way at once, still has to leave a way through.
static void check_worst(FloorPlan plan, const std::string &name) {
  if (!plan.worst_day()) return;
  bool all = true;
  for (const Berth &a : plan.trains)
    for (size_t g = 0; g < plan.goals.size(); g++) {
      const Spot d = a.doors[a.doors.size() / 2];
      all &= plan.left(g * plan.tastes, static_cast<size_t>(plan.cell(d.x, d.z))) < 600;
    }
  check(all, std::format("{} can still be crossed on its worst day", name));
}
static void check_seeds(const FloorPlan &plan, const std::string &name) {
  bool clear = true;
  std::set<std::string> known, seen;
  int grouped = 0, picked = 0;
  for (const FloorPlan::InTheWay &b : plan.blocks)
    if (!b.some.group.empty()) grouped++, known.insert(b.some.group);
  for (unsigned seed = 1000; seed < 1400; seed++) {
    const std::vector<std::string> groups = plan.chosen(std::to_string(seed), seed);
    picked += static_cast<int>(groups.size()), seen.insert(groups.begin(), groups.end());
    for (const FloorPlan::InTheWay &a : plan.blocks)
      if (std::ranges::contains(groups, a.some.group))
        for (const FloorPlan::InTheWay &b : plan.blocks)
          if (b.some.group != a.some.group && (b.some.group.empty() || std::ranges::contains(groups, b.some.group))) clear &= !FloorPlan::same_floor(a, b);
  }
  // A station with no groups would pass the overlap check by having nothing to overlap, so say
  // so explicitly rather than letting broken block parsing look like coverage.
  check(grouped > 0 && !known.empty() && picked > 100 && seen.size() * 2 >= known.size(),
        std::format("{}: the seeded blocks are really there, {} blocks in {} groups and {} of them picked over 400 seeds", name, grouped, known.size(), seen.size()));
  check(clear, std::format("{}: nothing a seed picks stands inside anything else, over 400 seeds", name));
}
// Who is playing: usually one musician in a station, sometimes two, now and then none, never
// three and never two on one pitch, and the same seed always says the same thing.
static void check_musicians() {
  for (const char *station : Seed::STATIONS) {
    std::array<int, 4> how_many{};
    std::map<std::string_view, int> heard;
    bool same = true, pitches = true;
    int trips = 0;
    for (unsigned n = 1; n <= 40000; n++) {
      const Seed made = std::string_view(station) == "fulton_st" ? Seed::hard_seed(n) : Seed(std::to_string(n));
      if (made.station() != station) continue;
      const unsigned seed = made.number();
      trips++;
      const auto today = musicians::today(station, seed);
      how_many[std::min(today.size(), size_t{3})]++;
      same &= musicians::today(station, seed) == today;
      for (const musicians::Act *a : today) {
        heard[a->name]++;
        for (const musicians::Act *b : today) pitches &= a == b || a->pitch != b->pitch;
      }
    }
    std::printf("      %s: %.1f%% nobody, %.1f%% one musician, %.1f%% two, over %d trips\n", station,
                100. * how_many[0] / trips, 100. * how_many[1] / trips, 100. * how_many[2] / trips, trips);
    bool everybody = true;
    for (const musicians::Act &a : musicians::ROSTER)
      if (a.station == station) everybody &= heard[a.name] > trips / 20;
    check(how_many[3] == 0 && how_many[1] > trips * 3 / 5 && how_many[0] < trips / 8 && how_many[2] > trips / 6 && same && pitches && everybody,
          std::format("{}: most trips meet one musician, some two, few none, and never three", station));
  }
}

// Trains run a full day. Nine of them meant waiting long enough made a trip unwinnable, and
// extending the day must not move the early ones: your train still goes when it promised, the
// one you came in on is still standing there, and the gaps are the gaps there always were.
static void check_timetable(const FloorPlan &plan, const std::string &name) {
  int checked = 0;
  bool early = true, late = true;
  for (unsigned seed = 1; seed < 60; seed++) {
    Trip trip;
    trip.plan(plan, seed);
    if (trip.boards < 0) continue;
    checked++;
    const auto &visits = trip.trains[static_cast<size_t>(trip.boards)].visits;
    early &= std::ranges::any_of(visits, [&](const Train::Visit &v) { return v.service == trip.want && std::fabs(v.leaves - trip.leaves) < .001f; });
    if (trip.came >= 0) early &= !trip.trains[static_cast<size_t>(trip.came)].visits.empty() && trip.trains[static_cast<size_t>(trip.came)].visits[0].due < 0;
    for (const Train &t : trip.trains)
      for (size_t i = 1; i < t.visits.size(); i++) early &= t.visits[i].due > t.visits[i - 1].due && t.visits[i].leaves > t.visits[i].due;
    // Well past the old tenth train, and still a next one to catch.
    trip.clock = 6 * 3600;
    late &= trip.next_leaves() > trip.clock && trip.next_leaves() < trip.clock + 600;
    trip.clock = 23 * 3600;
    late &= trip.next_leaves() > trip.clock;
  }
  check(checked > 20 && early, std::format("{}: the early trains are the ones there always were, over {} trips", name, checked));
  check(late, std::format("{}: there is still a next train six and twenty-three hours in", name));
  if (name == "times_sq") {
    bool shuttle = false, wrong = false;
    for (unsigned seed = 1; seed < 500 && !(shuttle && wrong); seed++) {
      Trip trip; trip.plan(plan, seed);
      if (trip.same_train.size() > 1) { Trip t = trip; t.state = Trip::WALKING, t.clock = 10; const int other = t.same_train[0] == t.boards ? t.same_train[1] : t.same_train[0]; t.step(0, other, -1); shuttle |= t.state == Trip::MADE_IT; }
      if (trip.boards >= 0 && trip.same_train.empty()) { Trip t = trip; t.state = Trip::WALKING, t.clock = 10; for (size_t i = 0; i < plan.trains.size(); i++) if (static_cast<int>(i) != t.boards && t.trains[i].doors(t.clock) < .3f) { t.step(0, static_cast<int>(i), -1); wrong |= t.state == Trip::WRONG_TRAIN; break; } }
    }
    check(shuttle && wrong, "either shuttle finishes a shuttle trip, and another train is still the wrong one");
    bool taught = true, late = false;
    int shared = 0;
    for (unsigned seed = 1; seed < 500; seed++) {
      Trip trip; trip.plan(plan, seed);
      if (trip.boards < 0) { trip.state = Trip::WALKING, trip.clock = trip.leaves + 1, trip.step(0, -1, -1), late |= trip.missed; continue; }
      const std::vector<Service> &on = plan.trains[static_cast<size_t>(trip.boards)].services;
      for (const Train::Visit &v : trip.trains[static_cast<size_t>(trip.boards)].visits) {
        if (v.service == trip.want || v.due < 1 || v.due > 600 || (on[static_cast<size_t>(v.service)].letter == on[static_cast<size_t>(trip.want)].letter && on[static_cast<size_t>(v.service)].toward == on[static_cast<size_t>(trip.want)].toward)) continue;
        Trip t = trip;
        t.state = Trip::WALKING, t.clock = v.due + 5, t.step(0, t.boards, -1);
        shared++, taught &= t.state != Trip::MADE_IT;
        break;
      }
    }
    check(taught && shared > 20, std::format("another letter on your own track is still not your train ({} trips)", shared));
    check(late, "a way out is late once its time is over");
  }
}

static void check_station(const std::string &name) {
  const std::string file = "resources/rooms/" + name + ".plan";
  const FloorPlan plan = FloorPlan::read(file);
  check_way_out(plan, name);
  check_worst(plan, name);
  check_seeds(plan, name);
  check_timetable(plan, name);
  Workers seven(7);
  const std::vector<PersonKind> kinds(8, {1.1f, 20.f, 1.4f});
  float longest = 0;
  bool all = true;
  for (const Berth &a : plan.trains)
    for (size_t g = 0; g < plan.goals.size(); g++) {
      const Spot d = a.doors[a.doors.size() / 2];
      const float left = plan.left(g * plan.tastes, static_cast<size_t>(plan.cell(d.x, d.z)));
      all &= left < 600, longest = std::max(longest, left);
    }
  std::printf("      %s: %d x %d cells, %zu zones, %zu trains\n", name.c_str(), plan.w, plan.h, plan.zones.size(), plan.trains.size());
  check(all, std::format("every train there leads to every other, {:.0f} m at the most", longest));
  check_signs(plan, file);
  check_turns(plan);
  check_platform_edge(plan, name, seven);
  check_you_at_the_edge(plan, name);
  check_escalators(plan, name, seven);
  check_rides(name, plan);
  int made = 0, tried = 0;
  for (unsigned seed = 1; tried < 12; seed++) {
    const Seed s = name == "fulton_st" ? Seed::hard_seed(seed) : Seed(std::to_string(seed));
    if (s.station() != name) continue;
    Run r;
    r.begin(plan, kinds, s.number(), plan.hard.people ? plan.hard.people : 1200, {}, seven);
    // Finishing is the check, not making the first train. A long listed trip can miss its train in the rush
    // and then wait a full gap for the same letter, which is well past 300 seconds and is not a lost computer.
    while (r.trip.clock < std::max(300.f, r.trip.leaves + 260) && r.trip.state < Trip::MADE_IT) r.step(seven);
    std::printf("      trip %2u  %-20s to %-22s shortest %3.0f s, took %3.0f s, %d hits\n", seed, plan.goals[r.trip.from].name.c_str(), plan.goals[r.trip.to].name.c_str(), r.trip.best, r.trip.time, r.you.hits);
    tried++, made += r.trip.state == Trip::MADE_IT;
  }
  check(made == tried, "every trip there can be finished");
}

int main() {
  std::array<int, 3> there{};
  bool named = true;
  for (int i = 0; i < 6000; i++) {
    const Seed s = Seed::any();
    there[static_cast<size_t>(std::ranges::find(Seed::STATIONS, s.station()) - Seed::STATIONS.begin())]++;
    named &= (s.station() == "fulton_st") == s.name.starts_with("FULT");
  }
  check(Seed("48").station() == "union_sq" && Seed("timessq").station() == "times_sq" && std::ranges::all_of(there, [](int n) { return n > 1700 && n < 2300; }) && named,
        "Any is all three stations about a third each, a Fulton St name says FULT, and seed 48 is still at Union Sq");
  check_musicians();
  // Fulton St is only for seeds that start with FULT. The table is the first 2,000 seeds and a pile of typed
  // ones, as they came out before there was a third station, because the hash still chooses between two.
  bool known = true, only_fult = true, shaped = true;
  const std::string numbered =
      "uttuuutuuuuttuuuuuttuuttuttutuuttutttuuutttuutuuututtuuttutuuutuutttttuuuutttututttttuututtuttuutttu"
      "tttutuuuutttutuuuutttttutuutuututttuutuuutttuuuttuuutututttututuututttttuutttuuuuuttuttttutuuttutuut"
      "uuttttttttuuuuuuututuuututtutututuututtuuuuutuutttuutuuuttutuuuuttuututttuututttuttutututuutuutuuutt"
      "uutututuuttuutttutttttuuuuttttuutututttttuuttttuutttttuttuuttuututttuutuuuttuuttutuutututuuttuutttuu"
      "tuuuuuuttuttuutuuuuttuututtuutttutuutuutttututtututtutuutttttuuuuttuuuttuttttutttutuuuuuttutuutuuutu"
      "ttttttttutttuttuutttuuututtuuuuuttututuutuuuutuuttttutuuuttttttttuttutuutuuuttutttuuutuuuutuuuututtt"
      "tuttuuuttututuuuttuttutuuttuttuuttttuutuututtuuttuuuutuutttuuuuuttututttutttuututuuutuutuuuuuuuttttt"
      "tuutuututtutuuuutuuttttuttuuututuuuuuutuutttttutttuuttuuuuuuututtuuuuuuutuutttttuutuuuuututttutuuuut"
      "ttuutttttutuuuuututttuuuuututtuttutuuuutututuututttuuuuttuuututtttttuutuuutttttuttuuuuututtuttutuutu"
      "ttutuuuuuutuuuutttutuutuuuuuututuuuttuttttuuuuuuttututttutttutuuttuttuttuutttttttutttuuutuutttuuuuuu"
      "utttutuutuututttutuuuuutuutuuttuutuuttutttuutuuttututtttutttttuttuuttututuuuuuuutttututututuuttutttt"
      "ttutuuututtuttuttttuttututttttttuuuututtttutttutututttutuuttuttuutuuuuuuttttuttuuutuuutuutttututtuut"
      "uututttuttuttttuutttutuuuttuutuuuututuututtutttuutttuttuuttuutttutuuttuututtuttttututttuutttuuttuttu"
      "uuttutuuuttuttuttuuttutuutuuuttuutututuuutttuttuutuututttuututuuttuttttututtttututttuuuttuttttutuutu"
      "tttttuttuttuuuuuuuttuutuututtuuuuuttutttuututututuuuuttttuuuuuuuutuuuuututtututttttuttuuuuttututtttu"
      "ttuutttttuutuuututtuttututtuuttttttuutttuttuututututtttutttuuutuuutuuttuuttuuttuttuutttttuttutttutuu"
      "tuuutuuttttttuuutuuuttuutututuuttttutuuuutuuuuttttuuuuuutttuututututtuuttttuttututututtuuuttttttuuuu"
      "ttututttutututtutuututuuttuuuuuutuuuututututtttttuttututuutuuuuututuutttutuutttuuuuuuututttttuuttuut"
      "uututututtututttuutuuuttuuuttuuuuuttttutututuuuttuutttuutuuuuttttuuttuututttttuttuuttttuututttttuuut"
      "ututtuututtttuttuttutuuttuuutuuuuttuuuutututuuutttutuuuttuutututtutttutuututtutututtttuttutututututt";
  for (size_t i = 0; i < numbered.size(); i++) known &= Seed(std::to_string(i + 1)).station() == (numbered[i] == 'u' ? "union_sq" : "times_sq");
  const std::vector<std::string> typed{"48", "8", "1", "TIMESSQ", "UNIONSQ", "K7MPXR", "ABCDEF", "ABCDEFGH", "GABE", "BROOKLYN", "QUEENS", "20261227", "99999999", "12345678", "ZZZZZZZZ", "A", "Q", "TRAIN", "SUBWAY", "EXPRESS", "LOCAL", "RUSH", "HOUR", "FUL", "FULS", "AFULT", "XXXXXX", "23456789", "BCDFGH"};
  const std::string wanted = "uuutuuuutututttttuutttutttttt";
  for (size_t i = 0; i < typed.size(); i++) known &= Seed(typed[i]).station() == (wanted[i] == 'u' ? "union_sq" : "times_sq");
  for (int i = 0; i < 50000; i++) only_fult &= Seed(std::to_string(i)).station() != "fulton_st";
  for (char a = 'A'; a <= 'Z'; a++)
    for (char b = 'A'; b <= 'Z'; b++) only_fult &= Seed(std::string{a, b, 'L', 'T', 'K', '7'}).station() == "fulton_st" ? a == 'F' && b == 'U' : true;
  for (int i = 0; i < 500; i++) {
    const Seed s = Seed::any_hard();
    shaped &= s.name.size() == 8 && s.name.starts_with("FULT") && s.station() == "fulton_st" && s.name.substr(4).find_first_not_of("BCDFGHJKLMNPQRSTVWXZ23456789") == std::string::npos;
  }
  check(known && numbered.size() == 2000, "the first 2,000 seeds and every typed name here are still in the station they were always in");
  check(Seed("FULT").station() == "fulton_st" && Seed("FULTON").station() == "fulton_st" && Seed("fultk7mp").station() == "fulton_st" && Seed("FULTONST").station() == "fulton_st" && only_fult, "a seed that starts with FULT is at Fulton St, and no other seed is");
  check(shaped && Seed::hard_seed(12345).name.starts_with("FULT") && Seed::hard_seed(12345).hard_count() == 12345 && Seed::any_for("fulton_st").hard(), "a new hard trip is FULT and four of the usual letters");
  check_station("times_sq");
  check_station("fulton_st");
  const std::string file = "resources/rooms/union_sq.plan";
  auto t = std::chrono::steady_clock::now();
  FloorPlan plan = FloorPlan::read(file);
  check_worst(plan, "union_sq");
  check_seeds(plan, "union_sq");
  check_timetable(plan, "union_sq");
  check_way_out(plan, "union_sq");
  std::printf("      %d x %d cells, %zu zones, read in %.1f s\n", plan.w, plan.h, plan.zones.size(), std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count());
  check_rides("union_sq", plan);
  {
    t = std::chrono::steady_clock::now();
    const FloorPlan kept = FloorPlan::read(file);
    const double took = std::chrono::duration<double>(std::chrono::steady_clock::now() - t).count();
    FloorPlan::remember = false;
    const FloorPlan found = FloorPlan::read(file);
    FloorPlan::remember = true;
    bool same = true;
    for (size_t r = 0; r < found.goals.size() * found.tastes; r++)
      for (size_t c = 0; c < found.cells(); c++) same &= kept.way(r, c) == found.way(r, c) && kept.left(r, c) == found.left(r, c);
    check(same, std::format("the ways that were kept are the ways it finds, and they are there in {:.2f} s", took));
    // The loading ride names the trip from the shortest ways and finds the rest behind the
    // tunnel walls, so splitting the work can't be allowed to change a single cell.
    FloorPlan::remember = false;
    FloorPlan split = FloorPlan::read(file, false);
    split.finish_floor(), split.find_routes(true);
    bool shortest = true;
    for (size_t g = 0; g < found.goals.size(); g++)
      for (size_t c = 0; c < found.cells(); c++) shortest &= split.way(g * split.tastes, c) == found.way(g * found.tastes, c) && split.left(g * split.tastes, c) == found.left(g * found.tastes, c);
    split.find_routes();
    FloorPlan::remember = true;
    bool whole = split.open == found.open && split.rise == found.rise && split.wall == found.wall;
    for (size_t r = 0; r < found.goals.size() * found.tastes; r++)
      for (size_t c = 0; c < found.cells(); c++) whole &= split.way(r, c) == found.way(r, c) && split.left(r, c) == found.left(r, c);
    check(shortest && whole, "the shortest ways first and the rest later are the ways it finds all at once, cell for cell");
  }
  const std::vector<PersonKind> kinds(8, {1.1f, 20.f, 1.4f});
  Workers seven(7), none(0);
  auto start = [&](unsigned seed, Workers &w) {
    Run r;
    r.begin(plan, kinds, seed, 1200, {}, w);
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
  check_signs(plan, file); check_sign_faces(file);
  check_turns(plan);
  check_platform_edge(plan, "union_sq", seven);
  check_you_at_the_edge(plan, "union_sq");
  check_escalators(plan, "union_sq", seven);

  Trip first;
  first.plan(plan, 48);
  check(plan.goals[first.from].name == "l_east" && plan.goals[first.to].name == "bway_down_w", "seed 48 still takes you off the L and onto a downtown W");

  // A plan that lists its trips, tried on Union Sq because it does not need a station of its own to be true. The
  // list has a trip across one platform and street doors at both ends, which the usual picking would never offer.
  {
    auto goal = [&](const std::string &name) { return static_cast<size_t>(std::ranges::find(plan.goals, name, &Goal::name) - plan.goals.begin()); };
    plan.hard = {1500, 1.12f, 4};
    plan.trips = {{goal("l_east"), goal("l_west")}, {goal("street_pw"), goal("l_west")}, {goal("l_east"), goal("street_pw")}, {goal("street_pw"), goal("street_pk")}};
    std::map<std::pair<size_t, size_t>, int> seen;
    bool listed = true, sooner = true;
    for (unsigned seed = 1; seed <= 400; seed++) {
      Trip t;
      t.plan(plan, Seed::hard_seed(seed).number());
      listed &= std::ranges::contains(plan.trips, std::pair{t.from, t.to});
      seen[{t.from, t.to}]++;
      sooner &= t.leaves == std::ceil((t.best * 1.12f + 4) / 5) * 5;
    }
    plan.hard = {}, plan.trips.clear();
    check(listed && seen.size() == 4, "a plan that lists its trips offers those and no others, whatever kind they are");
    check(sooner, "and its hard line says when the train leaves");
  }

  // Seeds you can type.
  std::map<unsigned, int> drawn;
  bool tidy = true;
  for (int i = 0; i < 2000; i++) {
    const Seed s = Seed::any();
    drawn[s.number()]++, tidy &= s.name.size() <= 8 && Seed(s.name) == s;
  }
  check(Seed("0048").number() == 48 && Seed("48").name == "48" && Seed("union sq!").name == "UNIONSQ" && Seed("abcdefghijk").name == "ABCDEFGH" && Seed("").name == "1" && Seed("000").number() == 0, "a number is the seed it always was, and letters are capitals, eight at the most");
  check(tidy && drawn.size() > 1990 && Seed("UNIONSQ").number() != Seed("UNIONSO").number() && Seed("A").number() > 99999999, "every new trip gets a seed of its own");

  // With nobody in anybody's way, two crowds of one seed never part, whatever you do and however many trains have come in.
  Run left = start(14, seven), right = left;
  const auto elsewhere = [&](Run &r, float far, float fast) {
    const auto was = r.crowd.doors.showing;
    r.doors();
    for (size_t t = 0; t < plan.trains.size(); t++)
      if (was[t] < 0 && r.crowd.doors.showing[t] >= 0) r.crowd.arrive(static_cast<int>(t), 1 + static_cast<int>(r.trip.trains[t].visit(r.trip.clock) - r.trip.trains[t].visits.data()));
    r.crowd.player = {far, far, fast, fast, true}, r.crowd.step(seven), r.trip.clock += Crowd::TICK;
  };
  while (left.trip.clock < 100) elsewhere(left, -9000, 0), elsewhere(right, 9000, 3);
  check(left.crowd.x == right.crowd.x && left.crowd.z == right.crowd.z && left.crowd.dice == right.crowd.dice, "you change nothing for people you never come near");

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

  check_people(plan, start(4, seven), seven);
  check_perfect(start, seven);

  std::array<double, 3> sides{};
  for (unsigned seed : {3u, 5u, 9u}) {
    Run busy = start(seed, seven);
    for (int i = 0; i < 8; i++) {
      play(busy, seven, 4 + 4 * static_cast<float>(i));
      const auto now = on_the_right(plan, busy.crowd);
      for (size_t k = 0; k < 3; k++) sides[k] += now[k] / 24;
    }
  }
  std::printf("      people meet on the correct side %.0f%% of the time on stairs, %.0f%% on the flat, %.0f%% when both are locals\n", 100 * sides[0], 100 * sides[1], 100 * sides[2]);
  check(sides[0] > .86 && sides[1] > .70 && sides[2] > .82, "New Yorkers keep right");

  // Off the street you get a countdown. Nobody moves before the end of it, and the clock starts there.
  Run stairs = start(1, seven), doors = start(48, seven);
  const Spot top{stairs.you.x, stairs.you.z};
  std::vector<int> counted;
  Tape down;
  auto walk = [&](Run &r) {
    r.you.alone = false, r.you.yaw = static_cast<float>(plan.way(r.trip.to * plan.tastes, r.here())) / 254.f * 2 * PI_F, r.you.keys = {1, 0, false, true};
    down.write(r.you), r.step(seven);
  };
  bool early = false;
  std::vector<int> off_train;
  while (stairs.trip.state == Trip::RIDING) {
    if (const int n = stairs.trip.countdown(); n && (counted.empty() || n != counted.back())) counted.push_back(n);
    early |= stairs.you.x != top.x || stairs.you.z != top.z, walk(stairs);
  }
  const float at_go = stairs.trip.lasted();
  while (doors.trip.state == Trip::RIDING) {
    if (const int n = doors.trip.countdown(); n && (off_train.empty() || n != off_train.back())) off_train.push_back(n);
    doors.step(seven);
  }
  check(stairs.trip.came < 0 && counted == std::vector{3, 2, 1} && off_train == counted && !early && at_go >= 0 && at_go < 2 * Player::STEP, "on the train and at the top of the stairs it counts you down, and the clock starts on go");
  while (stairs.trip.clock < 300 && stairs.trip.state < Trip::MADE_IT) walk(stairs);
  const Run top_again = start(1, none);
  down.time = stairs.trip.time;
  const float now = down.holds_up(top_again);
  down.time += Trip::GO;
  const float from_before = down.holds_up(top_again);
  down.time += 1;
  check(stairs.trip.state == Trip::MADE_IT && now == stairs.trip.time && from_before == now && down.holds_up(top_again) == 0, "a best run from before the countdown still counts, and a wrong one does not");

  // Somebody at the keys, not very good at it: written down, saved, read back and played again.
  Run hand = start(9, seven), replay = hand;
  Tape tape;
  hand.you.alone = false;
  while (hand.trip.clock < 25) {
    const float t = hand.trip.clock, way = static_cast<float>(plan.way(hand.trip.to * plan.tastes, hand.here())) / 254.f * 2 * PI_F;
    if (hand.trip.state == Trip::WALKING) hand.you.yaw = way + .4f * std::sin(t * 2), hand.you.keys = {.83f, .3f * std::sin(t), std::fmod(t, 7.f) < 3, hand.beat % 300 == 0};
    tape.write(hand.you), hand.step(seven), tape.note(hand);
  }
  const std::filesystem::path shelf = std::filesystem::temp_directory_path() / "subway_speedrun_test.run";
  tape.time = 12.5f, tape.seed = "9", tape.name = "somebody", tape.mode = "one_trip", tape.rules = 7, tape.save(shelf);
  const Tape same_tape = Tape::load(shelf);
  const double small = static_cast<double>(std::filesystem::file_size(shelf)) / static_cast<double>(tape.steps.size() * sizeof(Tape::Step));
  {  // and one the way they were written down at first
    std::ofstream f(shelf, std::ios::binary);
    const uint32_t mark = Tape::PLAIN, n = static_cast<uint32_t>(tape.steps.size());
    f.write(reinterpret_cast<const char *>(&mark), 4), f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(&tape.time), 4), f.write(reinterpret_cast<const char *>(tape.steps.data()), static_cast<std::streamsize>(n * sizeof(Tape::Step)));
  }
  const Tape first_kind = Tape::load(shelf);
  std::filesystem::remove(shelf);
  check(small < .4 && same_tape.seed == "9" && same_tape.name == "somebody" && Tape::load(shelf).steps.empty(), std::format("a saved run takes {:.0f}% of the room it would in full, and says whose it is", small * 100));
  {
    // Every ghost frame, at exactly the precision the file keeps it: thousandths of a second,
    // 256ths of a metre, yaw in 1024ths. Only the keys were checked before, so the walked
    // path, mode and rules could quietly stop surviving a save.
    auto kept = [](float v, float fine) { return static_cast<float>(std::lround(v * fine)) / fine; };
    bool same_way = tape.went.size() > 100 && same_tape.went.size() == tape.went.size();
    for (size_t i = 0; same_way && i < tape.went.size(); i++) {
      const Tape::Where &a = tape.went[i], &b = same_tape.went[i];
      same_way = b.t == kept(a.t, 1000) && b.x == kept(a.x, 256) && b.z == kept(a.z, 256) && b.y == kept(a.y, 256) && b.sx == kept(a.sx, 256) && b.sz == kept(a.sz, 256) && b.yaw == kept(a.yaw, 1024) && b.steps == kept(a.steps, 256) && b.stopped == kept(a.stopped, 256) && b.slope == kept(a.slope, 256) && b.zone == a.zone;
    }
    check(same_way && same_tape.mode == "one_trip" && same_tape.rules == 7, std::format("the way a run went comes back frame for frame, {} of them, with its mode and rules", tape.went.size()));
  }
  check(first_kind.time == 12.5f && first_kind.steps.size() == tape.steps.size() && std::memcmp(first_kind.steps.data(), tape.steps.data(), tape.steps.size() * sizeof(Tape::Step)) == 0, "runs from before that can still be read");
  while (replay.beat < same_tape.steps.size()) same_tape.press(replay.you, replay.beat), replay.step(none);
  check(same_tape.time == 12.5f && hand.you.x == replay.you.x && hand.you.z == replay.you.z && hand.you.breath == replay.you.breath && hand.crowd.x == replay.crowd.x, std::format("a run played back from its keys is the same run, {:.0f} m from where it began", std::hypot(hand.you.x - start(9, none).you.x, hand.you.z - start(9, none).you.z)));

  // Splits, against the best run: the same way, slower, and some other way.
  auto race = [&](size_t taste, float push, const Splits *best, Tape &keys) {
    Run r = start(14, seven);
    Splits s;
    r.you.alone = false;
    while (r.trip.clock < 200 && r.trip.state < Trip::MADE_IT) {
      const float way = static_cast<float>(plan.way(r.trip.to * plan.tastes + taste, r.here())) / 254.f * 2 * PI_F;
      if (r.trip.state == Trip::WALKING) r.you.yaw += std::remainder(way - r.you.yaw, 2 * PI_F) * .06f, r.you.keys = {push, 0, std::fmod(r.trip.clock, 9.f) < 6, true};
      keys.write(r.you), r.step(seven), s.follow(r, best);
    }
    keys.time = r.trip.time;
    return s;
  };
  Tape quick, twin, slow;
  const Splits best = race(0, 1, nullptr, quick), level = race(0, 1, &best, twin), late = race(0, .8f, &best, slow);
  Splits roundabout;
  auto detour = [&] { return roundabout.over && std::ranges::any_of(roundabout.gates, [&](const Splits::Gate &g) { return g.place >= 0 && !best.been[static_cast<size_t>(g.place)]; }); };
  for (size_t taste = 1; taste < plan.tastes && !detour(); taste++) {
    Tape around;
    roundabout = race(taste, 1, &best, around);
  }
  auto names = [&](const Splits &s) {
    std::string all;
    for (const Splits::Gate &g : s.gates) all += std::format("{} {:+.1f}, ", g.place == Splits::END ? "there" : plan.places[static_cast<size_t>(g.place)], g.off);
    return all;
  };
  std::printf("      slower: %s\n      another way: %s\n", names(late).c_str(), names(roundabout).c_str());
  auto told = [&](const Splits &s) {  // every gate has something to say, and the last one is the difference between the two times
    return s.over && s.gates.size() > 2 && std::ranges::all_of(s.gates, &Splits::Gate::raced) && std::fabs(s.gates.back().off - (s.gates.back().time - best.gates.back().time)) < .001f && best.ahead_of(s).empty();
  };
  check(told(level) && std::ranges::all_of(level.gates, [](const Splits::Gate &g) { return std::fabs(g.off) < .001f && !g.gold; }), "racing your own best run, you are level with it at every gate");
  check(told(late) && slow.time > quick.time && late.gates.size() == best.gates.size(), "a slower run is behind by as much as it took longer");
  check(told(roundabout) && detour(), "and going some other way you still know how you are doing");
  Splits went;
  quick.holds_up(start(14, none), {}, &went);
  check(std::ranges::equal(went.gates, best.gates, [](const Splits::Gate &a, const Splits::Gate &b) { return a.place == b.place && a.time == b.time; }), "a saved run remembers its splits");


  {  // Somebody leaned on steps aside, nobody is pushed anywhere they couldn't walk, and old tapes stay old
    auto lean = [&](uint32_t rules) {
      Run r = start(48, none);
      r.walked(rules), r.trip.state = Trip::WALKING, r.trip.clock = 10, r.you.alone = false;
      Spot open{1e9f,1e9f};
      for (size_t c = 0; c < plan.cells() && open.x>1e8f; c++)
        if (plan.open[c] && plan.wall[c] > 1.2f && !plan.steep[c] && plan.car[plan.zone[c]] < 0 && std::ranges::none_of(plan.goals, [&](const Goal &g) { return g.street == plan.zone[c]; })) open = {plan.x0 + (static_cast<float>(c % static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL, plan.z0 + (static_cast<float>(c / static_cast<size_t>(plan.w)) + .5f) * FloorPlan::CELL};
      r.you.x = open.x, r.you.z = open.z, r.you.yaw = 0, r.you.vx = r.you.vz = 0;
      for (size_t i = 0; i < r.crowd.x.size(); i++) r.crowd.x[i] = open.x + 20 + static_cast<float>(i), r.crowd.z[i] = open.z + 20, r.crowd.pause[i] = 99;
      r.crowd.x[0] = open.x, r.crowd.z[0] = open.z + .55f, r.crowd.vx[0] = r.crowd.vz[0] = 0, r.crowd.pause[0] = 99;
      const Spot was{r.crowd.x[0], r.crowd.z[0]};
      for (int i = 0; i < 360; i++) r.you.keys = {1, 0, false, false}, r.step(none);
      return std::pair{std::hypot(r.crowd.x[0] - was.x, r.crowd.z[0] - was.z), r.you.z - open.z};
    };
    const auto [moved, past] = lean(5);
    check(moved > .15f && past > .8f, std::format("somebody leaned on in an open hall steps aside ({:.2f} m) and you get past ({:.2f} m)", moved, past));
    bool safe = true;
    for (unsigned seed = 7; seed <= 700; seed += 7) {  // 100 seeds, holding forward along the route
      Run r = start(seed, none);
      r.you.alone = false;
      while (r.trip.clock < 35 && r.trip.state < Trip::MADE_IT) {
        if (r.trip.state == Trip::WALKING) r.you.yaw = static_cast<float>(plan.way(r.trip.to * plan.tastes, r.here())) / 254.f * 2 * PI_F, r.you.keys = {1, 0, true, true};
        r.step(none);
        if (r.beat % 120) continue;
        if (r.you.leaned_on >= 0) { const size_t i = static_cast<size_t>(r.you.leaned_on), at = static_cast<size_t>(plan.cell(r.crowd.x[i], r.crowd.z[i])); safe &= plan.open[at] && (plan.car[plan.zone[at]] >= 0 || plan.edge.empty() || plan.edge[at] > .05f); }
        safe &= plan.open[r.here()];
      }
    }
    check(safe, "over 100 seeds of leaning on people, nobody somebody leaned on ends up off walkable floor or over the edge");
    // Rules 4 bit for bit, and a saved rule 4 tape still proves. The same keys are pressed
    // twice under rule 4 and once under 5; the two old runs must agree exactly.
    auto press = [&](uint32_t rules, Tape *tape = nullptr) {
      Run r = start(1, none);
      r.walked(rules), r.you.alone = false;
      while (r.trip.clock < 300 && r.trip.state < Trip::MADE_IT) {
        r.you.yaw = static_cast<float>(plan.way(r.trip.to * plan.tastes, r.here())) / 254.f * 2 * PI_F, r.you.keys = {1, 0, false, true};
        if (tape) tape->write(r.you);
        r.step(none);
      }
      return r;
    };
    Tape old_tape;
    old_tape.rules = 4;
    Tape other_tape; const Run old_a = press(4, &old_tape), old_b = press(4, &other_tape);
    old_tape.time = old_a.trip.time;
    const std::filesystem::path shelf = std::filesystem::temp_directory_path() / "subway_speedrun_rule4.run";
    old_tape.save(shelf);
    const Tape loaded = Tape::load(shelf);
    std::filesystem::remove(shelf);
    check(old_a.you.x == old_b.you.x && old_a.you.z == old_b.you.z && old_a.crowd.x == old_b.crowd.x && old_a.crowd.z == old_b.crowd.z && old_a.trip.time == old_b.trip.time, "with rules 4 the same keys give the same run, bit for bit");
    check(loaded.rules == 4 && loaded.holds_up(start(1, none)) == old_a.trip.time, "and a saved rule 4 tape still proves under its own rules");
  }
  Run one = start(5, seven), two = start(5, none);
  Run again = one;
  play(one, seven, 60), play(two, none, 60), play(again, seven, 60);
  check(one.you.x == two.you.x && one.crowd.x == two.crowd.x, "same trip, same run, however many cores");
  check(one.you.x == again.you.x && one.you.hits == again.you.hits && one.crowd.z == again.crowd.z, "starting again gives the same run");
  std::printf(failures ? "%d failed\n" : "all good\n", failures);
  return failures;
}

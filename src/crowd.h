#pragma once
// Everyone in the station. Each field is its own array, so a step reads only what it needs and every core can take a slice.
// A step looks at the last step and writes the next one, which keeps a seed identical however many cores run it. Everything about a
// person comes out of their own dice, so what you do changes the people you get in the way of and nobody else.
#include "exact.h"
#include "floor_plan.h"
#include "persona.h"
#include "workers.h"
#include <numbers>

static constexpr float PI_F = std::numbers::pi_v<float>;

struct PersonKind {
  float walk_time, idle_time, stride;
  uint8_t clothes = EVERYDAY;
};

struct Crowd {
  static constexpr float TICK = 1.f / 30.f;
  static constexpr float REACH = 2.f;     // how far ahead people look
  static constexpr float SHOULDERS = .46f;  // closer than this is touching
  static constexpr float ABREAST = .60f;    // how far apart friends walk
  static constexpr float RIDES = .55f;      // this many stand still on an escalator
  static constexpr size_t STAY_ON = 5;      // people standing in each car who are going further
  static constexpr size_t GET_OFF = 2;      // and the fewest who get off
  enum Look : uint8_t { AHEAD, AT_YOU, AROUND };

  std::vector<float> x, z, vx, vz, yaw, phase;              // now
  std::vector<float> last_x, last_z, last_yaw, last_phase;  // one step ago, to draw between steps
  std::vector<float> pace, luck;
  std::vector<float> pause;  // seconds left standing still for a moment
  std::vector<float> rest;   // 0 walking, 1 standing, in between while changing over
  std::vector<float> lost;   // seconds until they notice they have it wrong
  std::vector<float> stuck;  // seconds they have been trying to walk and getting nowhere
  std::vector<float> packed; // how crowded it is around them: 0 with room to spare, 1 in a crush
  std::vector<float> anchor_x, anchor_z, stood, out_for, apart, swing, annoyed, reach, anger;  // how long you have been apart, how far into a swing, and how long the stare lasts  // where they last got anywhere, how long ago, and how long a way out is good for
  std::vector<std::vector<Spot>> escapes;  // a way out the plan found for them, when the compass stopped working
  std::vector<uint8_t> kind, who;       // which body, and which persona
  std::vector<uint8_t> from, goal;      // where they came in, and where they are trying to get to
  std::vector<uint8_t> heading;         // where they are really going, which is somewhere else when they have it wrong
  std::vector<uint8_t> part, choices;   // the part of the station they are in, and how often the way has split so far
  std::vector<uint8_t> taste, proper;   // the way they like to go, and the one they take when it is busy
  std::vector<uint8_t> keeps_left, minds, looks, place, bumps, temper;  // bumps: how many times you have walked into them this trip, 4 when they have had their say  // minds: 1 while it is too busy to do as they like. place: which of the friends they are
  std::vector<int> group;  // people who came together share a number, 0 is nobody
  std::vector<uint32_t> dice;  // friends share these too
  const FloorPlan *plan = nullptr;
  Doors doors;
  std::vector<PersonKind> kinds;
  unsigned seed = 1;
  float keep_right = .20f, friends = .22f;
  std::function<float(float)> pace_rule;  // a mode can say how fast the station goes, whoever comes in

  bool files = true;  // people line up for an escalator; off under the rules before 2, when they shuffled over on the steps
  struct Body { float x = 0, z = 0, vx = 0, vz = 0; bool here = false; float yaw = 0; } player;
  bool punches = true;              // off when an older tape is being proven under the rules it was pressed in
  float punch_x = 0, punch_z = 0;   // a fist that landed, as a push away from whoever threw it. The player takes it next step
  bool punch_swung = false, shoved = false, tempers = true, parts = true; int force_temper = -1;  // rules 4: punch, shove or follow; 5: somebody you lean on steps aside
  static constexpr float WINDUP = .34f, CONTACT = .46f, SWING_END = 1.15f;

  int count() const { return static_cast<int>(x.size()); }
  bool walkable(float px, float pz) const { return plan->walkable(px, pz, doors); }
  // Half the people take whatever comes. The rest are waiting for one letter. Friends agree.
  float fussy(size_t i) const {  // 0 to 1, and under a half cares
    return share(dice[i], 9);
  }
  bool wants(size_t i, int train) const {
    const float pick = fussy(i) * 2;
    return pick >= 1 || static_cast<int>(pick * static_cast<float>(plan->trains[static_cast<size_t>(train)].services.size())) == doors.showing[static_cast<size_t>(train)];
  }
  // Which of the plan's grids this person follows to get somewhere.
  size_t route(size_t i, size_t to) const { return to * plan->tastes + (minds[i] ? proper[i] : taste[i]); }
  // On stairs and in the gates: is this the half that belongs to people coming the other way?
  bool wrong_half(size_t c, float hx, float hz) const {
    return plan->keeps_right(c, hx, hz) < -.3f;
  }
  float time() const { return static_cast<float>(steps) * TICK; }

  std::array<std::vector<float> *, 26> floats() { return {&anger, &apart, &swing, &annoyed, &reach, &anchor_x, &anchor_z, &stood, &out_for, &stuck, &packed, &x, &z, &vx, &vz, &yaw, &phase, &last_x, &last_z, &last_yaw, &last_phase, &pace, &luck, &pause, &rest, &lost}; }
  std::array<std::vector<uint8_t> *, 15> bytes() { return {&temper, &bumps, &proper, &minds, &kind, &who, &from, &goal, &heading, &part, &choices, &taste, &keeps_left, &looks, &place}; }

  void clear() {
    for (auto *v : floats()) v->clear();
    for (auto *v : bytes()) v->clear();
    group.clear(), dice.clear(), escapes.clear(), steps = 0, groups = 0;
  }

  static uint32_t scramble(uint32_t h) {
    h ^= h >> 16, h *= 2246822519u, h ^= h >> 13, h *= 3266489917u;
    return h ^ (h >> 16);
  }
  static float share(uint32_t dice, uint32_t k) { return static_cast<float>(scramble(dice + k * 2654435769u) >> 8) / 16777216.f; }  // 0 to 1

  // A row of random numbers that depends on nothing but where it starts.
  struct Row {
    uint32_t at;
    uint32_t next() { return scramble(at += 2654435769u); }
    float between(float a, float b) { return a + (b - a) * static_cast<float>(next() >> 8) / 16777216.f; }
  };

  // Fills the station. Everyone is already on the way from somewhere to somewhere, and so is everyone in the trains.
  void add(int n) {
    for (int k = 0; k < n;) {
      const uint32_t lot = scramble(seed ^ scramble(static_cast<uint32_t>(k)));
      const int size = company(lot, n - k), us = size > 1 ? ++groups : 0;
      const uint8_t start = pick(scramble(lot + 1), -1);
      Spot at{};
      for (int j = 0; j < size; j++, k++) {
        const size_t i = grow(us);
        become(i, lot, j, start);
        if (j == 0) at = underway(i), settle(i, at, 1.1f), at = {x[i], z[i]};
        else walk_with(i, at, j);
      }
    }
    float all = 0;
    for (const Goal &g : plan->goals) all += g.busy;
    for (const Goal &g : plan->goals) {
      if (g.train < 0) continue;
      const int people = static_cast<int>(STAY_ON * static_cast<size_t>(plan->trains[static_cast<size_t>(g.train)].cars)) + static_cast<int>(static_cast<float>(n) * getting_off * g.busy / all);
      for (int k = 0; k < people; k++) {
        const size_t i = grow(0);
        x[i] = g.spots[0].x, z[i] = g.spots[0].z;
      }
      arrive(g.train, 0);
    }
    last_x = x, last_z = z, last_yaw = yaw, last_phase = phase;
  }

  // A train is about to pull in. Whoever left on the last one is far away by now, so everybody in it is somebody new.
  // A few are going further. The rest get off here, out of every car. visit counts the trains on that track, and says who is on this one.
  void arrive(int train, int visit) {
    const uint32_t aboard = scramble(seed ^ scramble(0x7f000000u + static_cast<uint32_t>(train * 256 + visit)));
    const Berth &b = plan->trains[static_cast<size_t>(train)];
    size_t me = 0;
    while (plan->goals[me].train != train) me++;
    std::vector<size_t> in;
    for (size_t i = 0; i < x.size(); i++)
      if (plan->car[plan->zone[static_cast<size_t>(plan->cell(x[i], z[i]))]] == train) in.push_back(i);
    const size_t cars = static_cast<size_t>(b.cars), stay = std::min(cars * STAY_ON, in.size() - std::min(in.size(), cars * GET_OFF));
    size_t car = 0;
    for (size_t k = 0; k < in.size(); car++) {
      const bool off = k >= stay;
      const size_t left = in.size() - k, bare = stay + cars > car ? stay + cars - car : 1;  // cars that nobody gets off yet
      const uint32_t lot = scramble(aboard + static_cast<uint32_t>(off ? k - stay : k + 100000));
      const int size = off ? company(lot, static_cast<int>(left >= bare ? left - bare + 1 : 1)) : 1, us = size > 1 ? ++groups : 0;
      for (int j = 0; j < size; j++, k++) {
        const size_t i = in[k];
        group[i] = us;
        become(i, lot, j, static_cast<uint8_t>(me), off ? -1 : static_cast<int>(me));
        board(i, b, car % cars, off);
      }
    }
  }

  void step(Workers &cores) {
    int n = count();
    sort_into_cells(cores);
    last_x.swap(x), last_z.swap(z), last_yaw.swap(yaw), last_phase.swap(phase);
    cores.each(n, 256, [&](int a, int b) {
      for (int i = a; i < b; i++) move(static_cast<size_t>(i));
    });
    vx.swap(next_vx), vz.swap(next_vz);
    for (size_t i = 0; i < static_cast<size_t>(n); i++) {
      if (bumps[i]) {
        const float dx = player.x - x[i], dz = player.z - z[i], d = exact::hypot(dx, dz);
        if (d > .85f) apart[i] += TICK;  // latched: coming back does not erase having been apart
        annoyed[i] = std::max(0.f, annoyed[i] - TICK);
        if (swing[i] > 0) {
          const float was = swing[i];
          swing[i] += TICK;
          if (swing[i] < CONTACT && d > .72f) {  // they step in with the hit, on the floor there is
            const float nx = x[i] + dx / d * 1.15f * TICK, nz = z[i] + dz / d * 1.15f * TICK;
            if (walkable(nx, nz)) x[i] = nx, z[i] = nz;
          }
          if (was < CONTACT && swing[i] >= CONTACT && d < 1.08f && can_reach(i, player.x, player.z))
            punch_x = dx / std::max(d, .05f), punch_z = dz / std::max(d, .05f), punch_swung = temper[i] != 1, shoved = temper[i] == 1;
          if (swing[i] >= SWING_END) swing[i] = 0, bumps[i] = temper[i] == 2 && anger[i] > 0 ? 3 : 4, pause[i] = std::min(pause[i], .15f), looks[i] = AHEAD;
        }
        if (anger[i] > 0 && swing[i] == 0) {
          anger[i] -= TICK;
          const size_t a = static_cast<size_t>(plan->cell(x[i], z[i])), b = static_cast<size_t>(plan->cell(player.x, player.z));
          const bool stop = anger[i] <= 0 || (parts && d > 25) || plan->zone[a] != plan->zone[b] || plan->car[plan->zone[a]] >= 0 || plan->car[plan->zone[b]] >= 0 || plan->lane[a] || plan->lane[b] || plan->steep[b];
          if (stop) anger[i] = 0, bumps[i] = 4, pause[i] = 1.2f, looks[i] = AHEAD;
          else if (d < .85f && temper[i] == 2) temper[i] = 1, swing[i] = TICK, pause[i] = SWING_END + .1f;  // caught up: one shove, then done
          else if (d > .8f) {
            const float nx = x[i] + dx / d * 2.05f * TICK, nz = z[i] + dz / d * 2.05f * TICK;
            const size_t c = static_cast<size_t>(plan->cell(nx, nz));
            if (walkable(nx, nz) && plan->zone[c] == plan->zone[a] && !plan->lane[c] && !plan->steep[c] && plan->wall[c] > .35f) x[i] = nx, z[i] = nz;
            yaw[i] = exact::atan2(dx, dz), pause[i] = .2f, looks[i] = AT_YOU, phase[i] += TICK * 1.4f;
          }
        }
      }
      if (plan->goals[goal[i]].train < 0 && plan->left(route(i, goal[i]), static_cast<size_t>(plan->cell(x[i], z[i]))) < 1.5f) leave(i);
    }
  }

  // Close enough, on the same floor, with nothing between you. Stairs and a rail both say no.
  bool can_reach(size_t i, float px, float pz) const {
    const size_t a = static_cast<size_t>(plan->cell(x[i], z[i])), b = static_cast<size_t>(plan->cell(px, pz));
    if (plan->zone[a] != plan->zone[b] || plan->steep[a] || plan->steep[b] || std::fabs(plan->height(x[i], z[i]) - plan->height(px, pz)) > .22f) return false;
    for (float k : {.25f, .5f, .75f}) if (!walkable(x[i] + (px - x[i]) * k, z[i] + (pz - z[i]) * k)) return false;
    return who[i] != PHONE;  // everybody in the crowd is a grown-up on their feet; a phone in one hand and a bag in the other is the only pair of full hands here
  }

  // The player walked into them: knocked back a little, they stop and turn round to look.
  // The second time, after you have genuinely been apart, they stare. The third, they swing.
  void bump(size_t i, float push_x, float push_z, bool yours = false) {
    vx[i] += push_x, vz[i] += push_z;
    pause[i] = 1.4f + luck[i], looks[i] = AT_YOU;
    if (!yours || !punches || bumps[i] >= 4 || swing[i] > 0 || (bumps[i] && apart[i] < .7f) || !can_reach(i, player.x, player.z)) return;
    apart[i] = 0;
    if (++bumps[i] == 2) annoyed[i] = 1.6f, pause[i] = std::max(pause[i], 1.6f);
    else if (bumps[i] >= 3) {
        temper[i] = force_temper >= 0 ? static_cast<uint8_t>(force_temper) : tempers ? static_cast<uint8_t>(scramble(dice[i] ^ 0xA6E7u) % 3) : 0;
        int following = 0; for (float v : anger) following += v > 0;
        if (temper[i] == 2 && following >= 2) temper[i] = 1;
        annoyed[i] = 0, vx[i] = vz[i] = 0;
        if (temper[i] == 2) anger[i] = 8 + share(dice[i], 61) * 4, pause[i] = .2f;
        else swing[i] = TICK, pause[i] = SWING_END + .1f;
      }
      // Aim at the eye itself, a hand's length in front of the player, and shorten the baked
      // reach so the fist ends about 28 cm short of it rather than behind the camera.
      const float ex = player.x + exact::sin(player.yaw) * .33f, ez = player.z + exact::cos(player.yaw) * .33f;
      reach[i] = std::clamp((exact::hypot(ex - x[i], ez - z[i]) + .18f - .38f) / .72f, .30f, 1.2f);
  }

private:
  static constexpr float GRID = 1.f;
  static constexpr float getting_off = .35f;  // how many get off all the trains together, next to how many are in the station
  int gw = 0, gh = 0, groups = 0;
  std::vector<int> start, where;
  std::vector<float> sx, sz, svx, svz, next_vx, next_vz;
  std::vector<int> cell_of, spot_of, seat, sgroup;
  std::vector<size_t> sat;  // who has each seat
  struct Ghost { size_t who; float x, z; int cell; };
  std::vector<Ghost> ghosts;  // people near an edge, as they are felt on the other side of it
  struct Company { float x = 0, z = 0, count = 0; };
  std::vector<Company> friends_at;  // for each lot of friends, everyone's place in the real station added up
  unsigned steps = 0;

  // Depends only on who and when. Friends roll the same.
  float roll(size_t i, unsigned salt) const { return share(dice[i] ^ scramble(steps * 7 + salt), 0); }
  // And numbers for one person alone, a different row for each thing they are for.
  Row own(size_t i, uint32_t what) const { return {scramble(dice[i] + 977 * (place[i] + 1u)) ^ what}; }

  size_t grow(int friends_of) {
    for (auto *v : floats()) v->push_back(0);
    for (auto *v : bytes()) v->push_back(0);
    group.push_back(friends_of), dice.push_back(0), escapes.emplace_back();
    return x.size() - 1;
  }

  // How many people set out together.
  int company(uint32_t lot, int most) const {
    if (most < 2 || share(lot, 30) > friends / 2.4f / (1 - friends)) return 1;  // so this share of people have company
    return std::min(most, share(lot, 31) < .6f ? 2 : 3);
  }

  // One of the ways in or out, picked by how busy each one is. Streets only, if you like.
  uint8_t pick(uint32_t dice, int but_not, bool street = false) const {
    const int off = but_not < 0 ? -1 : plan->goals[static_cast<size_t>(but_not)].train, next = off < 0 ? -1 : plan->trains[static_cast<size_t>(off)].shares;  // nobody waits for the next train on the track they came in on
    auto weight = [&](size_t g) { return static_cast<int>(g) == but_not || (street && plan->goals[g].train >= 0) || (next >= 0 && plan->goals[g].train == next) ? 0.f : plan->goals[g].busy; };
    float all = 0;
    for (size_t g = 0; g < plan->goals.size(); g++) all += weight(g);
    float r = share(dice, 5) * all;
    size_t last = 0;
    for (size_t g = 0; g < plan->goals.size(); g++) {
      if (weight(g) <= 0) continue;
      last = g, r -= weight(g);
      if (r <= 0) break;
    }
    return static_cast<uint8_t>(last);
  }

  // Somebody new: who they are, where they came in, and where they are trying to get to. Friends share the dice.
  void become(size_t i, uint32_t lot, int which, uint8_t start, int end = -1) {
    dice[i] = lot, place[i] = static_cast<uint8_t>(which);
    Row mine = own(i, 1);
    float r = share(lot, 1);
    size_t w = 0;
    while (w + 1 < PERSONAS.size() && (r -= group[i] ? PERSONAS[w].together : PERSONAS[w].alone) > 0) w++;
    const Persona &p = PERSONAS[w];
    who[i] = static_cast<uint8_t>(w), pace[i] = (p.slow + (p.fast - p.slow) * share(lot, 2)) * (group[i] ? .85f : 1.f), pace[i] = pace_rule ? pace_rule(pace[i]) : pace[i], luck[i] = mine.between(0, 1), phase[i] = last_phase[i] = mine.between(0, 1);
    for (int t = 0; t < 40; t++)
      if (kind[i] = static_cast<uint8_t>(mine.next() % kinds.size()); kinds[kind[i]].clothes & p.wears) break;
    keeps_left[i] = share(lot, 3) < p.wrong_side, taste[i] = static_cast<uint8_t>(plan->taste(share(lot, 4), keeps_left[i])), proper[i] = static_cast<uint8_t>(plan->taste(share(lot, 4), false)), minds[i] = 0;
    from[i] = start, goal[i] = heading[i] = end < 0 ? pick(scramble(lot), start) : static_cast<uint8_t>(end);
    bumps[i] = 0, apart[i] = 9, swing[i] = annoyed[i] = anger[i] = 0, temper[i] = 0;
    pause[i] = lost[i] = stuck[i] = packed[i] = stood[i] = out_for[i] = 0, anchor_x[i] = anchor_z[i] = 1e9f, escapes[i].clear(), looks[i] = AHEAD, part[i] = 255, choices[i] = 0, vx[i] = vz[i] = 0;
  }

  // Follows a route until this much of it is left, or something is in the way.
  Spot follow(size_t route, Spot at, float stop) const {
    for (int i = 0; i < 6000; i++) {
      const size_t c = static_cast<size_t>(plan->cell(at.x, at.z));
      const uint8_t w = plan->way(route, c);
      if (w == FloorPlan::STUCK || plan->left(route, c) <= stop) break;
      const float a = static_cast<float>(w) / 254 * 6.2831853f, nx = at.x + exact::sin(a) * FloorPlan::CELL, nz = at.z + exact::cos(a) * FloorPlan::CELL;
      if (walkable(nx, nz)) at = {nx, nz};
      else if (walkable(nx, at.z)) at.x = nx;
      else if (walkable(at.x, nz)) at.z = nz;
      else break;
      if (const uint8_t k = plan->hop_at(static_cast<size_t>(plan->cell(at.x, at.z)), doors)) at.x += plan->hops[k].x, at.z += plan->hops[k].z;
    }
    return at;
  }

  // Where they have got to by now: part of the way, or there already and waiting for their train.
  Spot underway(size_t i) {
    Row mine = own(i, 2);
    const size_t r = route(i, goal[i]);
    const Goal &a = plan->goals[from[i]], &b = plan->goals[goal[i]];
    auto beside = [&](int train, size_t door, float off, float along) {
      const Berth &t = plan->trains[static_cast<size_t>(train)];
      const Spot d = t.doors[door];
      const Frame at{d.x + t.home.x, d.z + t.home.z, t.track(t.how_far(d)).at.turn};
      Spot s = at.at(off * t.side, along);
      for (float more = .25f; more < 2 && !walkable(s.x, s.z); more += .25f) s = at.at((off + more) * t.side, along);  // the platform is further off on a curve
      return s;
    };
    Spot start{};
    for (int t = 0; t < 40 && (t == 0 || !walkable(start.x, start.z)); t++) start = a.train < 0 ? a.spots[mine.next() % a.spots.size()] : beside(a.train, mine.next() % plan->trains[static_cast<size_t>(a.train)].doors.size(), .9f, 0);
    const float whole = plan->left(r, static_cast<size_t>(plan->cell(start.x, start.z))), gone = mine.between(0, whole + (b.train < 0 ? 0 : 50 * pace[i]));
    if (gone < whole) return follow(r, start, whole - gone);
    const std::vector<Spot> &doors = plan->trains[static_cast<size_t>(b.train)].doors;
    for (int t = 0; t < 60; t++) {
      const size_t door = mine.next() % doors.size();
      const float off = mine.between(.9f, 3.2f), along = mine.between(-2.4f, 2.4f);
      const Spot s = beside(b.train, door, off, along);
      if (walkable(s.x, s.z) && plan->left(r, static_cast<size_t>(plan->cell(s.x, s.z))) < 14) return s;
    }
    return start;
  }

  bool fits(float px, float pz) const {
    const size_t c = static_cast<size_t>(plan->cell(px, pz));
    return walkable(px, pz) && !plan->door[c] && !plan->hop[c] && !plan->onto[c][0] && !(player.here && exact::hypot(px - player.x, pz - player.z) < 1.1f);
  }

  // An escalator ahead, and where its two files run. The steps are a metre across in both stations, so
  // a file is halfway to that: a body clears the skirt and the file beside it.
  struct Belt {
    Spot along, right;
    float off = 0, run = 0;  // this person, from the middle of the steps to the right, and along from the foot
    bool on = false;
  };
  bool belt_lane(size_t route, float px, float pz, Belt &found) const {
    if (!files) return false;
    const size_t c = static_cast<size_t>(plan->cell(px, pz));
    if (!plan->belt_file[c]) return false;
    const Spot right{static_cast<float>(plan->belt_x[c]) / 127, static_cast<float>(plan->belt_z[c]) / 127}, along{right.z, -right.x};
    if (!plan->belt[c]) {
      // The floor before the comb is also a way past it, so only line up if the route really gets on.
      Spot at{px, pz};
      bool gets_on = false;
      for (int k = 0; k <= 16 && !gets_on; k++) {
        const size_t there = static_cast<size_t>(plan->cell(at.x, at.z));
        gets_on = plan->belt[there] && plan->belt_file[there] == plan->belt_file[c];
        const uint8_t w = plan->way(route, there);
        if (w == FloorPlan::STUCK) return false;
        const float a = static_cast<float>(w) / 254.f * 2 * PI_F;
        at.x += exact::sin(a) * .25f, at.z += exact::cos(a) * .25f;
        if (!walkable(at.x, at.z)) return false;
        if (const uint8_t hop = plan->hop_at(static_cast<size_t>(plan->cell(at.x, at.z)), doors)) at.x += plan->hops[hop].x, at.z += plan->hops[hop].z;
      }
      if (!gets_on) return false;
    }
    found = {along, right, plan->belt_off[c] + (px - plan->x0 - (static_cast<float>(c % static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * right.x +
                                 (pz - plan->z0 - (static_cast<float>(c / static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * right.z,
             plan->belt_run[c] + (px - plan->x0 - (static_cast<float>(c % static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * along.x +
                                 (pz - plan->z0 - (static_cast<float>(c / static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * along.z,
             static_cast<bool>(plan->belt[c])};
    return true;
  }
  // Which file: the right to stand, the left to walk. About one rider in ten keeps left everywhere
  // else too, and now and then one of a pair stands beside a friend rather than behind them.
  float belt_side(size_t i) const {
    if (luck[i] >= RIDES) return -.25f;
    const bool beside = group[i] && place[i] && share(dice[i], 42) < .2f;
    return (plan->hard.people ? beside : keeps_left[i] != beside) ? -.25f : .25f;  // Fulton quiet down banks mostly catch left-keeping routes, and they still stand on the right there
  }

  // Finds them a place to stand near here.
  void settle(size_t i, Spot at, float reach) {
    x[i] = at.x, z[i] = at.z;
    const uint8_t zone = plan->zone[static_cast<size_t>(plan->cell(at.x, at.z))];
    Row mine = own(i, 3);
    for (int t = 0; t < 30; t++) {
      const float px = at.x + mine.between(-reach, reach), pz = at.z + mine.between(-reach, reach);
      if (!fits(px, pz) || plan->zone[static_cast<size_t>(plan->cell(px, pz))] != zone) continue;
      x[i] = px, z[i] = pz;
      break;
    }
    part[i] = zone;
    if (Belt b; plan->belt[static_cast<size_t>(plan->cell(x[i], z[i]))] && belt_lane(route(i, goal[i]), x[i], z[i], b)) {  // already halfway up: already in a file
      const float px = x[i] + b.right.x * (belt_side(i) - b.off), pz = z[i] + b.right.z * (belt_side(i) - b.off);
      if (walkable(px, pz)) x[i] = px, z[i] = pz;
    }
    if (const uint8_t w = plan->way(route(i, goal[i]), static_cast<size_t>(plan->cell(x[i], z[i]))); w != FloorPlan::STUCK) yaw[i] = static_cast<float>(w) / 254 * 2 * PI_F;
  }

  // Beside a friend, a shoulder apart.
  void walk_with(size_t i, Spot at, int along) {
    const uint8_t w = plan->way(route(i, goal[i]), static_cast<size_t>(plan->cell(at.x, at.z)));
    yaw[i] = w == FloorPlan::STUCK ? 0 : static_cast<float>(w) / 254 * 2 * PI_F;
    settle(i, at, .2f);
    if (files && plan->belt[static_cast<size_t>(plan->cell(x[i], z[i]))]) return;
    for (float side : {1.f, -1.f}) {
      const float s = side * ABREAST * static_cast<float>(along), px = at.x + exact::cos(yaw[i]) * s, pz = at.z - exact::sin(yaw[i]) * s;
      if (!fits(px, pz)) continue;
      x[i] = px, z[i] = pz;
      break;
    }
  }

  // A place in this car: by the doors for people getting off, further in for the rest.
  void board(size_t i, const Berth &b, size_t car, bool off) {
    Row mine = own(i, 4);
    const Car &c = plan->cars[static_cast<size_t>(b.car)];
    const Frame f = b.car_at(static_cast<int>(car), c).at;
    const float door = c.doors[static_cast<size_t>(share(dice[i], 6) * static_cast<float>(c.doors.size()))];  // friends get off at the same one
    for (int t = 0; t < 40; t++) {
      const float from_door = off ? mine.between(-.9f, .9f) : mine.between(-2.4f, 2.4f), room = std::fabs(from_door) < .6f ? .9f : .28f;  // between the knees of people sitting down
      const Spot p = f.at(off ? b.side * (mine.between(-.7f, c.half - .4f) - .1f * static_cast<float>(place[i])) : mine.between(-room, room), door + from_door);
      if (!fits(p.x, p.z)) continue;
      x[i] = p.x, z[i] = p.z;
      break;
    }
    last_x[i] = x[i], last_z[i] = z[i], last_yaw[i] = yaw[i] = off ? exact::atan2(b.out({x[i], z[i]}).x, b.out({x[i], z[i]}).z) + mine.between(-.6f, .6f) : mine.between(-PI_F, PI_F);
  }

  // Gone, down the street and out of sight. Somebody new comes in from another one. Friends make the same choices without asking.
  void leave(size_t i) {
    const uint32_t next = scramble(dice[i] + 1);
    const uint8_t in = pick(next, -1, true);
    become(i, next, place[i], in);
    Row mine = own(i, 5);
    const std::vector<Spot> &ends = plan->goals[in].spots;
    const Spot e = ends[next % ends.size()];
    float ox = static_cast<float>(next >> 16 & 255) / 58.f - 2.2f, oz = static_cast<float>(next >> 24) / 58.f - 2.2f;
    for (int t = 0; t < 40; t++) {
      float nx = e.x + ox, nz = e.z + oz;
      if (group[i]) nx += mine.between(-.5f, .5f), nz += mine.between(-.5f, .5f);
      ox = mine.between(-2.2f, 2.2f), oz = mine.between(-2.2f, 2.2f);
      if (!walkable(nx, nz)) continue;
      x[i] = nx, z[i] = nz;
      if (exact::hypot(nx - e.x, nz - e.z) > 1.6f) break;
    }
    last_x[i] = x[i], last_z[i] = z[i];
  }

  // The way splits here. Whoever has forgotten which one is theirs takes another, and finds out later.
  void choose(size_t i, size_t spot) {
    const uint32_t now = scramble(dice[i] ^ scramble(part[i] * 977u + ++choices[i]));
    heading[i] = goal[i];
    if (share(now, 1) >= PERSONAS[who[i]].forgets) return;
    const int right = plan->way(route(i, goal[i]), spot);
    for (uint32_t k = 0; k < 10; k++) {
      const size_t g = scramble(now + k) % plan->goals.size();
      const int w = plan->way(route(i, g), spot), apart = std::abs(w - right);
      if (g == goal[i] || w == FloorPlan::STUCK || std::min(apart, 254 - apart) < 45) continue;  // that would be the same way
      heading[i] = static_cast<uint8_t>(g), lost[i] = 5 + 9 * share(now, 2);
      return;
    }
    stop(i, share(now, 3), AROUND);
  }
  void stop(size_t i, float luck, Look where) { pause[i] = std::max(pause[i], (1 + PERSONAS[who[i]].standing * (.4f + 1.2f * luck)) * (1 - .6f * packed[i])), looks[i] = where; }

  int grid_cell(float px, float pz) const {
    int cx = std::clamp(static_cast<int>((px - plan->x0) / GRID) + 2, 2, gw - 3), cz = std::clamp(static_cast<int>((pz - plan->z0) / GRID) + 2, 2, gh - 3);
    return cz * gw + cx;
  }

  void sort_into_cells(Workers &cores) {
    size_t n = x.size();
    gw = static_cast<int>(static_cast<float>(plan->w) * FloorPlan::CELL / GRID) + 5, gh = static_cast<int>(static_cast<float>(plan->h) * FloorPlan::CELL / GRID) + 5;
    for (auto *v : {&next_vx, &next_vz}) v->resize(n);
    cell_of.resize(n), spot_of.resize(n), seat.resize(n);
    cores.each(static_cast<int>(n), 2048, [&](int a, int b) {
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) cell_of[i] = grid_cell(x[i], z[i]);
    });
    auto line_up = [&] {
      start.assign(static_cast<size_t>(gw * gh) + 1, 0);
      for (int c : cell_of) start[static_cast<size_t>(c) + 1]++;
      for (const Ghost &g : ghosts) start[static_cast<size_t>(g.cell) + 1]++;
      for (size_t c = 1; c < start.size(); c++) start[c] += start[c - 1];
      sat.resize(n + ghosts.size());
      where.assign(start.begin(), start.end() - 1);
      // Always in the same order inside a cell, whoever was there first, because adding numbers up in another order rounds them differently.
      for (size_t i = 0; i < n; i++) {
        const size_t c = static_cast<size_t>(cell_of[i]);
        int s = where[c]++;
        for (; s > start[c] && luck[sat[static_cast<size_t>(s - 1)]] > luck[i]; s--) sat[static_cast<size_t>(s)] = sat[static_cast<size_t>(s - 1)], seat[sat[static_cast<size_t>(s)]] = s;
        sat[static_cast<size_t>(s)] = i, seat[i] = s;
      }
    };
    ghosts.clear();
    friends_at.assign(static_cast<size_t>(groups) + 1, {});
    if (steps++ % 60 == 0) line_up(), sit_together(n);
    for (size_t i = 0; i < n; i++) {
      spot_of[i] = plan->cell(x[i], z[i]);
      const Spot s = plan->shift[plan->zone[static_cast<size_t>(spot_of[i])]];
      Company &all = friends_at[static_cast<size_t>(group[i])];
      all.x += x[i] + s.x, all.z += z[i] + s.z, all.count++;
      if (uint8_t k = plan->twin_at(static_cast<size_t>(spot_of[i]), doors)) {
        float gx = x[i] + plan->hops[k].x, gz = z[i] + plan->hops[k].z;
        ghosts.push_back({i, gx, gz, grid_cell(gx, gz)});
      }
    }
    std::ranges::sort(ghosts, {}, [&](const Ghost &g) { return luck[g.who]; });
    line_up();
    for (auto *v : {&sx, &sz, &svx, &svz}) v->resize(n + ghosts.size());
    sgroup.resize(n + ghosts.size());
    auto sit = [&](size_t to, size_t i, float px, float pz) { sx[to] = px, sz[to] = pz, svx[to] = vx[i], svz[to] = vz[i], sgroup[to] = group[i]; };
    cores.each(static_cast<int>(n), 2048, [&](int a, int b) {
      for (size_t i = static_cast<size_t>(a); i < static_cast<size_t>(b); i++) sit(static_cast<size_t>(seat[i]), i, x[i], z[i]);
    });
    for (const Ghost &g : ghosts) sit(static_cast<size_t>(where[static_cast<size_t>(g.cell)]++), g.who, g.x, g.z);
  }

  // People close together in the station end up close together in memory, so a step reads far less of it.
  void sit_together(size_t n) {
    auto shuffle = [&](auto &v) {
      auto moved = v;
      for (size_t i = 0; i < n; i++) moved[static_cast<size_t>(seat[i])] = v[i];
      v.swap(moved);
    };
    for (auto *v : floats()) shuffle(*v);
    for (auto *v : bytes()) shuffle(*v);
    shuffle(group), shuffle(dice), shuffle(cell_of), shuffle(escapes);
    for (size_t i = 0; i < n; i++) seat[i] = static_cast<int>(i);
  }

  void move(size_t i) {
    float px = last_x[i], pz = last_z[i], ux = vx[i], uz = vz[i];
    const int here = spot_of[i];
    const size_t spot = static_cast<size_t>(here);
    const Spot carry = plan->belts[plan->belt[spot]];
    const Persona &persona = PERSONAS[who[i]];
    // The more crowded it gets, the more everybody goes by the rules: keep right, single file, no stopping.
    const float rules = packed[i];
    minds[i] = rules > (minds[i] ? .25f : .4f);
    const bool lefty = keeps_left[i] && !minds[i];
    if (pause[i] > 0) {
      pause[i] -= TICK;
      if (pause[i] <= 0) looks[i] = AHEAD;
    } else if (!plan->lane[spot] && !plan->door[spot] && !plan->onto[spot][0] && roll(i, 1) < TICK * persona.stops / 60 * (1 - rules)) {
      stop(i, roll(i, 2), who[i] == TOURIST ? AROUND : AHEAD);
    }
    if (const uint8_t zone = plan->zone[spot]; zone != part[i]) {
      part[i] = zone;
      if (plan->splits[zone]) choose(i, spot);
    }
    if (heading[i] != goal[i] && !plan->lane[spot] && ((lost[i] -= TICK) <= 0 || plan->left(route(i, heading[i]), spot) < 3)) heading[i] = goal[i], stop(i, roll(i, 3), AROUND);

    const float room = persona.makes_room + (1 - persona.makes_room) * rules;
    const int riding = plan->car[plan->zone[spot]];
    int bound = heading[i] == goal[i] ? plan->goals[goal[i]].train : -1;
    if (bound >= 0 && riding < 0 && fussy(i) >= .5f && doors.shut[static_cast<size_t>(bound)])
      if (const int other = plan->trains[static_cast<size_t>(bound)].shares; other >= 0 && !doors.shut[static_cast<size_t>(other)]) {  // the other kind of train on that track will do
        uint8_t g = 0;
        while (plan->goals[g].train != other) g++;
        goal[i] = heading[i] = g, bound = other;
      }
    const size_t taste = route(i, heading[i]);
    const float left = plan->left(taste, spot);
    float wish_x = 0, wish_z = 0, pace = this->pace[i] * (plan->steep[spot] ? FloorPlan::STAIRS : 1.f);
    const uint8_t w = plan->way(taste, spot);
    float a = static_cast<float>(w) / 254.f * 2 * PI_F;
    Belt going;
    const bool escalator = riding < 0 && belt_lane(taste, px, pz, going);
    // How far back from the platform edge they are, which is a different question from how far their route
    // still has to go. That route ends at a seat in their own car and counts the car double and their taste in
    // corridors on top, so it still reads ten or fifteen at the lip of the platform, with no way to tell the
    // last metre from five metres along the platform. Waiting on that number alone, most people never waited
    // at all: they walked at the tracks, stood on the yellow strip, and the way out they found after three
    // seconds of getting nowhere took some of them through the shut doors.
    const int lip = riding < 0 ? plan->edge_train[spot] : -1;
    const Spot out{static_cast<float>(plan->edge_x[spot]) / 127, static_cast<float>(plan->edge_z[spot]) / 127};
    const float back = plan->edge[spot] + (px - plan->x0 - (static_cast<float>(spot % static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * out.x +
                       (pz - plan->z0 - (static_cast<float>(spot / static_cast<size_t>(plan->w)) + .5f) * FloorPlan::CELL) * out.z;
    auto this_track = [&](int t) { return lip >= 0 && t >= 0 && (t == lip || t == plan->trains[static_cast<size_t>(lip)].shares); };
    const bool boarding = bound >= 0 && this_track(bound) && !doors.shut[static_cast<size_t>(bound)] && wants(i, bound) && doors.opened[static_cast<size_t>(bound)] >= room * (1.5f + 3 * luck[i]);
    // Their way leads across this edge, rather than along the platform to a car further down. Somebody lost
    // counts too: they are waiting for a train here until they notice they have it wrong.
    const bool at_their_door = lip >= 0 && !boarding && this_track(plan->goals[heading[i]].train) && w != FloorPlan::STUCK && -(exact::sin(a) * out.x + exact::cos(a) * out.z) > .25f;
    const float stand_back = at_their_door ? .85f + luck[i] * .9f : .70f;  // behind the yellow, some people well behind it
    // On the platform with no train in, or not the one they want: a step or more back from the doors. Most people let others off first.
    const bool waits = (bound >= 0 && riding < 0 && left < 4.6f + luck[i] * 9 && (doors.shut[static_cast<size_t>(bound)] || !wants(i, bound) || doors.opened[static_cast<size_t>(bound)] < room * (1.5f + 3 * luck[i]))) ||
                       (at_their_door && back < stand_back && back > stand_back - .30f);
    const bool rides = plan->belt[spot] && luck[i] < RIDES;
    const bool aboard = riding >= 0 && !plan->door[spot] && (doors.shut[static_cast<size_t>(riding)] || (bound == riding && (from[i] == goal[i] || left < .3f + luck[i] * 1.6f)));
    const bool still = pause[i] > 0 || waits || aboard || rides;
    rest[i] = std::clamp(rest[i] + (still ? TICK : -TICK) / .28f, 0.f, 1.f);
    // Trying to walk and getting nowhere, measured the way a person would notice it: still within a step of
    // where they were a few seconds ago. Bouncing in a lane or pacing between two cells is movement, so the
    // older stuck timer never saw it. Waiting for a train, riding one, standing on an escalator and reading a
    // sign are all still on purpose and do not count. Then the plan finds a real way out over the floor there
    // is now, and they follow that and nothing else for a while: no drifting, no keeping to a side, no waiting
    // for friends across a bank of turnstiles. People still step aside for each other, because the way out
    // does not know where anybody is standing.
    if (still || exact::hypot(px - anchor_x[i], pz - anchor_z[i]) > .6f) anchor_x[i] = px, anchor_z[i] = pz, stood[i] = 0;
    else stood[i] += TICK;
    if (!still && stood[i] > 3 && (packed[i] < .45f || w == FloorPlan::STUCK || !walkable(px, pz))) {  // again from where they are, if a way out did not work either. A crush is a queue, not a lost way, and everybody finding their own way out of one jams it solid, but somebody in a cell with no way on needs one however busy it is
      escapes[i] = plan->way_out(taste, px, pz, doors, [&](size_t, Spot at) { return walkable(at.x, at.z); });  // people are not walls, they step aside, and treating them as walls made the search walk the whole station
      out_for[i] = 15, stood[i] = -12;  // and not again for a while, however it goes
    }
    if (out_for[i] > 0 && (out_for[i] -= TICK) <= 0) escapes[i].clear();
    const Spot *step = still ? nullptr : FloorPlan::next_step(escapes[i], px, pz);
    if (step) a = exact::atan2(step->x - px, step->z - pz), wish_x = exact::sin(a) * pace, wish_z = exact::cos(a) * pace;
    else if (!still) {
      a += (exact::sin(time() * .8f + luck[i] * 40) * .45f + exact::sin(time() * .31f + luck[i] * 90) * .35f) * persona.drifts * (1 - .8f * rules);
      if (w != FloorPlan::STUCK) wish_x = exact::sin(a) * pace, wish_z = exact::cos(a) * pace;
    }

    // Everyone within reach: step aside for people we would brush past, never overlap, and stay level with friends.
    float fx = 0, fz = 0, tx = 0, tz = 0, ahead = 0, spread = 0, close_by = 0;
    float hx = wish_x / (pace + 1e-6f), hz = wish_z / (pace + 1e-6f);
    const float my_side = lefty ? -keep_right : keep_right;
    const int mine = group[i] ? group[i] : -1;
    auto look = [&](const float *ox, const float *oz, const float *ovx, const float *ovz, const int *og, int m) {
      for (int k = 0; k < m; k++) {
        float dx = ox[k] - px, dz = oz[k] - pz, d2 = dx * dx + dz * dz;
        float wx = ux - ovx[k], wz = uz - ovz[k];
        float t = (dx * wx + dz * wz) / (wx * wx + wz * wz + .04f);
        t = t < 0 ? 0.f : t > 2.2f ? 2.2f : t;
        // How far apart we will be at the closest moment, nudged so that we meet people on our left and overtake on theirs.
        float bias = ux * ovx[k] + uz * ovz[k] > 0 ? -.5f * my_side : my_side;
        float qx = dx - wx * t + uz * bias, qz = dz - wz * t - ux * bias, q = std::sqrt(qx * qx + qz * qz) + 1e-4f;
        float in_reach = d2 < REACH * REACH && d2 > 1e-8f ? 1.f : 0.f, pal = og[k] == mine ? in_reach : 0.f, other = in_reach - pal;
        float side = (q < .78f ? .78f - q : 0.f) * (2.2f - t) * other / q;
        fx -= qx * side, fz -= qz * side, close_by += in_reach;
        float d = std::sqrt(d2) + 1e-4f, touch = (d < SHOULDERS ? SHOULDERS - d : 0.f) * in_reach / d;
        tx -= dx * touch, tz -= dz * touch;
        float front = dx * hx + dz * hz, across = dx * hz - dz * hx, off = across < 0 ? -across : across;
        ahead += front > .15f && front < 1.0f && off < .3f ? (1.0f - front) * other : 0.f;
        spread += (off < ABREAST ? off - ABREAST : off > 2 * ABREAST ? off - 2 * ABREAST : 0.f) * (across < 0 ? -pal : pal);
      }
    };
    int cx = cell_of[i] % gw, cz = cell_of[i] / gw;
    for (int r = cz - 2; r <= cz + 2; r++) {
      int a = start[static_cast<size_t>(r * gw + cx - 2)], b = start[static_cast<size_t>(r * gw + cx + 3)];
      look(&sx[0] + a, &sz[0] + a, &svx[0] + a, &svz[0] + a, &sgroup[0] + a, b - a);
    }
    packed[i] += (std::clamp((close_by - 1) / 6, 0.f, 1.f) - packed[i]) * std::min(1.f, TICK * 2);
    fx *= room, fz *= room;
    if (player.here) {
      // Most people do not make room for you. A few see you coming.
      float was_x = fx, was_z = fz, heed = persona.makes_room < 1 || group[i] ? 0.f : luck[i] < .35f ? 1.f : .3f;
      const int nobody = 0;
      look(&player.x, &player.z, &player.vx, &player.vz, &nobody, 1);
      if (uint8_t k = plan->twin_at(static_cast<size_t>(plan->cell(player.x, player.z)), doors)) {
        float gx = player.x + plan->hops[k].x, gz = player.z + plan->hops[k].z;
        look(&gx, &gz, &player.vx, &player.vz, &nobody, 1);
      }
      fx = was_x + (fx - was_x) * heed, fz = was_z + (fz - was_z) * heed;
    }

    float nx = ux * .8f, nz = uz * .8f;
    if (rides && files) {
      nx = nz = 0;  // they picked a file on the way in, and the steps do the rest
      if (escalator && going.on && plan->hard.people) { const float over = std::clamp((belt_side(i) - going.off) * 2.f, -.4f, .4f); nx = going.right.x * over, nz = going.right.z * over; }
    }
    else if (rides) {  // before the files: stand on the right, walk on the left. Not everybody knows that
      const float fast = exact::hypot(carry.x, carry.z) * (lefty ? -1.f : 1.f), rx = -carry.z / fast, rz = carry.x / fast, go = walkable(px + rx * .3f, pz + rz * .3f) ? .3f : 0.f;
      nx = rx * go, nz = rz * go;
    }
    if (!still) {
      wish_x *= 1 / (1 + ahead * (step ? .35f : 1.1f)), wish_z *= 1 / (1 + ahead * (step ? .35f : 1.1f));
      if (const Company &all = friends_at[static_cast<size_t>(group[i])]; group[i] && all.count > 1 && stuck[i] < 1 && !step && !escalator && !plan->lane[spot]) {  // single file on stairs and in the gates, or friends hold each other across the channels
        // Side by side with friends. Whoever gets ahead waits, and whoever falls behind hurries.
        const Spot s = plan->shift[plan->zone[spot]];
        const float dx = (all.x - px - s.x) / (all.count - 1) - px - s.x, dz = (all.z - pz - s.z) / (all.count - 1) - pz - s.z, front = dx * hx + dz * hz, across = dx * hz - dz * hx;
        if (exact::hypot(dx, dz) < 15) {
          const float pull = std::clamp(front, -.8f, .8f) * 1.3f * (1 - .6f * rules), part = (1 - rules) * std::clamp(spread + (std::fabs(across) > 1.6f ? across * .5f : 0.f), -.6f, .6f) * 1.3f;
          wish_x += hx * pull + hz * part, wish_z += hz * pull - hx * part;
        }
      }
      if (!step && !lefty && wrong_half(spot, hx, hz)) {  // over to the right side of the stairs
        const float over = pace * (.35f + .65f * rules);
        wish_x -= hz * over, wish_z += hx * over;
      }
      if (lip >= 0 && !boarding && back < stand_back) {
        // Nobody walks at the tracks unless they are getting on. The part of the way that leads across the
        // edge goes, and what is left walks them along the platform and back behind the yellow, so a train
        // pulling out leaves people stepping back from it and somebody the crowd shoved gets out of the strip.
        if (const float into = -(wish_x * out.x + wish_z * out.z); into > 0) wish_x += out.x * into, wish_z += out.z * into;
        const float step_back = std::min(pace, (stand_back - back) * 2.5f) * (1 - .4f * rules);
        wish_x += out.x * step_back, wish_z += out.z * step_back;
      }
      if (escalator && !step) {
        // Everybody lines up before the comb, so nobody has to slide across the steps: stand on the
        // right, walk on the left, one behind the other. People behind are how a queue forms, so the
        // way in stays two files wide and the foot stays clear.
        const float over = std::clamp((belt_side(i) - going.off) * 5.f, -.9f, .9f), across = wish_x * going.right.x + wish_z * going.right.z;  // the compass itself arrives left of the middle at some of them
        wish_x += going.right.x * (over - across), wish_z += going.right.z * (over - across);
      }
      float ax = (wish_x - ux) * 3.2f + fx * 3.4f, az = (wish_z - uz) * 3.2f + fz * 3.4f;
      nx = ux + ax * TICK, nz = uz + az * TICK;
      float v = std::sqrt(nx * nx + nz * nz), top = pace * 1.25f;
      if (v > top) nx *= top / v, nz *= top / v;
      if (escalator && going.on && plan->hard.people) {
        // A paired bank can put somebody on from the side of a landing, past where the queue forms. They still settle into their file on the first steps.
        const float over = std::clamp((belt_side(i) - going.off) * 3.f, -.6f, .6f), across = nx * going.right.x + nz * going.right.z;
        nx += going.right.x * (over - across), nz += going.right.z * (over - across);
      }
      if (escalator && !step && going.run > -2 && !going.on) {
        // The last two metres, the file holds against the crowd at the foot too, or everybody who
        // lined up for it is nudged back to the middle of the comb before they step on.
        const float over = std::clamp((belt_side(i) - going.off) * 5.f, -.9f, .9f), across = nx * going.right.x + nz * going.right.z;
        nx += going.right.x * (over - across), nz += going.right.z * (over - across);
      }
    }
    float gap = plan->wall[spot], off_x = 0, off_z = 0;
    if (gap < .75f) {
      int gx = here % plan->w, gz = here / plan->w;
      float sx_ = plan->wall[static_cast<size_t>(plan->at(gx + 1, gz))] - plan->wall[static_cast<size_t>(plan->at(gx - 1, gz))];
      float sz_ = plan->wall[static_cast<size_t>(plan->at(gx, gz + 1))] - plan->wall[static_cast<size_t>(plan->at(gx, gz - 1))];
      float s = std::sqrt(sx_ * sx_ + sz_ * sz_) + 1e-4f, push = (.75f - gap) * (still ? .05f : step || stuck[i] > 1 ? 0.f : .8f);  // two people face to face in a turnstile press against the sides to get by
      float ox = sx_ / s * push, oz = sz_ / s * push, back = std::min(0.f, ox * hx + oz * hz);  // a wall can nudge you sideways but never turn you back
      // The nudge moves this step only and is not left in the velocity. Left there, it came back every step on top
      // of itself, because the legs only close a tenth of the gap to the pace somebody wants in one step. In a
      // turnstile lane the sideways part soon outweighed the walking, the speed cap above then shrank the whole
      // of it, and the part that was going anywhere was what got shrunk. Somebody alone in an open lane bounced
      // between its sides without ever getting through it, and the bouncing read as walking, so stuck never rose
      // far enough to switch the nudge off.
      off_x = ox - back * hx, off_z = oz - back * hz;
    }
    if (escalator && going.run > -2) {
      // A shove, a wall, or somebody squeezing past can move a person along their file, not out of it.
      // Left whole, they were back in the middle within a few seconds however they stepped on.
      const float wall = off_x * going.along.x + off_z * going.along.z;
      off_x = going.along.x * wall, off_z = going.along.z * wall;
      const float along = tx * going.along.x + tz * going.along.z;
      tx = going.along.x * along, tz = going.along.z * along;
    }
    float qx = px + (nx + carry.x + off_x) * TICK + std::clamp(tx, -.08f, .08f) * .5f, qz = pz + (nz + carry.z + off_z) * TICK + std::clamp(tz, -.08f, .08f) * .5f;
    if (const float over = (qz - pz) * hx - (qx - px) * hz; !still && !step && !lefty && over < 0 && wrong_half(static_cast<size_t>(plan->cell(qx, qz)), hx, hz) && !wrong_half(spot, hx, hz))
      qx += hz * over, qz -= hx * over;  // and nobody steps out into the people coming the other way
    if (plan->door[spot] && doors.shut[plan->door[spot] - 1u]) {  // caught in the doors: in if it is their train, out if it is not
      const Berth &b = plan->trains[plan->door[spot] - 1u];
      const float way_in = goal[i] == from[i] || plan->goals[goal[i]].train == plan->door[spot] - 1 ? 1.8f : -1.8f;
      const Spot out = b.out({px, pz});
      qx = px - out.x * way_in * TICK, qz = pz - out.z * way_in * TICK;
    } else if (plan->onto[spot][0] && !plan->leads_into(spot, doors)) {  // caught past a shared platform's edge as the doors shut: back onto it
      qx = px + out.x * 1.8f * TICK, qz = pz + out.z * 1.8f * TICK;
    } else {
      // A way out may squeeze the metre out of a pocket, which is the one time its next step is far away,
      // so that step is not held to the floor the way the rest of it is. Held to nothing, it went through
      // columns as readily as round them. Shut doors, the strip past a shared platform's edge and the side
      // of a car are shut to everybody either way, because the way out a person pressing against a closed
      // train found was through it, and the doors then shoved them the rest of the way in.
      const bool pocket = step && exact::hypot(step->x - px, step->z - pz) > .8f;
      auto may = [&](float x, float z) {
        const size_t c = static_cast<size_t>(plan->cell(x, z));
        return (pocket || !walkable(px, pz) || walkable(x, z)) && !(plan->door[c] && doors.shut[plan->door[c] - 1u]) && !(plan->onto[c][0] && !plan->leads_into(c, doors)) && plan->through_the_doors(px, pz, x, z, doors);
      };
      if (!may(qx, qz)) {
        if (may(qx, pz)) qz = pz, nz = 0;
        else if (may(px, qz)) qx = px, nx = 0;
        else qx = px, qz = pz, nx = nz = 0;
      }
    }
    if (Belt there; plan->belt[static_cast<size_t>(plan->cell(qx, qz))] && belt_lane(taste, qx, qz, there)) {  // a body in a file cannot also be in a skirt or the inner deck beside the steps at Times Sq
      const float held = std::clamp(there.off, -.27f, .27f);
      if (held != there.off && walkable(qx + there.right.x * (held - there.off), qz + there.right.z * (held - there.off))) qx += there.right.x * (held - there.off), qz += there.right.z * (held - there.off);
    }
    x[i] = qx, z[i] = qz, next_vx[i] = nx, next_vz[i] = nz;
    float went = exact::hypot(qx - px - carry.x * TICK, qz - pz - carry.z * TICK), want = last_yaw[i], quick = 7.f;
    stuck[i] = std::clamp(stuck[i] + (!still && went < .25f * pace * TICK ? TICK : -.5f * TICK), 0.f, 2.f);
    phase[i] = last_phase[i] + (still ? went : std::max(went, .004f)) / kinds[kind[i]].stride;
    if (looks[i] == AT_YOU) want = exact::atan2(player.x - px, player.z - pz), quick = swing[i] > 0 ? 11.f : annoyed[i] > 0 ? 7.f : 4.f;
    else if (looks[i] == AROUND) want = a + exact::sin(time() * 1.9f + luck[i] * 40) * 1.2f, quick = 2.5f;
    else if (waits || rides) want = a, quick = 1.5f;
    else if (!still) want = exact::atan2(nx + wish_x * .35f, nz + wish_z * .35f);
    yaw[i] = last_yaw[i] + std::remainder(want - last_yaw[i], 2 * PI_F) * std::min(1.f, TICK * quick);
    if (phase[i] >= 1) phase[i] -= 1;
    if (uint8_t k = plan->hop_at(static_cast<size_t>(plan->cell(qx, qz)), doors)) {  // over the edge, onto the next sheet
      x[i] += plan->hops[k].x, z[i] += plan->hops[k].z, last_x[i] += plan->hops[k].x, last_z[i] += plan->hops[k].z;
      if (Belt over; plan->belt[static_cast<size_t>(plan->cell(x[i], z[i]))] && belt_lane(taste, x[i], z[i], over)) {
        const float held = std::clamp(over.off, -.27f, .27f);
        if (held != over.off && walkable(x[i] + over.right.x * (held - over.off), z[i] + over.right.z * (held - over.off)))
          x[i] += over.right.x * (held - over.off), z[i] += over.right.z * (held - over.off), last_x[i] += over.right.x * (held - over.off), last_z[i] += over.right.z * (held - over.off);
      }
    }
  }
};

#pragma once
// One trip: the train you step off, the train you have to catch, and how you did.
#include "train.h"
#include <random>

struct Service {  // what a sign says about a train
  std::string letter, color, ring, stop, toward;
};

struct Trip {
  static constexpr float RIDE = 6.5f;  // seconds on the train before the doors open
  static constexpr float PACE = 2.1f;  // a good walk, metres a second
  enum State { RIDING, WALKING, MADE_IT, WRONG_TRAIN };
  enum Medal { NoMedal, Bronze, Silver, Gold, Top };

  std::vector<Service> services;  // one for each train
  std::vector<Train> trains;
  int from = 0, to = 1;
  float clock = -RIDE;            // seconds since the doors opened
  float leaves = 0;               // when the train you were told to catch goes
  float best = 0;                 // how long the shortest way takes at a good walk, with nobody in it
  float time = 0;                 // yours
  State state = RIDING;
  bool missed = false;            // the first one went without you
  int on = -1;                    // the train you are standing in

  void plan(const FloorPlan &f, const std::string &file, unsigned seed) {
    std::ifstream in(file);
    services.assign(f.trains.size(), {});
    for (std::string line; std::getline(in, line);) {
      std::istringstream l(line);
      std::string word, name;
      l >> word >> name;
      if (word != "line") continue;
      for (size_t t = 0; t < f.trains.size(); t++) {
        if (f.trains[t].name != name) continue;
        Service &s = services[t];
        l >> s.letter >> s.color >> s.ring >> s.stop >> std::ws, std::getline(l, s.toward);
        std::replace(s.stop.begin(), s.stop.end(), '_', ' ');
      }
    }
    std::mt19937 rng(seed * 7919u + 17);
    static constexpr int WAYS[][2] = {{0, 1}, {0, 2}, {1, 0}, {2, 0}};
    const int *way = WAYS[seed == 1 ? 0 : rng() % 4];
    from = way[0], to = way[1];
    Spot door = first_step(f);
    best = f.far[goal(f) * f.tastes][static_cast<size_t>(f.cell(door.x, door.z))] / PACE;
    leaves = std::ceil((best * 1.5f + 8) / 5) * 5;
    trains.assign(f.trains.size(), {});
    for (size_t t = 0; t < trains.size(); t++) {
      auto &v = trains[t].visits;
      if (static_cast<int>(t) == from) v = {{-.5f, 26}, {110, 140}, {220, 250}};
      else if (static_cast<int>(t) == to) v = {{leaves - 36, leaves}, {leaves + 34, leaves + 62}, {leaves + 96, leaves + 124}};
      else {
        float a = 10 + static_cast<float>(rng() % 30);
        v = {{a, a + 30}, {a + 75, a + 105}, {a + 150, a + 180}};
      }
      trains[t].heading = t == 2 ? -1.f : 1.f;
    }
    clock = -RIDE, state = RIDING, missed = false, time = 0, on = from;
  }

  size_t goal(const FloorPlan &f) const {
    size_t g = 0;
    while (f.goals[g].train != to) g++;
    return g;
  }
  // You are always in the best car for where you are going, at the door that leaves you a little platform to cross.
  Spot first_step(const FloorPlan &f) const {
    const Berth &b = f.trains[static_cast<size_t>(from)];
    Spot best_spot = b.doors[0];
    float least = 1e9f;
    for (Spot d : b.doors) {
      float left = f.far[goal(f) * f.tastes][static_cast<size_t>(f.cell(d.x + b.side * .4f, d.z))];
      if (left < least && f.way[goal(f) * f.tastes][static_cast<size_t>(f.cell(d.x + b.side * .4f, d.z))] != FloorPlan::STUCK && near_stairs(f, d) > 9) least = left, best_spot = d;
    }
    return {best_spot.x - b.side * .95f, best_spot.z};
  }

  static float near_stairs(const FloorPlan &f, Spot d) {
    float least = 1e9f;
    for (size_t i = 0; i < f.steep.size(); i++)
      if (f.steep[i]) least = std::min(least, std::hypot(f.x0 + static_cast<float>(i % static_cast<size_t>(f.w)) * f.CELL - d.x, f.z0 + static_cast<float>(i / static_cast<size_t>(f.w)) * f.CELL - d.z));
    return least;
  }

  Medal medal() const {
    if (state != MADE_IT) return NoMedal;
    return time <= best * 1.06f ? Top : time <= best * 1.15f ? Gold : time <= best * 1.3f ? Silver : time <= best * 1.6f ? Bronze : NoMedal;
  }
  float needed(Medal m) const { return best * (m == Top ? 1.06f : m == Gold ? 1.15f : m == Silver ? 1.3f : 1.6f); }

  // The next time your train goes, once the first has.
  float next_leaves() const {
    for (const Train::Visit &v : trains[static_cast<size_t>(to)].visits)
      if (v.leaves > clock) return v.leaves;
    return 0;
  }

  // on_train is the train you are standing in, or -1.
  void step(float dt, int on_train) {
    clock += dt;
    if (state == RIDING && clock >= .25f) state = WALKING;
    on = on_train;
    if (state != WALKING) return;
    missed |= clock > leaves;
    if (on_train == to) state = MADE_IT, time = clock;
    else if (on_train >= 0 && clock > 3 && trains[static_cast<size_t>(on_train)].doors(clock) < .3f) state = WRONG_TRAIN, time = clock;
  }
};

#pragma once
// Everything that decides how a run goes, with nothing about how it looks: the crowd, the trains, you, and the clock.
// The same seed and the same keys always give the same run. Ghosts, restarts and the daily all lean on that.
#include "player.h"
#include "trip.h"

struct Run {
  FloorPlan *floor = nullptr;
  Crowd crowd;
  Player you;
  Trip trip;
  std::array<float, 8> carried{};  // how far each train is from its stop
  float behind = 0;                // time not yet stepped through
  unsigned beat = 0;               // steps you have taken
  static constexpr int RIDERS = 25;

  bool riding() const { return !floor->trains.empty(); }
  size_t here() const { return static_cast<size_t>(floor->cell(you.x, you.z)); }
  int inside() const { return floor->car[floor->zone[here()]]; }

  // Sets out a trip, with everyone in their places.
  void begin(FloorPlan &plan, const std::string &file, const std::vector<PersonKind> &kinds, unsigned seed, int people, float standing, Spot start, Workers &cores) {
    bool alone = you.alone;
    floor = &plan, you = Player{}, you.alone = alone, behind = 0, beat = 0;
    crowd.plan = floor, crowd.kinds = kinds;
    if (riding()) {
      trip.plan(plan, file, seed);
      start = trip.first_step(plan);
      you.goal = static_cast<int>(trip.goal(plan));
      you.yaw = plan.trains[static_cast<size_t>(trip.from)].side * PI_F / 2;
    } else {
      you.goal = 1 % static_cast<int>(plan.goals.size());
      you.yaw = static_cast<float>(plan.way[0][static_cast<size_t>(plan.cell(start.x, start.z))]) / 254.f * 2 * PI_F;
    }
    you.x = you.last_x = start.x, you.z = you.last_z = start.z;
    doors();
    crowd.rng.seed(seed);
    crowd.clear();
    crowd.add(people, standing, RIDERS);
    for (int i = 0; i < 45; i++) crowd.step(cores);
  }

  // Trains and their doors, for the time it is now.
  void doors() {
    carried.fill(0);
    for (size_t t = 0; t < floor->trains.size(); t++) {
      const Train &train = trip.trains[t];
      carried[t] = -train.along(trip.clock) * train.heading;
      floor->shut[t] = train.doors(trip.clock) < .55f;
    }
  }

  // You move four times for every step the crowd takes, always in the same order.
  void tick(float dt, Workers &cores) {
    behind += dt;
    while (behind >= Player::STEP) behind -= Player::STEP, step(cores);
  }

  void step(Workers &cores) {
    if (riding()) {
      std::array<bool, 8> was = floor->shut;
      doors();
      for (size_t t = 0; t < floor->trains.size(); t++)
        if (was[t] && !floor->shut[t]) crowd.unload(static_cast<int>(t));
      you.held = trip.state != Trip::WALKING;
      if (trip.state >= Trip::MADE_IT) look_back();
    }
    if (beat % 4 == 0) {
      crowd.player = {you.x, you.z, you.vx, you.vz, true};
      crowd.step(cores);
      you.notice(crowd, 5.5f);
    }
    you.step(crowd, static_cast<float>(beat++ % 4 + 1) / 4);
    if (riding()) trip.step(Player::STEP, floor->door[here()] ? -1 : inside());
  }

private:
  // Once you are on, turn round and watch the doors close.
  void look_back() {
    const Berth &b = floor->trains[static_cast<size_t>(std::max(0, inside()))];
    you.yaw += std::remainder(b.side * PI_F / 2 - you.yaw, 2 * PI_F) * Player::STEP * 1.6f;
    you.pitch += (.05f - you.pitch) * Player::STEP * 1.6f;
  }
};

#pragma once
// Everything that decides how a run goes, with nothing about how it looks: the crowd, the trains, you, and the clock.
// The same seed and the same keys always give the same run. Ghosts, restarts and the daily all lean on that.
#include "loading_times.h"
#include "player.h"
#include "trip.h"

struct Run {
  const FloorPlan *floor = nullptr;
  Crowd crowd;
  Player you;
  Trip trip;
  std::array<float, 16> gone{};    // how far along the track each train is from its stop
  float behind = 0;                // time not yet stepped through
  unsigned beat = 0;               // steps you have taken
  // The crowd modifiers lit for this trip, and what the ones that act while you walk are
  // doing right now. They travel with the run, so a copy the computer is solving and a
  // copy being played back meet the same people doing the same things. modifiers.h does it.
  struct Modifiers {
    bool rush_hour = false, three_in_the_morning = false, train_unloading = false, sudden_stop = false, wall_of_three = false;
    float stop_next = 3, stop_until = -1;
    uint32_t stop_who = 0;
    std::array<uint32_t, 3> wall_who{};
    float wall_until = -1, wall_heading = 0;
  } modifiers;
  void set_out_modifiers(Modifiers lit);  // once, when the trip is set out, before the opening is taken
  int set_out = 0;                 // people it was set out with, to set it out again the old way
  Spot start_at{};

  bool riding() const { return !floor->trains.empty(); }
  size_t here() const { return static_cast<size_t>(floor->cell(you.x, you.z)); }
  int inside() const { return floor->car[floor->zone[here()]]; }

  // Sets out a trip, with everyone in their places.
  void begin(const FloorPlan &plan, const std::vector<PersonKind> &kinds, unsigned seed, int people, Spot start, Workers &cores) {
    loading_times::Span timed_all("trip begin");
    const bool alone = you.alone, hurry = you.can_hurry;
    floor = &plan, you = Player{}, you.alone = alone, you.can_hurry = hurry, behind = 0, beat = 0, modifiers = {}, set_out = people, start_at = start;
    crowd.plan = floor, crowd.kinds = kinds;
    if (riding()) {
      { loading_times::Span timed("trip plan"); trip.plan(plan, seed); }
      start = trip.first_step(plan);
      you.goal = static_cast<int>(trip.to), you.want = trip.want;
      // Trip says either shuttle counts. The timetable says whether the other one will
      // even be there when a perfect run arrives, and aiming at an empty track is worse
      // than never knowing about it.
      for (int t : trip.same_train)
        if (t == trip.boards || std::ranges::any_of(trip.trains[static_cast<size_t>(t)].visits, [&](const Train::Visit &v) { return v.due < trip.best * .8f && v.leaves > trip.best * .35f; })) you.same_train.push_back(t);
      you.x = start.x, you.z = start.z;
      you.yaw = trip.came >= 0 ? to_platform(trip.came) : static_cast<float>(plan.way(trip.to * plan.tastes, static_cast<size_t>(plan.cell(start.x, start.z)))) / 254.f * 2 * PI_F;
    } else {
      you.goal = 1 % static_cast<int>(plan.goals.size());
      you.yaw = static_cast<float>(plan.way(0, static_cast<size_t>(plan.cell(start.x, start.z)))) / 254.f * 2 * PI_F;
    }
    you.x = you.last_x = start.x, you.z = you.last_z = start.z;
    doors();
    crowd.seed = seed;
    crowd.clear();
    crowd.player = {you.x, you.z, 0, 0, true};
    { loading_times::Span timed("crowd add"); crowd.add(people); }
    { loading_times::Span timed("crowd warm up 45"); for (int i = 0; i < 45; i++) crowd.step(cores); }
  }

  // How people walked when a tape was pressed (Tape::WALKING). The files at the escalators are in
  // where everybody is set out and in the warm-up, so that one needs setting out again, not just a flag.
  bool walked(uint32_t rules) {
    crowd.punches = rules >= 3, crowd.tempers = rules >= 4, crowd.parts = rules >= 5;
    if (crowd.files == (rules >= 2)) return false;
    crowd.files = rules >= 2;
    const Modifiers lit{.rush_hour = modifiers.rush_hour, .three_in_the_morning = modifiers.three_in_the_morning, .train_unloading = modifiers.train_unloading, .sudden_stop = modifiers.sudden_stop, .wall_of_three = modifiers.wall_of_three};
    Workers none(0);
    begin(*floor, crowd.kinds, crowd.seed, set_out, start_at, none);
    set_out_modifiers(lit);
    return true;
  }

  // Trains and their doors, for the time it is now.
  void doors() {
    gone.fill(0);
    for (size_t t = 0; t < floor->trains.size(); t++) {
      const Train &train = trip.trains[t];
      gone[t] = train.along(trip.clock) * floor->trains[t].drives;
      const Train::Visit *v = train.visit(trip.clock);
      crowd.doors.shut[t] = train.doors(trip.clock) < .55f;
      crowd.doors.opened[t] = v ? trip.clock - v->due : 0.f;
      crowd.doors.showing[t] = v ? static_cast<int8_t>(v->service) : int8_t{-1};
    }
  }

  // You move four times for every step the crowd takes, always in the same order.
  void tick(float dt, Workers &cores) {
    behind += dt;
    while (behind >= Player::STEP) behind -= Player::STEP, step(cores);
  }

  void step(Workers &cores) {
    if (riding()) {
      const auto was = crowd.doors.showing;
      doors();
      for (size_t t = 0; t < floor->trains.size(); t++)
        if (was[t] < 0 && crowd.doors.showing[t] >= 0 && static_cast<int>(t) != inside()) crowd.arrive(static_cast<int>(t), 1 + static_cast<int>(trip.trains[t].visit(trip.clock) - trip.trains[t].visits.data()));
      you.held = trip.state != Trip::WALKING;
      if (trip.state >= Trip::MADE_IT) look_back();
    }
    if (beat % 4 == 0) {
      crowd.player = {you.x, you.z, you.vx, you.vz, true, you.yaw};
      crowd.step(cores);
      you.notice(crowd, 5.5f);
    }
    you.step(crowd, static_cast<float>(beat++ % 4 + 1) / 4);
    if (riding()) trip.step(Player::STEP, floor->door[here()] ? -1 : inside(), in_the_street());
    step_modifiers();
  }

  // Facing out of a train's doors.
  float to_platform(int train) const {
    const Spot out = floor->trains[static_cast<size_t>(train)].out({you.x, you.z});
    return exact::atan2(out.x, out.z);
  }
  // The way out you have just walked up, or -1.
  int in_the_street() const {
    for (size_t g = 0; g < floor->goals.size(); g++)
      if (floor->goals[g].street == floor->zone[here()]) return static_cast<int>(g);
    return -1;
  }

private:
  void step_modifiers();
  // Once you are on, turn round and watch the doors close.
  void look_back() {
    if (inside() < 0) return;
    you.yaw += std::remainder(to_platform(inside()) - you.yaw, 2 * PI_F) * Player::STEP * 1.6f;
    you.pitch += (.05f - you.pitch) * Player::STEP * 1.6f;
  }
};
#include "modifiers.h"

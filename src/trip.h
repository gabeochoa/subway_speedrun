#pragma once
// One trip: the train you step off, the train you have to catch, and how you did.
#include "crowd.h"
#include "train.h"
#include <random>

struct Trip {
  static constexpr float RIDE = 6.5f;   // seconds to read the sign before the doors open
  static constexpr float PACE = 2.8f;   // a good walk, metres a second
  static constexpr float DWELL = 26;    // how long a train stands there
  static constexpr float GO = .25f;     // when you can walk, on the clock
  static constexpr float SOONEST = .5f; // nobody gets anywhere in less of the time a good walk takes than this
  enum State { RIDING, WALKING, MADE_IT, WRONG_TRAIN, OUTSIDE };
  enum Medal { NoMedal, Bronze, Silver, Gold, Top };

  std::vector<Train> trains;
  size_t from = 0, to = 0;         // two of the plan's goals: trains, or ways out to the street
  int came = -1, boards = -1;      // the trains those are, or -1
  int want = 0;                    // which of the trains at that platform is yours
  int rode = 0;                    // and which one you came in on
  float clock = -RIDE;             // seconds since the doors opened
  float leaves = 0;                // when the train you were told to catch goes, or when you have to be out
  float best = 0;                  // how long the shortest way takes at a good walk, with nobody in it
  float perfect = 0;               // the best the computer could do, or 0 while it is still at it
  float time = 0;                  // yours
  State state = RIDING;
  bool first = false;  // somebody's very first trip, with 90 seconds
  bool missed = false;             // the first one went without you
  int on = -1, on_service = 0;     // the train you are standing in
  std::vector<int> same_train;     // yours and any other that is the same ride: the shuttle goes back and forth, so either one will do
  bool any_train = false;
  std::vector<std::pair<int, int>> also_counts;  // any train there: every track and service whose sign shows your destination

  // Tracks on the same platform share the first half of their name. Crossing a platform is not much of a trip.
  static std::string platform(const Berth &b) { return b.name.substr(0, b.name.find('/')); }

  // How far it is to a train, or to the top of the stairs for a way out.
  static float distance(const FloorPlan &f, size_t goal, Spot from) {
    auto left = [&](Spot s) { return f.left(goal * f.tastes, static_cast<size_t>(f.cell(s.x, s.z))); };
    return left(from) - (f.goals[goal].train < 0 ? left(f.goals[goal].front) : 0.f);
  }

  void plan(const FloorPlan &f, unsigned seed) {
    std::mt19937 rng(seed * 7919u + 17);
    // Mostly changing trains. Now and then you come in off the street, or go up to it.
    const unsigned kind = rng() % 20;
    const bool from_street = kind >= 13 && kind < 17, to_street = kind >= 17;
    struct Way { size_t from, to; float best; uint32_t draw; };
    std::vector<Way> ways;
    // Every trip draws a number of its own for this seed, and the highest one wins. So when the station gets another way out,
    // nearly every seed still gives the trip it always gave.
    auto draw = [&](const Goal &a, const Goal &b) {
      uint32_t h = seed * 2654435761u + 43;  // with 43, seed 48 is the first trip we ever liked: off the L and onto a downtown W
      for (const std::string &name : {a.name, b.name})
        for (char c : name + ">") h = (h ^ static_cast<uint8_t>(c)) * 16777619u;
      return Crowd::scramble(h);
    };
    // Two kinds of train can take turns on one track. Then the first of them stands for both, until it is clear which one it is.
    auto second = [&](int t) { return t >= 0 && f.trains[static_cast<size_t>(t)].shares >= 0 && f.trains[static_cast<size_t>(t)].shares < t; };
    // A plan that lists its trips offers those and no others, whatever kind they are and however far they go. A plan
    // that does not list any goes through every pair in the order it always did, and draws the same numbers for it.
    const bool listed = !f.trips.empty();
    std::vector<std::pair<size_t, size_t>> pairs = f.trips;
    if (!listed)
      for (size_t a = 0; a < f.goals.size(); a++)
        for (size_t b = 0; b < f.goals.size(); b++) pairs.emplace_back(a, b);
    for (const auto &[a, b] : pairs) {
      if (second(f.goals[a].train) || second(f.goals[b].train)) continue;
      set(f, a, b);
      if (!listed && (a == b || (came < 0) != from_street || (boards < 0) != to_street)) continue;
      if (!listed && came >= 0 && boards >= 0 && platform(f.trains[static_cast<size_t>(came)]) == platform(f.trains[static_cast<size_t>(boards)])) continue;
      const Spot door = first_step(f);
      const float takes = distance(f, to, door) / PACE;
      if (listed || (takes * PACE > 30 && takes * PACE < 420)) ways.push_back({a, b, takes, draw(f.goals[a], f.goals[b])});
    }
    const Way &way = *std::ranges::max_element(ways, {}, &Way::draw);
    set(f, way.from, way.to);
    struct Turn { int train, service; };
    auto turns = [&](int t) {
      std::vector<Turn> all;
      for (int one : {t, f.trains[static_cast<size_t>(t)].shares})
        for (int k = 0; one >= 0 && k < std::max(1, static_cast<int>(f.trains[static_cast<size_t>(one)].services.size())); k++) all.push_back({one, k});
      return all;
    };
    auto settle = [&](size_t &goal, int &train, const Turn &turn) {
      while (f.goals[goal].train != turn.train) goal = (goal + 1) % f.goals.size();
      train = turn.train;
    };
    want = 0;
    if (boards >= 0) {
      const std::vector<Turn> all = turns(boards);
      const Turn &yours = all[rng() % all.size()];
      want = yours.service, settle(to, boards, yours);
    }
    struct Times { float gap, first; int letter; };
    std::vector<Times> times(f.trains.size());
    for (size_t t = 0; t < times.size(); t++)
      if (const int n = static_cast<int>(t); !second(n)) times[t] = {62 + static_cast<float>(rng() % 26), 4 + static_cast<float>(rng() % 50), static_cast<int>(rng() % turns(n).size())};
    if (came >= 0) settle(from, came, turns(came)[static_cast<size_t>(times[static_cast<size_t>(came)].letter)]);
    best = distance(f, to, first_step(f)) / PACE;
    leaves = first ? 90.f : std::ceil((best * f.hard.times + f.hard.extra) / 5) * 5;  // the plan's hard line, or 1.5 and 8 when it has none
    trains.assign(f.trains.size(), {});
    for (size_t t = 0; t < trains.size(); t++) {
      // One train after another, the letters taking turns. Yours is the only one with a promise attached.
      if (second(static_cast<int>(t))) continue;
      const std::vector<Turn> all = turns(static_cast<int>(t));
      const int n = static_cast<int>(all.size());
      auto here = [&](int train) { return train >= 0 && (train == static_cast<int>(t) || train == f.trains[t].shares); };
      auto [gap, first, letter] = times[t];
      if (here(came)) first = -.5f;
      // It is standing there before anybody could be, and does not go until it said it would.
      int yours = -1;
      float held = 0;
      if (here(boards)) {
        const float due = best * SOONEST - 2;
        int mine = 0;
        while (all[static_cast<size_t>(mine)].train != boards || all[static_cast<size_t>(mine)].service != want) mine++;
        yours = static_cast<int>((due + 30) / gap), first = due - gap * static_cast<float>(yours), held = leaves - DWELL - due;
        letter = ((mine - yours) % n + n) % n;
      }
      // A full day of them. Nine trains meant a trip quietly stopped being winnable about ten minutes in, and the first trains are exactly the ones there always were.
      for (int k = 0; first + gap * static_cast<float>(k) < 24 * 3600.f; k++) {
        const float due = first + gap * static_cast<float>(k) + (yours >= 0 && k > yours ? held : 0.f);
        const Turn &turn = all[static_cast<size_t>((letter + k) % n)];
        trains[static_cast<size_t>(turn.train)].visits.push_back({due, due + DWELL + (k == yours ? held : 0.f), turn.service});
      }
    }
    same_train.clear();
    if (boards >= 0) {
      const Berth &mine = f.trains[static_cast<size_t>(boards)];
      for (size_t t = 0; t < f.trains.size(); t++) {
        const Berth &b = f.trains[t];
        if (platform(b) != platform(mine) || b.services.size() != mine.services.size()) continue;
        bool same = true;
        for (const Service &x : b.services) same &= std::ranges::any_of(mine.services, [&](const Service &y) { return x.letter == y.letter && x.toward == y.toward; });
        if (same) same_train.push_back(static_cast<int>(t));
      }
      // Only where there is nothing to tell apart: a 2 and a 3 on one track are two rides.
      const bool one_ride = std::ranges::all_of(mine.services, [&](const Service &s) { return s.letter == mine.services[0].letter && s.toward == mine.services[0].toward; });
      if (same_train.size() < 2 || !one_ride) same_train.clear();
      also_counts.clear();
      if (any_train) {
        const Service &mine_s = mine.services[static_cast<size_t>(want)];
        for (size_t t = 0; t < f.trains.size(); t++)
          for (size_t q = 0; q < f.trains[t].services.size(); q++)
            if (f.trains[t].services[q].toward == mine_s.toward && f.trains[t].services[q].bound == mine_s.bound) also_counts.push_back({static_cast<int>(t), static_cast<int>(q)});
      }
    }
    clock = -RIDE, state = RIDING, missed = false, time = perfect = 0, on = came;
    rode = on_service = came < 0 ? 0 : trains[static_cast<size_t>(came)].visits[0].service;
  }

  // You are always in the best car for where you are going, at the door that leaves you a little platform to cross.
  // Off the street, you start at the top of the stairs.
  Spot first_step(const FloorPlan &f) const {
    const size_t route = to * f.tastes;
    if (came < 0) return f.goals[from].front;
    const Berth &b = f.trains[static_cast<size_t>(came)];
    auto left = [&](Spot d) { return f.left(route, static_cast<size_t>(f.cell(d.x + b.out(d).x * .5f, d.z + b.out(d).z * .5f))); };
    float least = 1e9f, off = 1e9f;
    for (Spot d : b.doors) least = std::min(least, left(d));
    Spot pick = b.doors[0];
    for (Spot d : b.doors)
      if (float o = std::fabs(left(d) - least - 7); o < off) off = o, pick = d;
    return {pick.x - b.out(pick).x * .95f, pick.z - b.out(pick).z * .95f};
  }

  Medal medal() const {
    if (state != MADE_IT || perfect == 0) return NoMedal;
    for (Medal m : {Top, Gold, Silver, Bronze})
      if (time <= needed(m)) return m;
    return NoMedal;
  }
  // Everything but bronze is measured against the tool-assisted perfect run. Bronze is making your train.
  float needed(Medal m) const { return m == Bronze ? leaves - (came < 0 ? GO : 0.f) : perfect * (m == Top ? 1.04f : m == Gold ? 1.15f : 1.35f); }

  // Off a train the clock starts when the doors do. At the top of the stairs it starts when you are told to go.
  float starts() const { return came < 0 ? GO : 0.f; }
  float lasted() const { return clock - starts(); }
  // Either way somebody counts you in.
  int countdown() const { return state != RIDING || lasted() >= 0 || lasted() < -3 ? 0 : static_cast<int>(std::ceil(-lasted())); }

  // The next time your train goes, once the first has.
  float next_leaves() const {
    if (boards < 0) return leaves;
    if (missed && !also_counts.empty()) return next_of_any().second.leaves;  // until then the promise is still your own 7:05
    float next = 0;
    for (int t : same_train.empty() ? std::vector<int>{boards} : same_train)
      for (const Train::Visit &v : trains[static_cast<size_t>(t)].visits)
        if (v.leaves > clock && (t != boards || v.service == want)) { next = next ? std::min(next, v.leaves) : v.leaves; break; }
    return next;
  }

  // Of every train that counts, the next one to go: which service it is, and when.
  std::pair<std::pair<int, int>, Train::Visit> next_of_any() const {
    std::pair<std::pair<int, int>, Train::Visit> next{{boards, want}, {0, 0, want}};
    bool found = false;
    for (const auto &[t, q] : also_counts)
      for (const Train::Visit &v : trains[static_cast<size_t>(t)].visits)
        if (v.leaves > clock && v.service == q) {
          if (!found || v.leaves < next.second.leaves) next = {{t, q}, v}, found = true;
          break;
        }
    return next;
  }

  // on_train is the train you are standing in and street is the way out you have reached, or -1.
  void step(float dt, int on_train, int street) {
    clock += dt;
    if (state == RIDING && clock >= GO) state = WALKING;
    if (state != WALKING) return;
    on = on_train;
    missed |= clock > leaves;
    if (street >= 0) state = static_cast<size_t>(street) == to ? MADE_IT : OUTSIDE, time = lasted();
    if (on_train < 0) return;
    const Train &train = trains[static_cast<size_t>(on_train)];
    if (const Train::Visit *v = train.visit(clock)) on_service = v->service;
    if (std::ranges::contains(also_counts, std::pair(on_train, on_service))) boards = on_train, want = on_service;  // the one you took is yours now: the card, the splits and staying on all mean this train
    if (std::ranges::contains(same_train, on_train) || (on_train == boards && on_service == want)) state = MADE_IT, time = lasted();
    else if (clock > 3 && train.doors(clock) < .3f) state = WRONG_TRAIN, time = lasted();
  }

private:
  void set(const FloorPlan &f, size_t a, size_t b) { from = a, to = b, came = f.goals[a].train, boards = f.goals[b].train; }
};

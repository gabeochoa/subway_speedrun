#pragma once
// Five trips in a row. The seed decides the whole thing, all five stops of it, so two people who
// type the same seed run the same trains through the same crowds and can compare the total.
// Catch your train and the next trip starts a second later, on the same clock. Miss it and you
// wait for the next one with that letter while the clock runs, the way you would. The card puts
// the total big, with a split for every stop beside it.

namespace trip_after_trip {

using modes::State;
static constexpr int STOPS = 5;

// Five train trips in the seed's station, from the seed and their places in the chain and
// nothing else. The first is the seed's own trip when that trip goes from a train to a train,
// which most do. When it would start or end on the street, the seed draws another, because a
// stop should be a stop and a street in the middle would make five totals hard to compare.
static Seed seed_for(const Seed &base, int leg, const std::string &station, const FloorPlan &plan) {
  auto trains = [&](const Seed &seed) {
    Trip trip;
    trip.plan(plan, seed.number());
    return trip.came >= 0 && trip.boards >= 0;
  };
  if (leg == 0 && trains(base)) return base;
  const uint32_t drawn = Crowd::scramble(base.number() ^ Crowd::scramble(0x7a9e0000u + static_cast<uint32_t>(leg) * 2654435761u));
  for (unsigned k = 0;; k++) {
    // No number is ever at Fulton St, so a chain there counts through the FULT seeds instead.
    // The other stations draw exactly the numbers they always drew.
    const Seed seed = station == Seed::STATIONS[2] ? Seed::hard_seed(drawn + k * 7919) : Seed(std::to_string(10000000 + (drawn + k * 7919) % 90000000));
    if (seed.station() == station && trains(seed)) return seed;
  }
}

// The timetable goes on. A player who waits through a train or two should still have one to
// catch, and each letter keeps the interval it already had.
static void keep_trains_coming(Trip &trip) {
  for (Train &train : trip.trains) {
    std::vector<Train::Visit> more;
    for (const Train::Visit &v : train.visits) {
      if (std::ranges::any_of(more, [&](const Train::Visit &m) { return m.service == v.service; })) continue;
      std::vector<Train::Visit> mine;
      for (const Train::Visit &one : train.visits)
        if (one.service == v.service) mine.push_back(one);
      const float every = mine.size() > 1 ? mine.back().due - mine[mine.size() - 2].due : 150.f;
      for (Train::Visit next = mine.back(); next.due < 3600;) next.due += every, next.leaves += every, more.push_back(next);
    }
    train.visits.insert(train.visits.end(), more.begin(), more.end());
    std::ranges::sort(train.visits, {}, &Train::Visit::due);
  }
}

// A trip has just been set out. The first one gives you the usual time to read the sign, and
// the rest give you two seconds, which is plenty once you are already running. Both waits are
// inside the total, so the splits add up to it.
static void settle(State &s, Run &r, Splits &splits) {
  keep_trains_coming(r.trip);
  if (s.leg > 0) r.trip.clock = -2, r.doors();
  s.offset = s.leg > 0 ? s.carry - r.trip.clock : 0.f;
  splits.start = s.offset, splits.at = s.clock(r.trip);
}

enum Outcome { GOING, NEXT, OVER };

// One fixed step has just happened. This is the whole rule of the mode, and a saved run is
// checked by exactly the same code, so a chain can not play back any other way than it went.
// A miss needs no rule here: the trip already knows the next train with that letter, and the
// clock is already running. A wrong train, or leaving the station, ends the attempt.
static Outcome advance(State &s, Run &r) {
  Trip &trip = r.trip;
  if (s.done) return GOING;
  if (s.between) return ++s.waiting >= 120 ? NEXT : GOING;
  if (trip.state == Trip::MADE_IT) {
    const float total = s.offset + trip.clock, was = s.stops.empty() ? 0.f : s.stops.back().total;
    s.stops.push_back({r.floor->trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)], total - was, total, trip.missed});
    if (s.leg + 1 < STOPS) return s.between = true, s.waiting = 0, GOING;
  }
  if (trip.state < Trip::MADE_IT) return GOING;
  s.done = true, s.final = s.offset + trip.clock;
  return OVER;
}

static void finish(Game &g) {
  State &s = g.mode_state;
  g.over = true;
  s.mine.push_back(g.splits);
  s.before_time = g.best.time;
  // Only all five stops are a time. Anything less is an attempt, however it ended.
  if (s.stops.size() != STOPS || g.options.scripted || !g.by_hand || g.watching || !s.counted || g.tape.steps.size() != s.at) return;
  trips::History history = trips::read_file(modes::shelf(g.mode(), s.base.name).replace_extension(".history"));
  history.tries.push_back(s.final);
  if (history.tries.size() > 10) history.tries.erase(history.tries.begin(), history.tries.end() - 10);
  trips::save_file(modes::shelf(g.mode(), s.base.name).replace_extension(".history"), history);
  if (g.best.time > 0 && g.best.time <= s.final) return;
  if (g.proof.valid()) g.proof.wait(), g.proof = {};
  s.record = true, g.best = std::move(g.tape), g.best.time = s.final, g.best.seed = s.base.name, g.best.name = your_name(), g.best.mode = g.mode().id, g.best.proven = true;
  g.best.save(modes::shelf(g.mode(), s.base.name));
  s.best = s.mine, g.to_beat = g.splits;
}

static void stepped(Game &g) {
  State &s = g.mode_state;
  s.at++;
  if (s.done) return;
  const Outcome outcome = advance(s, g);
  if (outcome == OVER) return finish(g);
  if (outcome != NEXT) return;
  s.mine.push_back(g.splits);
  s.carry = s.offset + g.trip.clock, s.leg++, s.between = false;
  s.seed = seed_for(s.base, s.leg, g.station->name, *g.floor), g.options.seed = s.seed, s.next = true;
  const float behind = g.behind;  // setting a trip out empties this, and the frame is not over
  g.people(g.options.people);
  g.behind = behind;
}

// A saved chain, played again from its seed. It holds up only if it makes all five stops and
// ends at the same moment, and along the way it gives back the splits of every trip in it.
static modes::Checked check(const Run &start, const Tape &tape, const Seed &base, const std::string &station, std::stop_token stop) {
  State s;
  s.base = s.seed = base;
  Run r = start;
  FloorPlan plan = *start.floor;
  r.floor = &plan, r.crowd.plan = &plan, r.walked(tape.rules);
  Splits splits;
  settle(s, r, splits);
  std::vector<Splits> every;
  Workers none(0);
  for (size_t i = 0; i < tape.steps.size(); i++) {
    if (stop.stop_requested()) return {};
    tape.press(r.you, i), r.step(none), splits.follow(r), s.at++;
    const Outcome outcome = advance(s, r);
    if (outcome == NEXT) {
      every.push_back(splits);
      s.carry = s.offset + r.trip.clock, s.leg++, s.between = false, s.seed = seed_for(base, s.leg, station, *r.floor);
      plan.by_the_seed(s.seed.name, s.seed.number());
      const std::vector<PersonKind> kinds = r.crowd.kinds;
      const Run::Modifiers lit = r.modifiers;  // each stop is set out with the same modifiers the run started with
      r.begin(plan, kinds, s.seed.number(), modes::crowd_for(s.seed, plan), {0, 0}, none);
      splits = {};
      settle(s, r, splits), r.set_out_modifiers(lit);
    }
    if (s.done && i + 1 != tape.steps.size()) return {};
  }
  if (!s.done || s.stops.size() != STOPS || std::fabs(s.final - tape.time) > .01f) return {};
  every.push_back(splits);
  return {s.final, std::move(every)};
}

static Hud::Wording words(Game &g) {
  State &s = g.mode_state;
  Hud::Wording w;
  w.clock = s.clock(g.trip), w.note = std::format("{} of {}", std::min(s.leg + 1, STOPS), STOPS), w.card = !s.between;
  if (!s.done) return w;
  const Trip &trip = g.trip;
  const FloorPlan &plan = *g.floor;
  w.stops = s.stops, w.big = Hud::timer(s.final), w.good = s.stops.size() == STOPS;
  if (w.good) {
    w.kind = "Five stops";
    w.then = std::ranges::any_of(s.stops, &Hud::Wording::Stop::missed) ? "You waited for one of them" : "You made every train";
    w.race = s.record ? "Your best yet" : s.before_time > 0 ? std::format("Best {}", Hud::timer(s.before_time)) : "";
  } else if (trip.state == Trip::OUTSIDE) w.kind = "Wrong way out", w.then = "You left the station";
  else {
    const Service &wrong = plan.trains[static_cast<size_t>(std::max(0, trip.on))].services[static_cast<size_t>(trip.on_service)];
    w.kind = "Wrong train", w.then = trip.on >= 0 && trip.on == trip.came ? "You never got off" : std::format("That was the {} to {}", wrong.letter, wrong.toward);
  }
  return w;
}

inline modes::Added mode{modes::Mode{
    .id = "trip_after_trip",
    .number = 1,
    .order = 10,
    .label = "Five trips in a row",
    .detail = "",
    .chains = true,
    .color = {255, 99, 25, 255},
    .shelf = "trip_after_trip_five",  // a survival record from an earlier shape of this is not a five-stop time
    .starting = [](Game &g) { g.mode_state.seed = g.options.seed = seed_for(g.mode_state.base, 0, g.station->name, *g.station->plan); },
    .began = [](Game &g) { settle(g.mode_state, g, g.splits); },
    .stepped = stepped,
    .words = words,
    .check = check,
}};

}  // namespace trip_after_trip

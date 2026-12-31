#pragma once
// The fastest way anybody has found through a trip: the computer plays it, with your legs, your breath and the same crowd.
// Every second it goes back to its best attempts and carries on from each of them in a few different ways,
// and then it polishes the best run it found by changing pieces of it and playing them again.
#include "run.h"
#include <atomic>
#include <stop_token>
#include <thread>
#ifdef __APPLE__
#include <pthread/qos.h>
#endif

struct Perfect {
  float time = 0;              // 0 if it has not been worked out
  std::vector<uint8_t> moves;  // which way the player went, for every second of it
};

// The answer does not depend on how many helpers there are.
inline Perfect find_perfect(Run start, int helpers, std::stop_token stop = {}) {
  static constexpr size_t KEEP = 4, WAYS = 8;
  struct Try { Run run; bool done = false; float still = 0, mannerly = 0, cut = 0; };  // and the worst the body has been inside anything solid
  Workers alone(0);
  start.you.alone = true, start.you.moves = {0};
  while (start.trip.state == Trip::RIDING && !stop.stop_requested()) start.step(alone);
  start.you.moves.clear();
  const Run opening = start;
  auto in_parallel = [&](auto work) {
    std::vector<std::jthread> threads;
    for (int i = 0; i < std::max(1, helpers); i++)
      threads.emplace_back([&] {
#ifdef __APPLE__
        pthread_set_qos_class_self_np(QOS_CLASS_UTILITY, 0);  // never in the way of the game
#endif
        work();
      });
  };
  Perfect best, fallback;  // the fastest that kept clear, and the fastest there was if no way did
  auto beam = [&](bool narrow) {
    std::vector<Try> kept;
    kept.push_back({opening});
    for (int generation = 0; !kept.empty() && !stop.stop_requested(); generation++) {
      const std::array<std::array<uint8_t, 8>, 3> sets{{{{0, 1, 2, 3, 4, 5, 6, 7}}, {{0, 1, 8, 9, 4, 5, 6, 7}}, {{0, 2, 3, 8, 9, 6, 7, 4}}}};
      const std::array<uint8_t, 8> narrow_ways{{10, 11, 12, 13, 14, 15, 10, 11}};
      const auto &ways = narrow ? narrow_ways : sets[static_cast<size_t>(generation % 3)];
      const size_t ways_n = narrow ? 6 : WAYS;
      std::vector<Try> next(kept.size() * ways_n);
      std::atomic<size_t> ticket{0};
      auto work = [&] {
        Workers none(0);
        for (size_t i = ticket++; i < next.size(); i = ticket++) {
          Try &t = next[i];
          t.run = kept[i / ways_n].run, t.cut = kept[i / ways_n].cut;
          t.run.you.moves.push_back(ways[i % ways_n]);
          if (narrow) t.run.you.moves.push_back(ways[i % ways_n]);  // the narrow search chose every two seconds
          for (unsigned k = 0; k < (narrow ? 240u : 120u) && t.run.trip.state == Trip::WALKING && !stop.stop_requested(); k++) {
            t.run.step(none);
            t.cut = std::max(t.cut, Player::GIRTH - Player::solid_clear(t.run.crowd, t.run.you.x, t.run.you.z));
          }
          t.done = t.run.trip.state != Trip::WALKING;
          const float remaining = t.run.you.seconds_left(t.run.crowd, t.run.you.x, t.run.you.z);
          const float cut_cost = std::max(0.f, t.cut - .02f) * 1000.f, breath_worth = std::min(t.run.you.breath, remaining / Player::PUFF);
          t.still = cut_cost + remaining + t.run.you.shaken - breath_worth;
          t.mannerly = cut_cost + t.run.floor->left_from(t.run.trip.to * t.run.floor->tastes, t.run.you.x, t.run.you.z) / 2.4f + t.run.you.shaken * .5f - t.run.you.breath * 1.2f;
        }
      };
      in_parallel(work);
      if (stop.stop_requested()) break;
      for (Try &t : next) {
        if (!t.done || t.run.trip.state != Trip::MADE_IT) continue;
        Perfect &into = t.cut <= .02f ? best : fallback;
        if (into.time == 0 || t.run.trip.time < into.time) into = {t.run.trip.time, t.run.you.moves};
      }
      std::erase_if(next, [&](const Try &t) { return t.done || t.run.trip.clock > 400 || (best.time > 0 && t.run.trip.lasted() > best.time); });
      kept.clear();
      // Half by how long is really left, half by the plan's own mannerly field. Each ranking
      // rescues trips the other prunes away, because the true field cannot see a crowd and
      // the mannerly one cannot see a shortcut. Two that did the same thing are one.
      for (int ranking = narrow ? 1 : 0; ranking < 2; ranking++) {
        std::stable_sort(next.begin(), next.end(), [&](const Try &a, const Try &b) { return (ranking ? a.mannerly : a.still) < (ranking ? b.mannerly : b.still); });
        for (Try &t : next) {
          if (t.run.trip.clock > 500) continue;
          const bool twin = std::ranges::any_of(kept, [&](const Try &k) { return exact::hypot(k.run.you.x - t.run.you.x, k.run.you.z - t.run.you.z) < (narrow ? .1f : .25f) && std::fabs(k.run.you.breath - t.run.you.breath) < (narrow ? .05f : .12f); });
          if (!twin && kept.size() < (narrow ? size_t{3} : ranking ? KEEP : KEEP / 2)) kept.push_back({t.run, t.done, t.still, t.mannerly, t.cut}), t.run.trip.clock = 999;
        }
      }
    }
  };
  beam(true);   // today's three narrow attempts first, exactly as they were
  const Perfect narrow_best = best.time ? best : fallback;
  beam(false);  // then the wider one, which can only replace a run with a faster one
  if (!best.time || stop.stop_requested()) return stop.stop_requested() ? Perfect{} : fallback;
  // Polishing. The beam prunes by how a second looks, and a second can look bad because it
  // is setting up the next one, so the best run gets pieces of it changed and played again
  // from where that piece begins. Only a whole run that really arrives faster, and keeps
  // just as clear of anything solid, replaces it. Two rounds of a fixed size, whatever the
  // trip, so a long trip on a laptop with no fan doesn't cost what a short one saves.
  for (int round = 0; round < 2 && !stop.stop_requested(); round++) {
    std::vector<std::pair<Run, float>> at;  // the run at the start of each second, and its worst cut so far
    Run replay = opening;
    replay.you.moves = best.moves;
    float cut = 0;
    while (replay.trip.state == Trip::WALKING && at.size() <= best.moves.size()) {
      at.push_back({replay, cut});
      for (unsigned k = 0; k < 120 && replay.trip.state == Trip::WALKING; k++) replay.step(alone), cut = std::max(cut, Player::GIRTH - Player::solid_clear(replay.crowd, replay.you.x, replay.you.z));
    }
    struct Change { size_t second; uint8_t way; float time = 0; };
    std::vector<Change> changes;
    const size_t seconds = std::min(best.moves.size(), at.size());
    for (size_t n = 0; n < 10 && seconds; n++) {
      const size_t second = std::min(seconds - 1, (n * 2 + static_cast<size_t>(round)) * seconds / 20);
      for (uint8_t way : {uint8_t{0}, uint8_t{1}, uint8_t{3}, uint8_t{6}})
        if (way != best.moves[second] && changes.size() < 14) changes.push_back({second, way});
    }
    std::atomic<size_t> ticket{0};
    in_parallel([&] {
      Workers none(0);
      for (size_t i = ticket++; i < changes.size(); i = ticket++) {
        Change &change = changes[i];
        Run run = at[change.second].first;
        float trial_cut = at[change.second].second;
        run.you.moves = best.moves, run.you.moves[change.second] = change.way;
        while (run.trip.state == Trip::WALKING && run.trip.lasted() < best.time && !stop.stop_requested())
          run.step(none), trial_cut = std::max(trial_cut, Player::GIRTH - Player::solid_clear(run.crowd, run.you.x, run.you.z));
        if (run.trip.state == Trip::MADE_IT && trial_cut <= .02f) change.time = run.trip.time;
      }
    });
    const Change *won = nullptr;
    for (const Change &change : changes)
      if (change.time && change.time < best.time && (!won || change.time < won->time)) won = &change;
    if (!won) break;
    best.moves[won->second] = won->way, best.time = won->time;
  }
  return stop.stop_requested() ? Perfect{} : narrow_best.time && narrow_best.time < best.time ? narrow_best : best;
}

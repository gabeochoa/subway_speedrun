#pragma once
// The fastest way anybody has found through a trip: the computer plays it, with your legs, your breath and the same crowd.
// Every two seconds it goes back to its best few attempts and carries on from each of them in a few different ways.
#include "run.h"
#include <atomic>
#include <stop_token>
#include <thread>
#ifdef __APPLE__
#include <pthread/qos.h>
#endif

struct Perfect {
  float time = 0;              // 0 if it has not been worked out
  std::vector<uint8_t> moves;  // which of the player's styles, for every two seconds of it
};

// The answer does not depend on how many helpers there are.
inline Perfect find_perfect(Run start, int helpers, std::stop_token stop = {}) {
  static constexpr size_t KEEP = 3, WAYS = Player::STYLES.size();
  struct Try { Run run; bool done = false; float still = 0, cut = 0; };  // and the worst the body has been inside anything solid
  Workers alone(0);
  start.you.alone = true, start.you.moves = {0};
  while (start.trip.state == Trip::RIDING && !stop.stop_requested()) start.step(alone);
  start.you.moves.clear();
  std::vector<Try> kept;
  kept.push_back({std::move(start)});
  Perfect best, fallback;  // the fastest that kept clear, and the fastest there was if no way did
  while (!kept.empty() && !stop.stop_requested()) {
    std::vector<Try> next(kept.size() * WAYS);
    std::atomic<size_t> ticket{0};
    auto work = [&] {
      Workers none(0);
      for (size_t i = ticket++; i < next.size(); i = ticket++) {
        Try &t = next[i];
        t.run = kept[i / WAYS].run, t.cut = kept[i / WAYS].cut;
        t.run.you.moves.push_back(static_cast<uint8_t>(i % WAYS));
        for (unsigned k = 0; k < Player::STYLE_FOR && t.run.trip.state == Trip::WALKING && !stop.stop_requested(); k++) {
          t.run.step(none);
          t.cut = std::max(t.cut, Player::GIRTH - Player::solid_clear(t.run.crowd, t.run.you.x, t.run.you.z));
        }
        t.done = t.run.trip.state != Trip::WALKING;
        const FloorPlan &f = *t.run.floor;
        t.still = std::max(0.f, t.cut - .02f) * 1000.f + f.left_from(t.run.trip.to * f.tastes, t.run.you.x, t.run.you.z) / 2.4f + t.run.you.shaken * .5f - t.run.you.breath * 1.2f;
      }
    };
    {
      std::vector<std::jthread> threads;
      for (int i = 0; i < std::max(1, helpers); i++)
        threads.emplace_back([&] {
#ifdef __APPLE__
          pthread_set_qos_class_self_np(QOS_CLASS_UTILITY, 0);  // never in the way of the game
#endif
          work();
        });
    }
    if (stop.stop_requested()) break;
    for (Try &t : next) {
      if (!t.done || t.run.trip.state != Trip::MADE_IT) continue;
      Perfect &into = t.cut <= .02f ? best : fallback;
      if (into.time == 0 || t.run.trip.time < into.time) into = {t.run.trip.time, t.run.you.moves};
    }
    std::erase_if(next, [&](const Try &t) { return t.done || t.run.trip.clock > 400 || (best.time > 0 && t.run.trip.lasted() > best.time); });
    std::stable_sort(next.begin(), next.end(), [](const Try &a, const Try &b) { return a.still < b.still; });
    kept.clear();
    for (Try &t : next) {  // two that did the same thing are one
      const bool twin = std::ranges::any_of(kept, [&](const Try &k) { return exact::hypot(k.run.you.x - t.run.you.x, k.run.you.z - t.run.you.z) < .1f && std::fabs(k.run.you.breath - t.run.you.breath) < .05f; });
      if (!twin && kept.size() < KEEP) kept.push_back(std::move(t));
    }
  }
  return stop.stop_requested() ? Perfect{} : best.time ? best : fallback;
}

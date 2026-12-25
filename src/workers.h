#pragma once
// Runs one piece of work on every core and waits for it. afterhours::jobs::Pool hands results back on a later frame,
// which is right for loading but not for a crowd step that has to finish inside this one.
#include <atomic>
#include <condition_variable>
#include <functional>
#include <mutex>
#include <thread>
#include <vector>

class Workers {
  std::vector<std::jthread> threads;
  std::mutex mutex;
  std::condition_variable_any wake;
  std::atomic<unsigned> round{0};
  std::atomic<int> next{0}, left{0};
  int parts = 0;
  const std::function<void(int)> *job = nullptr;

  void help() {
    for (int i = next.fetch_add(1); i < parts; i = next.fetch_add(1)) {
      (*job)(i);
      left.fetch_sub(1, std::memory_order_release);
    }
  }

  void live(std::stop_token stop) {
    unsigned seen = 0;
    while (!stop.stop_requested()) {
      for (int spin = 0; spin < 4000 && round.load(std::memory_order_acquire) == seen; spin++) std::this_thread::yield();
      if (round.load(std::memory_order_acquire) == seen) {
        std::unique_lock lock(mutex);
        wake.wait(lock, stop, [&] { return round.load() != seen; });
        if (stop.stop_requested()) return;
      }
      seen = round.load(std::memory_order_acquire);
      active.fetch_add(1);
      if (round.load() == seen) help();
      active.fetch_sub(1);
    }
  }

  std::atomic<int> active{0};

public:
  explicit Workers(int extra) {
    for (int i = 0; i < extra; i++) threads.emplace_back([this](std::stop_token s) { live(s); });
  }
  ~Workers() {
    for (auto &t : threads) t.request_stop();
    wake.notify_all();
    threads.clear();  // join before the lock they wait on goes away
  }

  int size() const { return static_cast<int>(threads.size()) + 1; }

  // Calls f(first, last) over [0, n) in chunks. Results must not depend on which core ran which chunk.
  void each(int n, int chunk, const std::function<void(int, int)> &f) {
    if (n <= chunk || threads.empty()) return f(0, n);
    while (active.load() != 0) std::this_thread::yield();
    std::function<void(int)> piece = [&](int i) { f(i * chunk, std::min(n, (i + 1) * chunk)); };
    {
      std::lock_guard lock(mutex);
      job = &piece, parts = (n + chunk - 1) / chunk;
      left.store(parts), next.store(0);
      round.fetch_add(1, std::memory_order_release);
    }
    wake.notify_all();
    help();
    while (left.load(std::memory_order_acquire) > 0) std::this_thread::yield();
    while (active.load() != 0) std::this_thread::yield();
  }
};

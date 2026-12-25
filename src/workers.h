#pragma once
// Runs one piece of work on every core and waits for it. afterhours::jobs::Pool hands results back on a later frame,
// which is right for loading but not for a crowd step that has to finish inside this one.
#include <atomic>
#include <condition_variable>
#include <cstdint>
#include <functional>
#include <mutex>
#include <thread>
#include <vector>

class Workers {
  std::vector<std::jthread> threads;
  std::mutex mutex;
  std::condition_variable_any wake;
  // One number says which job this is, how many pieces it has, and the next piece to do. They have to move together:
  // apart, a slow worker could take a piece number from the last job and run it on this one, and somebody would be
  // moved twice.
  static constexpr int BITS = 20;
  static constexpr uint64_t MASK = (1u << BITS) - 1;
  std::atomic<uint64_t> ticket{0};
  std::atomic<int> left{0};
  const std::function<void(int)> *job = nullptr;

  uint64_t round() const { return ticket.load(std::memory_order_acquire) >> 2 * BITS; }

  void help() {
    for (;;) {
      uint64_t t = ticket.fetch_add(1, std::memory_order_acq_rel);
      if ((t & MASK) >= (t >> BITS & MASK)) return;
      (*job)(static_cast<int>(t & MASK));
      left.fetch_sub(1, std::memory_order_release);
    }
  }

  void live(std::stop_token stop) {
    uint64_t seen = 0;
    while (!stop.stop_requested()) {
      for (int spin = 0; spin < 4000 && round() == seen; spin++) std::this_thread::yield();
      if (round() == seen) {
        std::unique_lock lock(mutex);
        wake.wait(lock, stop, [&] { return round() != seen; });
        if (stop.stop_requested()) return;
      }
      seen = round();
      help();
    }
  }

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
    std::function<void(int)> piece = [&](int i) { f(i * chunk, std::min(n, (i + 1) * chunk)); };
    const uint64_t parts = static_cast<uint64_t>((n + chunk - 1) / chunk);
    {
      std::lock_guard lock(mutex);
      job = &piece, left.store(static_cast<int>(parts));
      ticket.store((round() + 1) << 2 * BITS | parts << BITS, std::memory_order_release);
    }
    wake.notify_all();
    help();
    while (left.load(std::memory_order_acquire) > 0) std::this_thread::yield();
  }
};

#pragma once
// How long starting up takes, piece by piece. Nothing is kept unless somebody asks, with
// SUBWAY_LOADING_TIMES=1 or --loading-times, and then every piece of work worth naming writes
// down when it started and how long it took. The check in tools/loading_times.py reads it.
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string>
#include <utility>
#include <vector>

namespace loading_times {

inline const std::chrono::steady_clock::time_point &began() {
  static const std::chrono::steady_clock::time_point at = std::chrono::steady_clock::now();
  return at;
}
inline double now() { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - began()).count(); }
inline bool &wanted() {
  static bool on = std::getenv("SUBWAY_LOADING_TIMES") != nullptr;
  return on;
}
struct Row { std::string what; double at, took; };
inline std::vector<Row> &rows() {
  static std::vector<Row> all;
  return all;
}
inline std::mutex &lock() {
  static std::mutex m;
  return m;
}
inline void keep(std::string what, double at, double took) {
  if (!wanted()) return;
  std::lock_guard held(lock());
  rows().push_back({std::move(what), at, took});
}
inline void mark(const std::string &what) { keep(what, now(), 0); }

// One piece of work, timed from here to the end of the block it is in.
struct Span {
  std::string what;
  double at = wanted() ? now() : 0;
  explicit Span(std::string named) : what(std::move(named)) {}
  ~Span() { if (wanted()) keep(what, at, now() - at); }
  Span(const Span &) = delete;
  Span &operator=(const Span &) = delete;
};

inline void print() {
  if (!wanted()) return;
  std::lock_guard held(lock());
  for (const Row &r : rows()) std::printf("loading\t%.3f\t%.3f\t%s\n", r.at, r.took, r.what.c_str());
  std::fflush(stdout);
  rows().clear();
}

}  // namespace loading_times

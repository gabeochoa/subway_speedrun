#pragma once
// A run is its seed and your keys, so this is all it takes to see the same run again.
#include "splits.h"
#include <cstdlib>
#include <filesystem>
#include <fstream>

struct Tape {
  struct Step { float yaw, pitch; int8_t forward, right; uint8_t buttons, spare = 0; };
  enum : uint8_t { HURRY = 1, TAP = 2 };
  static constexpr uint32_t MARK = 0x31504154;
  std::vector<Step> steps;
  float time = 0;  // how long the run took, or 0 if there is none

  // The run uses exactly what the tape says, so nothing is lost by writing it down.
  void write(Player &you) {
    auto whole = [](float v) { return static_cast<int8_t>(std::lround(std::clamp(v, -1.f, 1.f) * 127)); };
    steps.push_back({you.yaw, you.pitch, whole(you.keys.forward), whole(you.keys.right), static_cast<uint8_t>((you.keys.hurry ? HURRY : 0) | (you.keys.tap ? TAP : 0))});
    press(you, steps.size() - 1);
  }
  void press(Player &you, size_t step) const {
    if (step >= steps.size()) return;
    const Step &s = steps[step];
    you.alone = false, you.yaw = s.yaw, you.pitch = s.pitch;
    you.keys = {static_cast<float>(s.forward) / 127, static_cast<float>(s.right) / 127, (s.buttons & HURRY) != 0, (s.buttons & TAP) != 0};
  }

  // The time it gets there in, if that is still the same. Not once the station or the crowd has changed, and then it is 0.
  // Along the way it fills in how that run went.
  float holds_up(Run run, std::stop_token stop = {}, Splits *went = nullptr) const {
    Workers none(0);
    while (run.beat < steps.size() && run.trip.state < Trip::MADE_IT && !stop.stop_requested()) {
      press(run.you, run.beat), run.step(none);
      if (went) went->follow(run);
    }
    const float off = time - run.trip.time;  // runs from before the countdown have the wait for it in their time
    return run.trip.state == Trip::MADE_IT && (std::fabs(off) < .01f || (run.trip.came < 0 && std::fabs(off - Trip::GO) < .01f)) ? run.trip.time : 0;
  }

  static std::filesystem::path shelf(const std::string &seed) {
    const char *home = std::getenv("HOME");
#ifdef __APPLE__
    const char *folder = "Library/Application Support/Subway Speedrun/best";
#else
    const char *folder = ".local/share/subway_speedrun/best";
#endif
    return std::filesystem::path(home ? home : ".") / folder / std::format("{}.run", seed);
  }
  void save(const std::filesystem::path &path) const {
    std::error_code failed;
    std::filesystem::create_directories(path.parent_path(), failed);
    std::ofstream f(path, std::ios::binary);
    const uint32_t n = static_cast<uint32_t>(steps.size());
    f.write(reinterpret_cast<const char *>(&MARK), 4), f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(&time), 4);
    f.write(reinterpret_cast<const char *>(steps.data()), static_cast<std::streamsize>(n * sizeof(Step)));
  }
  static Tape load(const std::filesystem::path &path) {
    std::ifstream f(path, std::ios::binary);
    uint32_t mark = 0, n = 0;
    Tape t;
    f.read(reinterpret_cast<char *>(&mark), 4), f.read(reinterpret_cast<char *>(&n), 4), f.read(reinterpret_cast<char *>(&t.time), 4);
    if (!f || mark != MARK || n > 120 * 3600) return {};
    t.steps.resize(n);
    f.read(reinterpret_cast<char *>(t.steps.data()), static_cast<std::streamsize>(n * sizeof(Step)));
    return f ? t : Tape{};
  }
};

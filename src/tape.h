#pragma once
// A run is its seed and your keys, so this is all it takes to see the same run again. A minute of it is a few KB.
#include "small.h"
#include "splits.h"
#include <array>
#include <bit>
#include <cstdlib>
#include <filesystem>
#include <fstream>

struct Tape {
  struct Step { float yaw, pitch; int8_t forward, right; uint8_t buttons, spare = 0; };
  enum : uint8_t { HURRY = 1, TAP = 2 };
  static constexpr uint32_t PLAIN = 0x31504154, MARK = 0x32504154;  // the first runs were written down in full
  static constexpr float FINE = 16384;  // which way you look is written down in this many steps for a radian
  std::vector<Step> steps;
  float time = 0;          // how long the run took, or 0 if there is none
  std::string seed, name;  // which trip it was and who it was, if the file says so

  // The run uses exactly what the tape says, so nothing is lost by writing it down.
  void write(Player &you) {
    auto whole = [](float v) { return static_cast<int8_t>(std::lround(std::clamp(v, -1.f, 1.f) * 127)); };
    auto fine = [](float v) { return std::round(v * FINE) / FINE; };
    steps.push_back({fine(you.yaw), fine(you.pitch), whole(you.keys.forward), whole(you.keys.right), static_cast<uint8_t>((you.keys.hurry ? HURRY : 0) | (you.keys.tap ? TAP : 0))});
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
    const bool fits = std::ranges::all_of(steps, [](const Step &s) { return std::fabs(s.yaw) < 1e5f && std::round(s.yaw * FINE) == s.yaw * FINE && std::round(s.pitch * FINE) == s.pitch * FINE; });
    const uint32_t mark = fits ? MARK : PLAIN, n = static_cast<uint32_t>(steps.size());
    f.write(reinterpret_cast<const char *>(&mark), 4), f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(&time), 4);
    if (!fits) return void(f.write(reinterpret_cast<const char *>(steps.data()), static_cast<std::streamsize>(n * sizeof(Step))));
    for (const std::string &s : {seed, name}) f.put(static_cast<char>(std::min<size_t>(s.size(), 255))), f.write(s.data(), static_cast<std::streamsize>(std::min<size_t>(s.size(), 255)));
    Packer p;
    Hand hand;
    Step was{};
    for (const Step &s : steps) hand.each(was, s, [&](Drift &d, int by) { d.write(p, by); }), was = s;
    const std::string all = p.done();
    f.write(all.data(), static_cast<std::streamsize>(all.size()));
  }
  static Tape load(const std::filesystem::path &path) {
    std::ifstream f(path, std::ios::binary);
    uint32_t mark = 0, n = 0;
    Tape t;
    f.read(reinterpret_cast<char *>(&mark), 4), f.read(reinterpret_cast<char *>(&n), 4), f.read(reinterpret_cast<char *>(&t.time), 4);
    if (!f || (mark != MARK && mark != PLAIN) || n > 120 * 3600) return {};
    if (mark == PLAIN) {
      t.steps.resize(n);
      f.read(reinterpret_cast<char *>(t.steps.data()), static_cast<std::streamsize>(n * sizeof(Step)));
      return f ? t : Tape{};
    }
    for (std::string *s : {&t.seed, &t.name}) s->resize(static_cast<size_t>(std::max(0, f.get()))), f.read(s->data(), static_cast<std::streamsize>(s->size()));
    if (!f) return {};
    const std::string all{std::istreambuf_iterator<char>(f), {}};
    Unpacker p(all);
    Hand hand;
    Step was{};
    for (uint32_t i = 0; i < n && p.whole(); i++) hand.each(was, was, [&](Drift &d, int) { d.by = d.read(p); }), was = hand.moved(was), t.steps.push_back(was);
    return p.whole() ? t : Tape{};
  }
  // How long the run in a file took, without reading the rest of it. 0 if there is none.
  static float took(const std::filesystem::path &path) {
    std::ifstream f(path, std::ios::binary);
    uint32_t mark = 0, n = 0;
    float seconds = 0;
    f.read(reinterpret_cast<char *>(&mark), 4), f.read(reinterpret_cast<char *>(&n), 4), f.read(reinterpret_cast<char *>(&seconds), 4);
    return f && (mark == MARK || mark == PLAIN) ? seconds : 0;
  }

private:
  // Something that moves by a whole number every step: how many digits that has, which is mostly like the last time, and then the digits.
  struct Drift {
    std::array<std::array<Odds, 32>, 32> size;
    std::array<Odds, 32> down;
    std::array<std::array<Odds, 8>, 32> front;
    int by = 0;
    uint32_t last = 0;
    void write(Packer &p, int v) {
      const uint32_t u = static_cast<uint32_t>(std::abs(v)), n = static_cast<uint32_t>(std::bit_width(u));
      p.number(size[last].data(), 5, n), last = n;
      if (!n) return;
      p.bit(down[n], v < 0);
      digits(n, [&](Odds &o, int i) { p.bit(o, u >> i & 1); return u >> i & 1; });
    }
    int read(Unpacker &p) {
      const uint32_t n = p.number(size[last].data(), 5);
      last = n;
      if (!n) return 0;
      const bool less = p.bit(down[n]);
      const int v = static_cast<int>(digits(n, [&](Odds &o, int) { return static_cast<uint32_t>(p.bit(o)); }));
      return less ? -v : v;
    }
    template <class One> uint32_t digits(uint32_t n, One &&one) {
      uint32_t v = 1;
      for (int i = static_cast<int>(n) - 2; i >= 0; i--) {
        Odds flat;
        v = v * 2 + one(v < 8 ? front[n][v] : flat, i);
      }
      return v;
    }
  };
  struct Hand {
    Drift yaw, pitch, forward, right, buttons;
    template <class Fn> void each(const Step &was, const Step &now, Fn &&fn) {
      auto turned = [](float a, float b) { return static_cast<int>(std::lround(b * FINE)) - static_cast<int>(std::lround(a * FINE)); };
      fn(yaw, turned(was.yaw, now.yaw)), fn(pitch, turned(was.pitch, now.pitch)), fn(forward, now.forward - was.forward), fn(right, now.right - was.right), fn(buttons, now.buttons - was.buttons);
    }
    Step moved(const Step &s) const {
      auto on = [](float a, const Drift &d) { return static_cast<float>(static_cast<int>(std::lround(a * FINE)) + d.by) / FINE; };
      return {on(s.yaw, yaw), on(s.pitch, pitch), static_cast<int8_t>(s.forward + forward.by), static_cast<int8_t>(s.right + right.by), static_cast<uint8_t>(s.buttons + buttons.by)};
    }
  };
};

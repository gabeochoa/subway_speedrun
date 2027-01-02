#pragma once
// A run is its seed, your keys, and the way it went. The keys are the proof it was honest, for as
// long as people walk the way they did then; the way it went is what a ghost walks, so an update
// to how people walk never takes somebody's best run away. A minute of it is a few KB.
#include "paths.h"
#include "small.h"
#include "splits.h"
#include <array>
#include <cmath>
#include <bit>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <optional>
#include <set>

struct Tape {
  struct Step { float yaw, pitch; int8_t forward, right; uint8_t buttons, spare = 0; };
  // Where somebody was, twenty times a second: the plan, the height, which way they faced, and
  // enough of their legs to walk it again. sx and sz are where that part of the plan really is.
  struct Where { float t, x, z, y, sx, sz, yaw, steps, stopped, slope; int zone; };
  enum : uint8_t { HURRY = 1, TAP = 2 };
  static constexpr uint32_t PLAIN = 0x31504154, MARK = 0x32504154, KEPT = 0x33504154;  // in full, then small, then with the way it went
  static constexpr uint32_t WALKING = 5;  // how people walk in this game. 2 lines up for an escalator, 3 swings, 4 may shove or follow, 5 steps aside when you lean on them; an older tape is still proven under its own rules below
  static constexpr float FINE = 16384;  // which way you look is written down in this many steps for a radian
  std::vector<Step> steps;
  float time = 0;          // how long the run took, or 0 if there is none
  std::string seed, name, mode;  // which trip it was and who it was, if the file says so
  std::vector<Where> went;
  uint32_t rules = WALKING;  // 0 for a run from before the way it went was kept
  bool proven = false;       // played again from its keys in this game, and still that run. Never written down

  // The way it is going, while it goes. Twenty times a second is a few KB a minute, packed.
  void note(const Run &run) {
    const float t = run.trip.lasted();
    if (run.trip.state == Trip::WALKING ? !went.empty() && t - went.back().t < .05f : run.trip.state != Trip::MADE_IT || went.empty() || t <= went.back().t) return;
    const FloorPlan &f = *run.floor;
    const size_t here = f.zone[run.here()];
    const Spot to = f.shift[here];
    const float dx = std::sin(run.you.yaw) * .3f, dz = std::cos(run.you.yaw) * .3f;
    auto stepped = [&](float px, float pz) { const size_t c = static_cast<size_t>(f.cell(px, pz)); return f.open[c] && f.steep[c] && !f.belt[c] ? 1.f : 0.f; };
    const float stairs = (stepped(run.you.x + dx, run.you.z + dz) + stepped(run.you.x - dx, run.you.z - dz)) / 2;
    went.push_back({t, run.you.x, run.you.z, f.height(run.you.x, run.you.z) + .0875f * stairs, to.x, to.z, run.you.yaw, run.you.steps, run.you.stopped,
                    stairs > 0 ? std::clamp((f.height(run.you.x + dx, run.you.z + dz) - f.height(run.you.x - dx, run.you.z - dz)) / .6f, -.6f, .6f) : 0.f, static_cast<int>(here)});
  }
  // Where they are by now, or nobody. Over an edge of the plan they are simply on the other side.
  static std::optional<Where> along(const std::vector<Where> &went, float t) {
    if (went.size() <= 20 || t < went.front().t || t > went.back().t) return {};
    const size_t i = std::min(went.size() - 2, static_cast<size_t>(std::upper_bound(went.begin(), went.end(), t, [](float v, const Where &f) { return v < f.t; }) - went.begin() - 1));
    Where a = went[i];
    const Where &b = went[i + 1];
    if (a.zone != b.zone) return a;
    const float k = std::clamp((t - a.t) / std::max(.001f, b.t - a.t), 0.f, 1.f);
    a.x += (b.x - a.x) * k, a.z += (b.z - a.z) * k, a.y += (b.y - a.y) * k, a.slope += (b.slope - a.slope) * k;
    a.yaw += std::remainder(b.yaw - a.yaw, 2 * PI_F) * k, a.steps += (b.steps - a.steps) * k, a.stopped += (b.stopped - a.stopped) * k;
    return a;
  }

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
    run.walked(rules);  // nobody lined up in an older run, so its keys still lead exactly here
    Workers none(0);
    while (run.beat < steps.size() && run.trip.state < Trip::MADE_IT && !stop.stop_requested()) {
      press(run.you, run.beat), run.step(none);
      if (went) went->follow(run);
    }
    const float off = time - run.trip.time;  // runs from before the countdown have the wait for it in their time
    return run.trip.state == Trip::MADE_IT && (std::fabs(off) < .01f || (run.trip.came < 0 && std::fabs(off - Trip::GO) < .01f)) ? run.trip.time : 0;
  }

  static std::filesystem::path shelf(const std::string &seed) {
    return paths::support() / "best" / std::format("{}.run", seed);
  }
  bool save(const std::filesystem::path &path) const {
    return paths::replace_file(path, [this](std::ofstream &f) {
    const bool fits = std::ranges::all_of(steps, [](const Step &s) { return std::fabs(s.yaw) < 1e5f && std::round(s.yaw * FINE) == s.yaw * FINE && std::round(s.pitch * FINE) == s.pitch * FINE; });
    const uint32_t mark = fits ? KEPT : PLAIN, n = static_cast<uint32_t>(steps.size());
    f.write(reinterpret_cast<const char *>(&mark), 4), f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(&time), 4);
    if (!fits) return void(f.write(reinterpret_cast<const char *>(steps.data()), static_cast<std::streamsize>(n * sizeof(Step))));
    for (const std::string &s : {seed, name, mode}) f.put(static_cast<char>(std::min<size_t>(s.size(), 255))), f.write(s.data(), static_cast<std::streamsize>(std::min<size_t>(s.size(), 255)));
    const uint32_t places = static_cast<uint32_t>(went.size());
    f.write(reinterpret_cast<const char *>(&rules), 4), f.write(reinterpret_cast<const char *>(&places), 4);
    Packer p;
    Hand hand;
    Step was{};
    for (const Step &s : steps) hand.each(was, s, [&](Drift &d, int by) { d.write(p, by); }), was = s;
    std::array<Drift, 11> way;
    std::array<int, 11> before{};
    for (const Where &w : went) {
      const std::array<int, 11> now = counted(w);
      for (size_t i = 0; i < now.size(); i++) way[i].write(p, now[i] - before[i]);
      before = now;
    }
    const std::string all = p.done();
    f.write(all.data(), static_cast<std::streamsize>(all.size()));
    }, true);
  }
  static Tape load(const std::filesystem::path &path) {
    std::error_code failed;
    const auto bytes = std::filesystem::file_size(path, failed);
    if (failed || bytes <= 12 || bytes > 32 * 1024 * 1024) return {};
    std::ifstream f(path, std::ios::binary);
    uint32_t mark = 0, n = 0;
    Tape t;
    f.read(reinterpret_cast<char *>(&mark), 4), f.read(reinterpret_cast<char *>(&n), 4), f.read(reinterpret_cast<char *>(&t.time), 4);
    if (!f || (mark != KEPT && mark != MARK && mark != PLAIN) || !n || n > 120 * 3600 || !std::isfinite(t.time) || t.time < 0 || t.time > 7200) return {};
    t.rules = 0;
    if (mark == PLAIN) {
      if (bytes != 12 + static_cast<uintmax_t>(n) * sizeof(Step)) return {};
      t.steps.resize(n);
      f.read(reinterpret_cast<char *>(t.steps.data()), static_cast<std::streamsize>(n * sizeof(Step)));
      const bool sane = std::ranges::all_of(t.steps, [](const Step &s) { return std::isfinite(s.yaw) && std::fabs(s.yaw) <= 1e6f && std::isfinite(s.pitch) && std::fabs(s.pitch) <= 2; });
      return f && sane ? t : Tape{};
    }
    for (std::string *s : mark == KEPT ? std::vector{&t.seed, &t.name, &t.mode} : std::vector{&t.seed, &t.name}) s->resize(static_cast<size_t>(std::max(0, f.get()))), f.read(s->data(), static_cast<std::streamsize>(s->size()));
    uint32_t places = 0;
    if (mark == KEPT) f.read(reinterpret_cast<char *>(&t.rules), 4), f.read(reinterpret_cast<char *>(&places), 4);
    if (!f || places > 25 * 3600 || t.seed.contains('\0') || t.name.contains('\0') || t.mode.contains('\0')) return {};
    const std::string all{std::istreambuf_iterator<char>(f), {}};
    Unpacker p(all);
    Hand hand;
    Step was{};
    for (uint32_t i = 0; i < n && p.whole(); i++) {
      hand.each(was, was, [&](Drift &d, int) { d.by = d.read(p); });
      const auto moved = hand.moved(was);
      if (!moved) return {};
      was = *moved, t.steps.push_back(was);
    }
    std::array<Drift, 11> way;
    std::array<int64_t, 11> before{};
    static constexpr int64_t LOW[] = {0, -10000LL * 256, -10000LL * 256, -1000LL * 256, -10000LL * 256, -10000LL * 256, -100000LL * 1024, 0, 0, -256, 0};
    static constexpr int64_t HIGH[] = {7200000, 10000LL * 256, 10000LL * 256, 1000LL * 256, 10000LL * 256, 10000LL * 256, 100000LL * 1024, 100000LL * 256, 256, 256, 255};
    for (uint32_t i = 0; i < places && p.whole(); i++) {
      const int64_t was_t = before[0];
      for (size_t k = 0; k < before.size(); k++) {
        before[k] += way[k].read(p);
        if (before[k] < LOW[k] || before[k] > HIGH[k]) return {};
      }
      if (i && before[0] < was_t) return {};
      t.went.push_back(uncounted(before));
    }
    return p.whole() && t.steps.size() == n && t.went.size() == places ? t : Tape{};
  }
  // How long the run in a file took, without reading the rest of it. 0 if there is none.
  static float took(const std::filesystem::path &path) {
    std::error_code failed;
    const auto bytes = std::filesystem::file_size(path, failed);
    if (failed || bytes <= 12 || bytes > 32 * 1024 * 1024) return 0;
    std::ifstream f(path, std::ios::binary);
    uint32_t mark = 0, n = 0;
    float seconds = 0;
    f.read(reinterpret_cast<char *>(&mark), 4), f.read(reinterpret_cast<char *>(&n), 4), f.read(reinterpret_cast<char *>(&seconds), 4);
    if (!f || (mark != KEPT && mark != MARK && mark != PLAIN) || !n || n > 120 * 3600 || !std::isfinite(seconds) || seconds <= 0 || seconds > 7200) return 0;
    return mark == PLAIN && bytes != 12 + static_cast<uintmax_t>(n) * sizeof(Step) ? 0 : seconds;
  }

private:
  // The way it went, in whole numbers: thousandths of a second, 256ths of a metre, and the rest as fine as a ghost needs.
  static std::array<int, 11> counted(const Where &w) {
    auto n = [](float v, float fine) { return static_cast<int>(std::lround(v * fine)); };
    return {n(w.t, 1000), n(w.x, 256), n(w.z, 256), n(w.y, 256), n(w.sx, 256), n(w.sz, 256), n(w.yaw, 1024), n(w.steps, 256), n(w.stopped, 256), n(w.slope, 256), w.zone};
  }
  static Where uncounted(const std::array<int64_t, 11> &n) {
    auto v = [&](size_t i, float fine) { return static_cast<float>(n[i]) / fine; };
    return {v(0, 1000), v(1, 256), v(2, 256), v(3, 256), v(4, 256), v(5, 256), v(6, 1024), v(7, 256), v(8, 256), v(9, 256), static_cast<int>(n[10])};
  }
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
    std::optional<Step> moved(const Step &s) const {
      const int64_t yaw_at = std::lround(s.yaw * FINE) + yaw.by, pitch_at = std::lround(s.pitch * FINE) + pitch.by;
      const int64_t f = static_cast<int64_t>(s.forward) + forward.by, r = static_cast<int64_t>(s.right) + right.by, b = static_cast<int64_t>(s.buttons) + buttons.by;
      if (std::abs(yaw_at) >= 100000LL * static_cast<int64_t>(FINE) || std::abs(pitch_at) > 2 * static_cast<int64_t>(FINE) || f < -128 || f > 127 || r < -128 || r > 127 || b < 0 || b > 3) return {};
      return Step{static_cast<float>(yaw_at) / FINE, static_cast<float>(pitch_at) / FINE, static_cast<int8_t>(f), static_cast<int8_t>(r), static_cast<uint8_t>(b)};
    }
  };
};

// Which seeds have been finished. Ghosts are for a trip you have already made once, the daily
// trips too: the first time you are alone, whatever the setting says.
inline std::set<std::string> &finished_seeds() {
  static std::set<std::string> all;
  return all;
}
inline void note_finished(const std::string &seed) { finished_seeds().insert(seed); }
inline bool seed_finished(const std::string &key, const std::filesystem::path &file) {
  std::error_code failed;
  return finished_seeds().contains(key) || std::filesystem::exists(file, failed) || std::filesystem::exists(std::filesystem::path(file).replace_extension(".history"), failed);
}

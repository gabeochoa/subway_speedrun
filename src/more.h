#pragma once
// Every file in src/more is one idea. It says when it wants a turn, and without its file the game is what it was before.
#include "crowd_view.h"
#include "hud.h"
#include "sound.h"

struct Game;

// Something you can change while you play. It stays that way until the next time.
class Setting {
  float now;

public:
  const std::string name, about;
  const float usual, low, high;

  Setting(std::string called, std::string what, float value, float least = 0, float most = 1) : now(value), name(std::move(called)), about(std::move(what)), usual(value), low(least), high(most) { all().push_back(this); }
  Setting(const Setting &) = delete;
  operator float() const { return now; }
  void set(float v) { now = std::clamp(v, low, high); }

  static std::vector<Setting *> &all() {
    static std::vector<Setting *> every;
    return every;
  }
  static Setting *find(std::string_view called) {
    const auto it = std::ranges::find_if(all(), [&](const Setting *s) { return s->name == called; });
    return it == all().end() ? nullptr : *it;
  }
  static void load(const std::filesystem::path &path) {
    std::ifstream f(path);
    float v = 0;
    for (std::string called; f >> called >> v;)
      if (Setting *s = find(called)) s->set(v);
  }
  static void save(const std::filesystem::path &path) {
    std::error_code failed;
    std::filesystem::create_directories(path.parent_path(), failed);
    std::ofstream f(path);
    for (const Setting *s : all())
      if (s->now != s->usual) f << s->name << ' ' << s->now << '\n';
  }
};

struct More {
  std::string name, about;
  std::function<void(Game &)> start{};  // a trip has just been set out, or set out again
  std::function<void(Game &)> step{};   // and has moved on a little
  std::function<void(Game &)> keys{};   // you are playing, and may have pressed something
  std::function<void(Game &, View &, Zones &)> camera{};                 // look from somewhere else: move v.cam, call v.aim(), and say which parts of the station are in sight from there
  std::function<void(Game &, std::vector<CrowdView::Seat> &)> people{};  // somebody else to draw
  std::function<void(Game &, const View &, const Zones &)> things{};     // whatever moves has to be put where it is now. Zones are the parts in sight
  std::function<void(Game &, Hud &, float, float)> hud{};                // on top of the picture, which is this wide and high. h.board() is for anything with a board of its own
  std::function<void(Game &, Sounds &, Sounds::Moment &)> heard{};       // every frame, also while you type. Change or leave out what the game is about to play: m.count = false, m.crowds *= .5f
  std::function<void(Game &, Sounds &, float)> sound{};
  float usual = 1;                      // 0 for one that is off until somebody asks for it
  bool always = false;                  // it keeps its turns while it is off, and minds its own setting: writing a run down, listening for its key
};

class Idea {
  More what;
  Setting on;

public:
  explicit Idea(More m) : what(std::move(m)), on(what.name, what.about, what.usual) { all().push_back(this); }
  static std::vector<Idea *> &all() {
    static std::vector<Idea *> every;
    return every;
  }
  template <class Turn, class... Args> static void each(Turn More::*turn, Args &&...args) {
    for (const Idea *i : all())
      if ((i->on > 0 || i->what.always) && i->what.*turn) (i->what.*turn)(args...);
  }
};

// Practice mode is one switch, and the things that belong in it join it here with one line:
//   static bool joined = Practice::join({.step = ..., .press = ..., .line = [](Game &) { return "X  next stretch"; }});
// The mode itself says that it is on, shows every tool's line small, and makes sure no run in
// it counts. A tool only has to do what its keys do.
struct Practice {
  struct Tool {
    std::function<void(Game &)> start{}, step{}, press{};
    std::function<std::string(Game &)> line{};
  };
  static std::vector<Tool> &tools() {
    static std::vector<Tool> every;
    return every;
  }
  static bool join(Tool tool) { return tools().push_back(std::move(tool)), true; }
  static bool on() {
    const Setting *s = Setting::find("practice_mode");
    return s && *s > 0;
  }
};

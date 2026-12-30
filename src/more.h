#pragma once
// Every file in src/more is one idea. It says when it wants a turn, and without its file the game is what it was before.
#include "crowd_view.h"
#include "hud.h"
#include "sound.h"
#include "daily.h"
#include <cmath>
#include <map>
#include <sstream>

struct Game;

// Something you can change while you play. It stays that way until the next time.
class Setting {
  float now;

public:
  const std::string name, about;
  const float usual, low, high;
  bool part = false, terminal = false;
  const std::string covers;

  Setting(std::string called, std::string what, float value, float least = 0, float most = 1, std::string covered = "") : now(value), name(std::move(called)), about(std::move(what)), usual(value), low(least), high(most), covers(std::move(covered)) { all().push_back(this); }
  Setting(const Setting &) = delete;
  operator float() const { return now; }
  void set(float v) { if (std::isfinite(v)) now = std::clamp(v, low, high); }

  static std::vector<Setting *> &all() {
    static std::vector<Setting *> every;
    return every;
  }
  static Setting *find(std::string_view called) {
    static std::map<std::string, Setting *, std::less<>> by_name;
    static size_t known = 0;
    if (known != all().size()) { known = all().size(); for (Setting *s : all()) by_name.try_emplace(s->name, s); }  // ideas ask for each other by name every picture, and there are hundreds of them
    const auto it = by_name.find(called);
    return it == by_name.end() ? nullptr : it->second;
  }
  static void load(const std::filesystem::path &path) {
    std::ifstream f(path);
    std::vector<std::pair<std::string, float>> saved;
    for (std::string line; std::getline(f, line);) {
      std::istringstream in(line);
      std::string called, extra;
      float v = 0;
      if (in >> called >> v && std::isfinite(v) && !(in >> extra)) saved.push_back({called, v});
    }
    for (const auto &[called, v] : saved) if (Setting *s = find(called); s && !s->part && !s->terminal) s->set(v);
    for (const auto &[called, v] : saved) if (v <= 0) for (Setting *one : all()) if ((" " + one->covers + " ").contains(" " + called + " ")) one->set(0);
  }
  static bool save(const std::filesystem::path &path) {
    return paths::replace_file(path, [](std::ofstream &f) {
      for (const Setting *s : all())
        if (!s->part && !s->terminal && s->now != s->usual) f << s->name << ' ' << std::format("{}", s->now) << '\n';
    });
  }
};

struct More {
  std::string name, about;
  bool part = false, terminal = false;
  std::function<void(Game &)> settle{}; // background work that can change a picture, waited for before a test takes one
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
  explicit Idea(More m) : what(std::move(m)), on(what.name, what.about, what.part ? 1.f : what.usual) { on.part = what.part, on.terminal = what.terminal, all().push_back(this); }
  static std::vector<Idea *> &all() {
    static std::vector<Idea *> every;
    return every;
  }
  template <class Turn, class G, class... Args> static void each(Turn More::*turn, G &g, Args &&...args) {
    // Today's trip never has modifiers, whatever is lit for the next ordinary one.
    static constexpr std::string_view MODIFIERS = " rush_hour three_in_the_morning train_unloading sudden_stop wall_of_three rain_at_night snow_storm noon ";
    const bool daily = daily::of_seed(g.options.seed.name).has_value();
    for (const Idea *i : all())
      if ((i->on > 0 || i->what.always) && !(daily && MODIFIERS.contains(" " + i->what.name + " ")) && i->what.*turn) (i->what.*turn)(g, args...);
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

// Every car in sight, for the ideas that put things in cars. Each idea keeps its own
// distance and its own dice, so nothing moves.
namespace cars {
struct CarAt {
  size_t train = 0;
  int car = 0;
  const Berth *berth = nullptr;
  const Car *kind = nullptr;
  const Train::Visit *visit = nullptr;
  Stand now, stopped;
  Spot shift{0, 0};
  uint32_t dice = 0, visit_dice = 0;
  float distance = 0;
};
template <class G, class F> void each_car(G &g, const View &v, const Zones &seen, float furthest, uint32_t salt, F fn) {
  if (!g.riding()) return;
  for (size_t t = 0; t < g.floor->trains.size(); t++) {
    const Berth &b = g.floor->trains[t];
    const Train::Visit *visit = g.trip.trains[t].visit(g.trip.clock);
    if (!visit || std::fabs(g.gone[t]) > 400 || !seen[static_cast<size_t>(b.zone)] || g.crowd.doors.showing[t] < 0) continue;
    const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    const uint32_t visit_dice = Crowd::scramble(g.options.seed.number() * 104729 + static_cast<uint32_t>(t * 64 + static_cast<size_t>(visit - g.trip.trains[t].visits.data())));
    for (int k = 0; k < b.cars; k++) {
      const Stand now = b.car_at(k, car, g.gone[t]);
      const Spot middle = now.at.at(0, car.pitch / 2);
      const float distance = std::hypot(middle.x + shift.x - v.cam.position.x, middle.z + shift.z - v.cam.position.z);
      if (distance > furthest) continue;
      fn(CarAt{t, k, &b, &car, visit, now, b.car_at(k, car), shift, Crowd::scramble(visit_dice + static_cast<uint32_t>(k) * 7919 + salt), visit_dice, distance});
    }
  }
}
template <class G, class F> void each_car(G &g, const View &v, const Zones &seen, uint32_t salt, F fn) { each_car(g, v, seen, 90.f, salt, fn); }
// A piece in a car: right across it, ahead along it from the back, up off its floor.
inline Placed placed(const CarAt &c, float right, float ahead, float up, float turn, raylib::Vector3 dye) {
  const Spot p = c.now.at.at(right, ahead), stopped = c.stopped.at.at(right, ahead);
  Placed q{p.x + c.shift.x, c.now.y + c.now.tilt * ahead + up, p.z + c.shift.z, c.now.at.turn + turn};
  q.sx = p.x + c.shift.x - stopped.x, q.sz = p.z + c.shift.z - stopped.z, q.floor = c.now.y + c.now.tilt * ahead;
  q.r = dye.x, q.g = dye.y, q.b = dye.z, q.own = static_cast<float>(c.berth->zone + 1), q.lean_x = -std::sin(c.now.at.turn) * c.now.tilt, q.lean_z = -std::cos(c.now.at.turn) * c.now.tilt;
  return q;
}
inline void put(Piece &piece, const CarAt &c, float right, float ahead, float up = 0, float turn = 0, raylib::Vector3 dye = {1, 1, 1}) { piece.placed.push_back(placed(c, right, ahead, up, turn, dye)); }
template <class G> void put(G &g, const std::string &name, const CarAt &c, float right, float ahead, float up = 0, float turn = 0, raylib::Vector3 dye = {1, 1, 1}) {
  Piece &piece = g.station->rooms.piece(name);
  piece.reach = std::max(piece.reach, 26.f), piece.placed.push_back(placed(c, right, ahead, up, turn, dye));
}
// The same dice the sitters use, so a thing on a seat never lands under somebody.
inline bool taken(const CarAt &c, size_t chair) { return Crowd::share(Crowd::scramble(c.visit_dice + static_cast<uint32_t>(c.car) * 512 + static_cast<uint32_t>(chair)), 0) < .85f; }
}  // namespace cars

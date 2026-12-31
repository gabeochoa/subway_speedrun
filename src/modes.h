#pragma once
// How you play, in one row of the menu. A mode is one small description: its name and the few
// words under it, how fast the station goes in it, and where its records live. The modes
// themselves are one file each in src/more, and a new one only has to describe itself there.
// Practice is not described here at all: if its switch is in the game, it joins the row by
// itself, and turning it on or off anywhere else still leaves the row telling the truth.
#include "more.h"
#include "run.h"
#include "seed.h"
#include "tape.h"

#include <stop_token>

struct Game;

namespace modes {

// A saved run, played again to see whether it still holds up, and how it went along the way.
// One entry for each trip in it, which is one unless the mode chains trips together.
struct Checked {
  float time = 0;
  std::vector<Splits> splits;
};

struct Mode {
  std::string id;
  int number = 0;  // what the setting remembers, so a new mode never moves another one
  int order = 0;   // and where it sits in the row
  std::string label, detail;
  bool counts = true;     // runs in it are kept at all
  bool chains = false;    // one trip runs into the next, on one clock
  bool can_hurry = true;  // you, and the computer when it plays your trip
  std::function<float(float)> pace;  // what this mode does to the speed somebody was given
  std::string note;       // the one word beside the clock, when the mode needs one and it never changes
  // Medals on the best times page, against the shortest way at a good walk. The perfect run
  // only exists while that trip is being played, so the page measures against the walk, and
  // a mode where nobody can hurry needs its own numbers or the medals would be a lie.
  std::array<float, 3> medal{.78f, .88f, 1.04f};
  int set = 0;  // which circles, one bit each in number order
  raylib::Color color{120, 120, 120, 255};
  std::string shelf;  // where its records live, when that is not its own name
  std::function<void(Game &)> starting{};  // a run is about to be set out, and can say which trip it starts on
  std::function<void(Game &)> began{};   // a trip in this mode has just been set out
  std::function<void(Game &)> stepped{}; // and it has moved one fixed step
  std::function<Hud::Wording(Game &)> words{};
  std::function<Checked(const Run &, const Tape &, const Seed &, const std::string &, std::stop_token)> check{};
};

inline Setting setting{"mode", "How you play", 0, 0, 31};  // one bit a modifier. 1 was five trips before, and still is

inline const Mode &one_trip() {
  static const Mode one{.id = "one_trip", .number = 0, .order = 0, .label = "One trip", .detail = ""};
  return one;
}
inline std::vector<const Mode *> &registered() {
  static std::vector<const Mode *> every;
  return every;
}
struct Added {
  Mode what;
  explicit Added(Mode m) : what(std::move(m)) { what.set = 1 << (what.number - 1), registered().push_back(&what); }
};
inline Setting *practice() { return Setting::find("practice_mode"); }
inline const Mode &practice_mode() {
  static const Mode it{.id = "practice", .number = 9, .order = 90, .label = "Practice", .detail = "", .counts = false};
  return it;
}

// The circles, in row order. A modifier is on or off, never instead of another.
inline std::vector<const Mode *> modifiers() {
  std::vector<const Mode *> every = registered();
  std::ranges::sort(every, {}, &Mode::order);
  return every;
}
inline bool on(const Mode &m) { return static_cast<int>(setting) & m.set; }

// One exact set of circles as one mode, so everything that knew a mode still does. None on is
// the ordinary trip itself and one on is that mode itself, records and all. More than one is
// made here: pace and the rest applied one after the other in row order, however they were
// turned on, and its records live under the whole set and nowhere else.
inline const Mode &composite(int bits) {
  std::vector<const Mode *> mine;
  for (const Mode *m : modifiers())
    if (bits & m->set) mine.push_back(m);
  if (mine.empty()) return one_trip();
  if (mine.size() == 1) return *mine[0];
  static std::map<int, Mode> made;
  if (const auto it = made.find(bits); it != made.end()) return it->second;
  Mode out;
  out.set = bits, out.counts = true;
  for (const Mode *m : mine) {
    out.id += (out.id.empty() ? "" : "+") + m->id, out.label += (out.label.empty() ? "" : " + ") + m->label;
    out.counts &= m->counts, out.chains |= m->chains, out.can_hurry &= m->can_hurry;
    for (size_t i = 0; i < out.medal.size(); i++) out.medal[i] = std::max(out.medal[i], m->medal[i]);
    if (!out.check) out.check = m->check;
  }
  auto each = [mine](auto hook) {
    return [mine, hook](Game &g) {
      for (const Mode *m : mine)
        if (m->*hook) (m->*hook)(g);
    };
  };
  out.starting = each(&Mode::starting), out.began = each(&Mode::began), out.stepped = each(&Mode::stepped);
  out.pace = [mine](float given) {
    for (const Mode *m : mine)
      if (m->pace) given = m->pace(given);
    return given;
  };
  out.words = [mine](Game &g) {
    for (const Mode *m : mine)
      if (m->words) return m->words(g);
    std::string note;
    for (const Mode *m : mine) note += (note.empty() || m->note.empty() ? "" : "  ") + m->note;
    return Hud::Wording{.note = note};
  };
  return made[bits] = std::move(out);
}

// Every set there is, for records, and Practice behind them. Practice is no modifier.
inline std::vector<const Mode *> all() {
  std::vector<const Mode *> every;
  const int n = static_cast<int>(modifiers().size());
  for (int bits = 0; bits < 1 << n; bits++) {
    int set = 0;
    for (int i = 0; i < n; i++)
      if (bits >> i & 1) set |= modifiers()[static_cast<size_t>(i)]->set;
    every.push_back(&composite(set));
  }
  if (practice()) every.push_back(&practice_mode());
  return every;
}
inline const Mode &picked() {
  const Setting *on_ = practice();
  return on_ && *on_ > 0 ? practice_mode() : composite(static_cast<int>(setting));
}
inline const Mode *by_id(const std::string &id) {
  for (const Mode *m : all())
    if (m->id == id) return m;
  return nullptr;
}
inline void pick(const Mode &m) {
  if (Setting *on_ = practice()) on_->set(m.id == "practice" ? 1.f : 0.f);
  if (m.id != "practice") setting.set(static_cast<float>(m.set));
}
inline void toggle(const Mode &m) {
  if (Setting *on_ = practice()) on_->set(0);
  setting.set(static_cast<float>(static_cast<int>(setting) ^ m.set));
}

// Every mode keeps its own records, under the ordinary ones and never in them. One trip is
// exactly where it always was, so nothing anybody has already run moves.
inline std::filesystem::path shelf(const Mode &m, const std::string &seed) {
  const std::filesystem::path ordinary = Tape::shelf(seed);
  return m.id == "one_trip" ? ordinary : ordinary.parent_path() / (m.shelf.empty() ? m.id : m.shelf) / ordinary.filename();
}

// Finished once in this mode, on its own shelf. Ghosts wait for that, and an update never asks again.
inline bool finished(const Mode &m, const std::string &seed) { return seed_finished(m.id + ":" + seed, shelf(m, seed)); }
inline void note_finished(const Mode &m, const std::string &seed) { ::note_finished(m.id + ":" + seed); }

// How packed it is depends on the trip, the same however a trip is reached, except where the
// plan says it is always the evening rush. A chain replayed from its keys needs the same crowd
// the live chain had, so both ask here rather than either one knowing about hard plans itself.
inline int crowd_for(const Seed &seed, const FloorPlan &plan) { return plan.hard.people ? plan.hard.people : 900 + static_cast<int>(seed.number() * 2654435761u >> 22) % 601; }

// The run you are in. The menu can pick another mode while a trip waits behind it, and that
// trip still finishes in the mode it started in, so this is not the setting. The rest is what
// a chain of trips needs to remember between one trip and the next.
struct State {
  const Mode *active = nullptr, *pending = nullptr;  // a run about to start in its own mode, whatever the row says
  bool own = false;
  Seed base, seed;                 // the seed the run was started on, and the trip it is on now
  int leg = 0;
  float offset = 0;                // the one clock, less this trip's own clock
  float carry = 0;                 // the one clock when this trip was set out
  float final = 0;                 // how long the whole run lasted, once it is over
  unsigned at = 0;                 // fixed steps since the run started, across every trip in it
  bool between = false, done = false, next = false, record = false;
  int waiting = 0;  // fixed steps since the train was caught, so a second is a second however the clock rounded
  float before_time = 0;
  std::vector<Hud::Wording::Stop> stops;  // the stops made so far, with their splits
  std::vector<Splits> best, mine;  // how the best run went and how this one is going, one set of splits for each trip
  bool counted = false;            // whether the run counted where it started

  const Mode &mode() const { return active ? *active : one_trip(); }
  void begin(const Mode &m, const Seed &started) { *this = {}, active = &m, base = seed = started; }
  // The one clock, for whichever trip is handed in. A trip held behind the menu is not the
  // trip the station is running, and it still has to say how long it has lasted.
  float clock(const Trip &trip) const { return done ? final : std::max(0.f, offset + trip.clock); }
};

}  // namespace modes

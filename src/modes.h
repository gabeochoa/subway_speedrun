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
  float (*pace)(float) = nullptr;  // what this mode does to the speed somebody was given
  std::string note;       // the one word beside the clock, when the mode needs one and it never changes
  // Medals on the best times page, against the shortest way at a good walk. The perfect run
  // only exists while that trip is being played, so the page measures against the walk, and
  // a mode where nobody can hurry needs its own numbers or the medals would be a lie.
  std::array<float, 3> medal{.78f, .88f, 1.04f};
  std::string shelf;  // where its records live, when that is not its own name
  std::function<void(Game &)> starting{};  // a run is about to be set out, and can say which trip it starts on
  std::function<void(Game &)> began{};   // a trip in this mode has just been set out
  std::function<void(Game &)> stepped{}; // and it has moved one fixed step
  std::function<Hud::Wording(Game &)> words{};
  std::function<Checked(const Run &, const Tape &, const Seed &, const std::string &, std::stop_token)> check{};
};

inline Setting setting{"mode", "How you play", 0, 0, 9};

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
  explicit Added(Mode m) : what(std::move(m)) { registered().push_back(&what); }
};
inline Setting *practice() { return Setting::find("practice_mode"); }
inline const Mode &practice_mode() {
  static const Mode it{.id = "practice", .number = 9, .order = 90, .label = "Practice", .detail = "", .counts = false};
  return it;
}

// The row, in order. Practice is the last of them whenever the game has it.
inline std::vector<const Mode *> all() {
  std::vector<const Mode *> every{&one_trip()};
  every.insert(every.end(), registered().begin(), registered().end());
  if (practice()) every.push_back(&practice_mode());
  std::ranges::sort(every, {}, &Mode::order);
  return every;
}

// Practice sits on top of the setting rather than in it. Z or the terminal can turn it on in
// the middle of anything, and the row shows Practice while it is on and whatever you were
// playing before it once it is off, without anybody having to remember.
inline const Mode &picked() {
  const Setting *on = practice();
  if (on && *on > 0) return practice_mode();
  for (const Mode *m : all())
    if (m->number == static_cast<int>(setting) && m->id != "practice") return *m;
  return one_trip();
}
inline const Mode *by_id(const std::string &id) {
  for (const Mode *m : all())
    if (m->id == id) return m;
  return nullptr;
}
inline void pick(const Mode &m) {
  if (Setting *on = practice()) on->set(m.id == "practice" ? 1.f : 0.f);
  if (m.id != "practice") setting.set(static_cast<float>(m.number));
}
// The menu row, turned one either way and round the end.
inline void turn(int by) {
  const std::vector<const Mode *> every = all();
  int now = 0;
  for (size_t i = 0; i < every.size(); i++)
    if (every[i]->id == picked().id) now = static_cast<int>(i);
  const int n = static_cast<int>(every.size());
  pick(*every[static_cast<size_t>(((now + by) % n + n) % n)]);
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

// How packed it is depends on the trip, the same however a trip is reached.
inline int crowd_for(const Seed &seed) { return 900 + static_cast<int>(seed.number() * 2654435761u >> 22) % 601; }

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

#pragma once
// What is remembered about a trip after it is over: the last ten times, how the last and best
// tries went gate by gate, whom the splits race next time, and every train and way out a trip
// has taken you to. Plain files beside the best times. The menu reads them; a run only writes
// one when it finishes, so none of this is ever on the screen while you are running.
#include "seed.h"
#include "tape.h"

#include <cmath>
#include <map>
#include <set>
#include <sstream>

namespace trips {

// 0 your best run, 1 your last try, 2 the perfect run.
inline const char *races(int race) { return race == 1 ? "your last" : race == 2 ? "the perfect run" : "your best"; }

struct History {
  std::vector<float> tries;  // the last ten finished times, oldest first
  Splits last, best;
  int race = 0;
  int medal = -1;  // what the best run got, kept then, so an update never re-marks it. -1 from before this
};

inline std::filesystem::path shelf(const std::string &seed) { return Tape::shelf(seed).replace_extension(".history"); }

inline void put(std::ofstream &f, const Splits &s) {
  f << s.over << ' ' << s.from << ' ' << s.gates.size();
  for (const Splits::Gate &g : s.gates) f << ' ' << g.place << ' ' << std::format("{:.3f} {:.2f}", g.time, g.left);
  f << ' ' << s.marks.size();
  for (const Splits::Mark &m : s.marks) f << ' ' << std::format("{:.2f} {:.3f}", m.left, m.time);
  f << '\n';
}
inline bool sane_seconds(float v) { return std::isfinite(v) && v >= 0 && v <= 7 * 24 * 3600; }
inline bool sane_left(float v) { return std::isfinite(v) && v >= 0 && v <= 10000; }
// The station in the filename says how many named places a gate can point at. The plans are
// read once, only for their place lines, because the menu reads a lot of histories.
inline int places_for(const std::filesystem::path &file) {
  static std::map<std::string, int> known;
  const std::string station = Seed(file.stem().string()).station();
  if (const auto it = known.find(station); it != known.end()) return it->second;
  std::set<std::string> places;
  std::ifstream plan("resources/rooms/" + station + ".plan");
  for (std::string line; std::getline(plan, line);) {
    std::istringstream in(line);
    std::string word, zone, name;
    if (in >> word >> zone >> name && word == "place") places.insert(name);
  }
  return known[station] = places.empty() ? 64 : std::min(64, static_cast<int>(places.size()));
}
inline std::optional<Splits> got(std::ifstream &f, int places) {
  Splits s;
  size_t gates = 0, marks = 0;
  if (!(f >> s.over >> s.from >> gates) || gates > 65 || s.from < -1 || s.from >= places) return {};
  for (size_t i = 0; i < gates; i++) {
    Splits::Gate g;
    if (!(f >> g.place >> g.time >> g.left) || g.place < -1 || g.place >= places || !sane_seconds(g.time) || !sane_left(g.left)) return {};
    s.gates.push_back(g);
    if (g.place >= 0) s.been.set(static_cast<size_t>(g.place));
  }
  if (!(f >> marks) || marks > 250000) return {};
  for (size_t i = 0; i < marks; i++) {
    Splits::Mark m{};
    if (!(f >> m.left >> m.time) || !sane_left(m.left) || !sane_seconds(m.time)) return {};
    s.marks.push_back(m);
  }
  if (s.from >= 0) s.been.set(static_cast<size_t>(s.from));
  s.left = s.marks.empty() ? 0 : s.marks.back().left;
  return s.over ? s : Splits{};
}

inline History read_file(const std::filesystem::path &file) {
  History h;
  std::ifstream f(file);
  std::string word;
  int rules = 0;
  size_t tries = 0;
  if (!(f >> word >> rules >> h.race) || word != "trips" || (rules != 1 && rules != 2) || h.race < 0 || h.race > 2) return {};
  if (rules == 2 && !(f >> h.medal)) return {};
  if (h.medal < -1 || h.medal > 4 || !(f >> tries) || tries > 1000) return {};
  for (size_t i = 0; i < tries; i++) {
    float t = 0;
    if (!(f >> t) || !sane_seconds(t) || t <= 0) return {};
    h.tries.push_back(t);
  }
  const int places = places_for(file);
  const auto last = got(f, places);
  if (!last) return {};
  const auto best = got(f, places);
  std::string extra;
  if (!best || f >> extra) return {};
  h.last = *last, h.best = *best;
  return h;
}
// The colorblind splits keep their own older plain format: where it started, gates to a 999
// line, then marks. Anything short, outside the station or not a real time is refused whole.
inline Splits read_splits_file(const std::filesystem::path &file) {
  std::ifstream f(file);
  Splits own;
  std::string word;
  if (!(f >> own.from >> word) || word != "gates") return {};
  const int places = places_for(file);
  if (own.from < -1 || own.from >= places) return {};
  for (int place = 0;;) {
    if (!(f >> place)) return {};
    if (place == 999) break;
    Splits::Gate gate{place};
    if (own.gates.size() >= 65 || place < -1 || place >= places || !(f >> gate.time >> gate.left) || !sane_seconds(gate.time) || !sane_left(gate.left)) return {};
    own.gates.push_back(gate);
    if (place >= 0) own.been.set(static_cast<size_t>(place));
  }
  for (float left = 0, t = 0; f >> left;) {
    if (own.marks.size() >= 250000 || !(f >> t) || !sane_left(left) || !sane_seconds(t)) return {};
    own.marks.push_back({left, t});
  }
  if (!f.eof()) return {};
  if (own.from >= 0) own.been.set(static_cast<size_t>(own.from));
  own.over = own.gates.size() > 1 && own.marks.size() > 20;
  own.left = own.marks.empty() ? 0 : own.marks.back().left;
  return own;
}
inline History read(const std::string &seed) { return read_file(shelf(seed)); }
inline bool save_file(const std::filesystem::path &file, const History &h) {
  return paths::replace_file(file, [&](std::ofstream &f) {
    f << "trips 2 " << h.race << ' ' << h.medal << ' ' << h.tries.size();
    for (float t : h.tries) f << ' ' << std::format("{:.3f}", t);
    f << '\n';
    put(f, h.last), put(f, h.best);
  });
}
inline void save(const std::string &seed, const History &h) { save_file(shelf(seed), h); }

// Every way made, as "station goal" lines. The station is in there because both stations have
// ways with the same name on the sign.
inline std::set<std::string> &ways() {
  static std::set<std::string> made = [] {
    std::set<std::string> read;
    std::ifstream f(Tape::shelf("any").parent_path().parent_path() / "every_way.txt");
    for (std::string line; std::getline(f, line);)
      if (!line.empty()) read.insert(line);
    return read;
  }();
  return made;
}
inline void made(const std::string &station, const std::string &goal) {
  if (!ways().insert(station + " " + goal).second) return;
  const std::filesystem::path file = Tape::shelf("any").parent_path().parent_path() / "every_way.txt";
  paths::replace_file(file, [](std::ofstream &f) {
    for (const std::string &way : ways()) f << way << '\n';
  });
}

}  // namespace trips

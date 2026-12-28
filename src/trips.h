#pragma once
// What is remembered about a trip after it is over: the last ten times, how the last and best
// tries went gate by gate, whom the splits race next time, and every train and way out a trip
// has taken you to. Plain files beside the best times. The menu reads them; a run only writes
// one when it finishes, so none of this is ever on the screen while you are running.
#include "tape.h"

#include <set>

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
inline Splits got(std::ifstream &f) {
  Splits s;
  size_t gates = 0, marks = 0;
  if (!(f >> s.over >> s.from >> gates)) return {};
  for (size_t i = 0; i < gates; i++) {
    Splits::Gate g;
    if (!(f >> g.place >> g.time >> g.left)) return {};
    s.gates.push_back(g);
    if (g.place >= 0 && g.place < 64) s.been.set(static_cast<size_t>(g.place));
  }
  if (!(f >> marks)) return {};
  for (size_t i = 0; i < marks; i++) {
    Splits::Mark m{};
    if (!(f >> m.left >> m.time)) return {};
    s.marks.push_back(m);
  }
  if (s.from >= 0 && s.from < 64) s.been.set(static_cast<size_t>(s.from));
  s.left = s.marks.empty() ? 0 : s.marks.back().left;
  return s.over ? s : Splits{};
}

inline History read_file(const std::filesystem::path &file) {
  History h;
  std::ifstream f(file);
  std::string word;
  int rules = 0;
  size_t tries = 0;
  if (!(f >> word >> rules >> h.race) || word != "trips") return {};
  if (rules >= 2 && !(f >> h.medal)) return {};
  if (!(f >> tries)) return {};
  h.race = std::clamp(h.race, 0, 2);
  for (size_t i = 0; i < tries; i++) {
    float t = 0;
    if (!(f >> t)) return {};
    if (t > 0) h.tries.push_back(t);
  }
  h.last = got(f), h.best = got(f);
  return h;
}
inline History read(const std::string &seed) { return read_file(shelf(seed)); }
inline void save_file(const std::filesystem::path &file, const History &h) {
  std::error_code failed;
  std::filesystem::create_directories(file.parent_path(), failed);
  std::ofstream f(file);
  f << "trips 2 " << h.race << ' ' << h.medal << ' ' << h.tries.size();
  for (float t : h.tries) f << ' ' << std::format("{:.3f}", t);
  f << '\n';
  put(f, h.last), put(f, h.best);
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
  std::error_code failed;
  std::filesystem::create_directories(file.parent_path(), failed);
  std::ofstream f(file);
  for (const std::string &way : ways()) f << way << '\n';
}

}  // namespace trips

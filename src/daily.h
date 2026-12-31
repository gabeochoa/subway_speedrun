#pragma once
// The daily trip, with no server behind it. A day is a day in New York, so the trip changes for
// everybody at the same moment, at midnight there. The date is the seed, which the menu already
// used, so a given date is still the trip it always was. What you did is kept in one plain file
// beside your best times: the try that counted, and the best practice since.
#include "hud.h"
#include "tape.h"

#include <chrono>
#include <cmath>
#include <map>
#include <sstream>

namespace daily {

using namespace std::chrono;

// Bumped if the trip a date makes, or what a result means, ever changes. It goes in the shared
// words, so two results can be compared without asking which game made them.
inline constexpr int RULES = 1;

struct Date {
  sys_days day;
  bool operator==(const Date &) const = default;
  auto operator<=>(const Date &) const = default;
  Date operator+(int n) const { return {day + days(n)}; }
  Date operator-(int n) const { return {day - days(n)}; }

  static Date first() { return {sys_days{2026y / December / 25}}; }  // the day the game was first played
  int number() const { return static_cast<int>((day - first().day).count()) + 1; }
  std::string seed() const {
    const year_month_day at{day};
    return std::format("{}{:02}{:02}", int(at.year()), unsigned(at.month()), unsigned(at.day()));
  }
  // The trip a day hands out. Fulton St joins the daily on Jan 11, 2027 and not before, so
  // every day up to then keeps the date as its seed and the trip it always had. From that day
  // a hash of the day number gives about a third of the days to Fulton St, and those days
  // carry FULT and the day number as their seed instead of the date: the station is in the
  // name, the way an ordinary Fulton St seed has it. The other days keep the date, which
  // still hashes between the first two stations. Typing the date of a Fulton St day still
  // gives the old typed trip for that number, because a typed seed never moves; it just is
  // not that day's daily. The book keeps naming every day by its date, so old results and
  // streaks read exactly as they did.
  std::string trip_seed() const {
    if (day < sys_days{2027y / January / 11} || Crowd::scramble(static_cast<uint32_t>(number()) * 2654435761u + 0xf017u) % 3 != 2) return seed();
    return std::format("FULT{:04}", number());
  }
  std::string said(bool year = false) const {
    static constexpr const char *DAYS[] = {"Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"};
    static constexpr const char *MONTHS[] = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
    const year_month_day at{day};
    return std::format("{}, {} {}{}", DAYS[weekday{day}.c_encoding()], MONTHS[unsigned(at.month()) - 1], unsigned(at.day()), year ? std::format(", {}", int(at.year())) : "");
  }
  std::string short_said() const {
    static constexpr const char *MONTHS[] = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"};
    const year_month_day at{day};
    return std::format("{} {}, {}", MONTHS[unsigned(at.month()) - 1], unsigned(at.day()), int(at.year()));
  }
};

// Midnight in New York, daylight saving and all, without carrying a list of time zones. The
// clocks there go forward on the second Sunday in March and back on the first one in November.
inline Date in_new_york(std::time_t when) {
  const sys_seconds utc{seconds(when)};
  const auto year = year_month_day{floor<days>(utc)}.year();
  const sys_seconds forward = sys_days{year / March / Sunday[2]} + hours(7), back = sys_days{year / November / Sunday[1]} + hours(6);
  return {floor<days>(utc + hours(utc >= forward && utc < back ? -4 : -5))};
}
// A script can put the clock where it wants it, to film midnight or test it. Nobody else can.
inline std::time_t &forced_clock() { static std::time_t at = 0; return at; }
inline std::time_t now() { return forced_clock() ? forced_clock() : std::time(nullptr); }
inline Date today() { return in_new_york(now()); }

// Midnight in New York at the start of a day, in UTC. The short day starts on standard time and
// the long one on daylight time, which is the whole of the trick.
inline std::time_t midnight(Date date) {
  const auto year = year_month_day{date.day}.year();
  const Date forward{sys_days{year / March / Sunday[2]}}, back{sys_days{year / November / Sunday[1]}};
  return static_cast<std::time_t>(duration_cast<seconds>((date.day + hours(date > forward && date <= back ? 4 : 5)).time_since_epoch()).count());
}
inline int seconds_left(std::time_t when = now()) { return static_cast<int>(midnight(in_new_york(when) + 1) - when); }
inline std::string countdown(std::time_t when = now()) {
  const int left = std::max(0, seconds_left(when));
  return std::format("{}:{:02}:{:02}", left / 3600, left / 60 % 60, left % 60);
}
// The day a run belongs to. It is put into the run when the doors open and never asked again, so
// starting before zero and finishing after it lands on the old day, and the new day is still open.
inline bool started_in_time(Date day, std::time_t started) { return started >= midnight(day) && started < midnight(day + 1); }

// The day a seed is, if it is one. A year ahead as well, so looking at a day that has not
// happened yet is seen for what it is and spends that day's one try.
inline std::optional<Date> of_seed(const std::string &seed) {
  if (seed.size() != 8) return {};
  std::optional<Date> date;
  if (seed.starts_with("FULT") && seed.substr(4).find_first_not_of("0123456789") == std::string::npos) date = Date::first() + (std::stoi(seed.substr(4)) - 1);
  else if (seed.find_first_not_of("0123456789") == std::string::npos) {
    const year_month_day at{year(std::stoi(seed.substr(0, 4))) / month(static_cast<unsigned>(std::stoi(seed.substr(4, 2)))) / day(static_cast<unsigned>(std::stoi(seed.substr(6, 2))))};
    if (at.ok()) date = Date{sys_days{at}};
  }
  // Only the seed a day really hands out is that day. A date typed for a Fulton St day is an
  // ordinary old seed, and so is a FULT name with a day number that day never gave out.
  return date && *date >= Date::first() && *date <= today() + 366 && date->trip_seed() == seed ? date : std::nullopt;
}

// One day of it. The try that counted is kept apart from practice, and an old day played later
// only ever fills in the practice half.
struct Result {
  enum { NONE, STARTED, MADE, WRONG_TRAIN, OUTSIDE, UNFINISHED };
  int ended = NONE;      // how the try that counted went, or NONE if that day was never played on the day
  float time = 0;        // and how long it took
  int medal = -1;        // -1 while the perfect run is still being worked out
  int bumps = 0;
  bool missed = false;   // the 7:05 went without you
  bool out = false;      // you were going up to the street, not for a train
  std::string squares = "-----";  // a fifth of the way each: G fast, Y ordinary, R slow, - never got there
  float practice = 0;            // the best since, on the day or later
  int tries = 0;                 // trips finished, the one that counted among them
  bool counted() const { return ended != NONE; }
  bool over() const { return ended > STARTED; }
};

// Nothing means the file was there but this game does not understand it, so saving must not
// replace it. A missing or empty file is simply a new book.
inline std::optional<std::map<Date, Result>> read_file(const std::filesystem::path &file) {
  std::ifstream f(file);
  std::string line;
  if (!std::getline(f, line)) return std::map<Date, Result>{};
  std::istringstream header(line);
  std::string word, extra;
  int rules = 0;
  if (!(header >> word >> rules) || word != "daily" || rules != RULES || header >> extra) return {};
  std::map<Date, Result> read;
  auto seconds = [](float v) { return std::isfinite(v) && v >= 0 && v <= 7 * 24 * 3600; };
  while (std::getline(f, line)) {
    if (line.empty()) continue;
    std::istringstream in(line);
    std::string seed, extra;
    Result r;
    int missed = 0, out = 0;
    if (!(in >> seed >> r.ended >> r.time >> r.medal >> r.bumps >> missed >> out >> r.squares >> r.practice >> r.tries) || in >> extra) continue;
    if (seed.size() != 8 || seed.find_first_not_of("0123456789") != std::string::npos) continue;
    const year_month_day at{year(std::stoi(seed.substr(0, 4))) / month(static_cast<unsigned>(std::stoi(seed.substr(4, 2)))) / day(static_cast<unsigned>(std::stoi(seed.substr(6, 2))))};
    if (!at.ok() || Date{sys_days{at}} < Date::first()) continue;
    if (r.ended < Result::NONE || r.ended > Result::UNFINISHED || !seconds(r.time) || !seconds(r.practice) || r.medal < -1 || r.medal > 4 || r.bumps < 0 || r.bumps > 1000000 || r.tries < 0 || r.tries > 1000000) continue;
    if ((missed != 0 && missed != 1) || (out != 0 && out != 1) || r.squares.size() != 5 || r.squares.find_first_not_of("GYR-") != std::string::npos) continue;
    r.missed = missed, r.out = out;
    read[Date{sys_days{at}}] = r;
  }
  return read;
}
inline std::filesystem::path book_file() { return Tape::shelf("any").parent_path().parent_path() / "daily.txt"; }
inline bool &book_understood() {
  static bool understood = true;
  return understood;
}
inline std::map<Date, Result> &book() {
  static std::map<Date, Result> days = [] {
    auto read = read_file(book_file());
    book_understood() = read.has_value();
    return read ? *read : std::map<Date, Result>{};
  }();
  return days;
}
inline const Result *kept(Date date) {
  const auto it = book().find(date);
  return it == book().end() ? nullptr : &it->second;
}
inline void save() {
  (void)book();
  if (!book_understood()) return;
  paths::replace_file(book_file(), [](std::ofstream &f) {
    f << "daily " << RULES << '\n';
    for (const auto &[date, r] : book()) f << date.seed() << ' ' << r.ended << ' ' << std::format("{:.3f}", r.time) << ' ' << r.medal << ' ' << r.bumps << ' ' << r.missed << ' ' << r.out << ' ' << r.squares << ' ' << std::format("{:.3f}", r.practice) << ' ' << r.tries << '\n';
  });
}

// Days in a row up to this one. Showing up is what counts, not making the train, and playing a
// day later never mends a gap.
inline int in_a_row(Date date) {
  int n = 0;
  for (; kept(date) && kept(date)->counted(); date = date - 1) n++;
  return n;
}
inline int streak() { return kept(today()) && kept(today())->counted() ? in_a_row(today()) : in_a_row(today() - 1); }

inline std::string how(const Result &r) {
  if (r.ended == Result::MADE) return r.out ? (r.missed ? "out late" : "out by the 7:05") : r.missed ? "missed the 7:05, made the next one" : "made the 7:05";
  return r.ended == Result::WRONG_TRAIN ? "wrong train" : r.ended == Result::OUTSIDE ? "wrong way out" : r.ended == Result::UNFINISHED ? "did not finish" : "";
}
inline std::string short_result(const Result &r) {
  if (r.ended == Result::MADE) return Hud::timer(r.time);
  if (r.ended == Result::WRONG_TRAIN) return "Wrong train";
  if (r.ended == Result::OUTSIDE) return "Wrong exit";
  return r.ended == Result::UNFINISHED ? "Did not finish" : r.ended == Result::STARTED ? "Started" : "";
}

// The whole result in three lines, to paste anywhere. The squares are fifths of the way there,
// so they say where it went well and where it did not, and nothing about which way you went.
// The number, the rules, how it ended and the time are all two people need to be put in order:
// made it before wrong train before did not finish, then the clock, then fewer bumps.
inline std::string words(Date date, const Result &r) {
  static constexpr const char *MEDAL[] = {"", "bronze, ", "silver, ", "gold, ", "top time, "};
  std::string squares;
  for (char c : r.squares) squares += c == 'G' ? "\U0001F7E9" : c == 'Y' ? "\U0001F7E8" : c == 'R' ? "\U0001F7E5" : "\u2B1B";
  const int row = in_a_row(date);
  return std::format("Subway Speedrun #{} (v{}), {}\n{}{}{}\n{}  {} {}{}", date.number(), RULES, date.short_said(), r.time > 0 ? Hud::timer(r.time) + ", " : "", r.ended == Result::MADE && r.medal > 0 ? MEDAL[std::min(r.medal, 4)] : "", how(r), squares, r.bumps, r.bumps == 1 ? "bump" : "bumps", row > 1 ? std::format(", {} days in a row", row) : "");
}

}  // namespace daily

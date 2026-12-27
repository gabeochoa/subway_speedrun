// Checks the daily trip's calendar: midnight in New York through both clock changes, the
// numbering, what a streak is, and that the shared words rank two people without naming a place.
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#define AFTER_HOURS_ENABLE_E2E_TESTING
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"
#include "src/plugins/e2e_testing/app.h"

#include "daily.h"
#include <cstdio>

using namespace std::chrono;
static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}
static std::time_t utc(sys_days day, int hour) { return static_cast<std::time_t>(duration_cast<seconds>((day + hours(hour)).time_since_epoch()).count()); }

int main() {
  const auto day = [](int y, unsigned m, unsigned d) { return daily::Date{sys_days{year(y) / month(m) / std::chrono::day(d)}}; };
  check(daily::Date::first().number() == 1 && day(2026, 12, 27).number() == 3 && day(2027, 1, 1).number() == 8, "the days are numbered from the first one");
  check(day(2026, 12, 27).seed() == "20261227" && day(2026, 12, 27).said() == "Sunday, Dec 27", "a date is its seed, and says its day");
  // Winter: midnight in New York is 05:00 UTC. Summer: 04:00.
  check(daily::in_new_york(utc(sys_days{2026y / December / 27}, 4)) == day(2026, 12, 26), "before midnight in New York it is still yesterday");
  check(daily::in_new_york(utc(sys_days{2026y / December / 27}, 5)) == day(2026, 12, 27), "and at midnight there the day turns, wherever you are");
  check(daily::in_new_york(utc(sys_days{2027y / July / 4}, 3)) == day(2027, 7, 3) && daily::in_new_york(utc(sys_days{2027y / July / 4}, 4)) == day(2027, 7, 4), "in summer it turns an hour earlier in UTC");
  // 2027: the clocks go forward on March 14 and back on November 7, and no day is lost or lived twice.
  check(daily::in_new_york(utc(sys_days{2027y / March / 15}, 4)) == day(2027, 3, 15), "the short day still ends at midnight");
  check(daily::in_new_york(utc(sys_days{2027y / November / 8}, 4)) == day(2027, 11, 7) && daily::in_new_york(utc(sys_days{2027y / November / 8}, 5)) == day(2027, 11, 8), "and so does the long one");
  check(!daily::of_seed("20260230") && !daily::of_seed("20261224") && !daily::of_seed("UNIONSQ") && daily::of_seed("20261227"), "only real days are daily seeds");

  daily::Result made;
  made.ended = daily::Result::MADE, made.time = 102.18f, made.medal = 3, made.bumps = 2, made.squares = "GGYGR";
  daily::book()[day(2027, 2, 10)] = made, daily::book()[day(2027, 2, 11)] = made;
  daily::Result late;
  late.practice = 90;  // an old day, played later
  daily::book()[day(2027, 2, 12)] = late;
  check(daily::in_a_row(day(2027, 2, 11)) == 2 && daily::in_a_row(day(2027, 2, 12)) == 0, "showing up is the streak, and an old day mends no gap");
  const std::string said = daily::words(day(2027, 2, 11), made);
  std::printf("%s\n", said.c_str());
  check(said.contains("#49 (v1)") && said.contains("1:42.18, gold, made the 7:05") && said.contains("2 bumps, 2 days in a row"), "three lines put two people in order");
  check(!said.contains("Union") && !said.contains("Times") && std::ranges::count(said, '\n') == 2, "and they name no station and no way there");
  // Started at 23:59:50 in New York, finished after zero: the old day, and the new one still open.
  const daily::Date old = day(2027, 2, 20);
  daily::forced_clock() = daily::midnight(old + 1) - 10;
  check(daily::today() == old && daily::countdown() == "0:00:10" && daily::started_in_time(old, daily::now()), "ten seconds left, and a run started now is in time");
  daily::book().erase(old), daily::book().erase(old + 1);
  daily::book()[old] = made;  // finished and put away under the day locked into the run
  daily::forced_clock() = daily::midnight(old + 1) + 90;
  check(daily::today() == old + 1 && daily::kept(old) && daily::kept(old)->time == made.time && !daily::kept(daily::today()), "after zero it lands on the old day and the new day is still open");
  check(!daily::started_in_time(old, daily::now()) && daily::started_in_time(daily::today(), daily::now()), "and starting now belongs to the new day");
  daily::forced_clock() = 0;
  check(daily::seconds_left(daily::midnight(day(2027, 3, 14))) == 23 * 3600 && daily::seconds_left(daily::midnight(day(2027, 11, 7))) == 25 * 3600, "the short day counts down 23 hours and the long one 25");
  return failures ? 1 : 0;
}

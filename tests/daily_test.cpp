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

#include "test_home.h"
#include "daily.h"
#include "more.h"
#include "trips.h"
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <limits>

using namespace std::chrono;
static int failures = 0;
static void check(bool ok, const std::string &what) {
  std::printf("%s  %s\n", ok ? "ok  " : "FAIL", what.c_str());
  failures += !ok;
}
static std::time_t utc(sys_days day, int hour) { return static_cast<std::time_t>(duration_cast<seconds>((day + hours(hour)).time_since_epoch()).count()); }

static std::filesystem::path scratch(const char *name) {
  const std::filesystem::path folder = std::filesystem::temp_directory_path() / "subway_records_test";
  std::filesystem::create_directories(folder);
  return folder / name;
}
static void write_file(const std::filesystem::path &file, const std::string &text) { std::ofstream(file) << text; }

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
  {
    // Every day before Fulton St joins the daily keeps the date as its seed, which covers
    // every day that had happened when the station was added and the days right after.
    // The letters are where those dates landed before there was a third station.
    const std::string wanted = "ttutuutuuuuuutttt";
    bool same = true;
    for (size_t i = 0; i < wanted.size(); i++) {
      const daily::Date date = daily::Date::first() + static_cast<int>(i);
      same &= date.trip_seed() == date.seed() && Seed(date.trip_seed()).station() == (wanted[i] == 'u' ? "union_sq" : "times_sq") && daily::of_seed(date.trip_seed()) == date;
    }
    check(same && daily::Date::first() + 17 == day(2027, 1, 11), "every daily day before Jan 11, 2027 is the seed and the station it always was");
    int fulton = 0, days = 0;
    bool shaped = true, round_trip = true;
    for (daily::Date date = day(2027, 1, 11); date < day(2027, 12, 11); date = date + 1) {
      days++, fulton += Seed(date.trip_seed()).station() == "fulton_st";
      shaped &= (Seed(date.trip_seed()).station() == "fulton_st") == date.trip_seed().starts_with("FULT");
      round_trip &= daily::of_seed(date.trip_seed()) == date;
      // The date still names the day in the book, and typing it is still the old typed trip.
      shaped &= date.seed().size() == 8 && Seed(date.seed()).station() != "fulton_st";
    }
    check(days == 334 && fulton > 80 && fulton < 150 && shaped && round_trip, "from Jan 11 about a third of the days are at Fulton St, with FULT and the day number as the seed");
    check(!daily::of_seed("FULT0003") && !daily::of_seed("FULT9999") && !daily::of_seed("FULTK7MP"), "a FULT name no day gave out is not a daily seed");
  }
  check(!daily::of_seed("20260230") && !daily::of_seed("20261224") && !daily::of_seed("UNIONSQ") && daily::of_seed("20261227"), "only real days are daily seeds");

  {
    const std::filesystem::path file = scratch("daily.txt");
    write_file(file,
               "daily 1\n"
               "20261227 2 60.500 3 2 0 0 GGYGR 0.000 1\n"
               "abcdefgh 2 60 3 0 0 0 GGGGG 0 1\n"
               "20261340 2 60 3 0 0 0 GGGGG 0 1\n"
               "20261228 2 1e30 3 0 0 0 GGGGG 0 1\n"
               "20261229 2 61 3 0 0\n"
               "20261230 99 62 3 0 0 0 GGGGG 0 1\n"
               "20261231 5 0.000 0 4 0 0 ----- 55.250 2\n");
    const auto read = daily::read_file(file);
    check(read && read->size() == 2 && read->contains(day(2026, 12, 27)) && read->contains(day(2026, 12, 31)) && read->at(day(2026, 12, 27)).time == 60.5f && read->at(day(2026, 12, 31)).practice == 55.25f,
          "one damaged daily line loses only itself");
    write_file(file, "daily 2\n20261227 2 60 3 0 0 0 GGGGG 0 1\n");
    check(!daily::read_file(file), "a daily book from a newer game is not understood or replaced");
    write_file(file, "daily 1\n20261227 2 60.500 3 2 0 0 GGYGR 0.000 1\n");
    const auto valid = daily::read_file(file);
    check(valid && valid->size() == 1 && valid->begin()->second.squares == "GGYGR" && valid->begin()->second.bumps == 2, "a valid daily book reads exactly as it did");
  }

  {
    const std::filesystem::path file = scratch("48.history");
    const std::string valid = "trips 2 0 3 2 60.500 55.250\n1 0 2 1 10.000 100.00 -1 60.500 0.00 2 100.00 10.000 0.00 60.500\n1 0 1 15 55.250 0.00 1 0.00 55.250\n";
    write_file(file, valid);
    trips::History read = trips::read_file(file);
    check(read.tries.size() == 2 && read.last.gates.size() == 2 && read.best.gates[0].place == 15 && read.medal == 3, "a valid trip history reads exactly as it did");
    trips::save_file(file, read);
    check(trips::read_file(file).last.gates[1].time == 60.5f, "and it survives a round trip");
    for (const char *bad : {"trips 2 0 -1 0\n0 -1 0 0\n1 0 1 -2 10 5 0\n",
                            "trips 2 0 -1 0\n0 -1 0 0\n1 0 1 63 10 5 0\n",
                            "trips 2 0 -1 0\n0 -1 0 0\n1 0 1 64 10 5 0\n",
                            "trips 2 0 -1 999999999\n",
                            "trips 2 0 -1 0\n0 -1 999999999 0\n0 -1 0 0\n",
                            "trips 2 0 -1 1 1e30\n0 -1 0 0\n0 -1 0 0\n",
                            "trips 3 0 -1 0\n0 -1 0 0\n0 -1 0 0\n"}) {
      write_file(file, bad);
      check(trips::read_file(file).tries.empty() && !trips::read_file(file).best.over && !trips::read_file(file).last.over, "damaged trip history is refused whole");
    }
  }

  {
    const std::filesystem::path file = scratch("48.run");
    Tape tape;
    tape.time = 12.5f, tape.seed = "48", tape.steps = {{0, 0, 127, 0, 1}, {.25f, -.125f, 127, 10, 3}};
    tape.save(file);
    check(Tape::load(file).steps.size() == 2 && Tape::took(file) == 12.5f, "a valid run still loads");
    std::filesystem::resize_file(file, 33 * 1024 * 1024);
    check(Tape::load(file).steps.empty() && Tape::took(file) == 0, "an oversized run is refused before it is read");
    auto plain = [&](float time, float yaw, uint32_t n = 1) {
      std::ofstream f(file, std::ios::binary);
      const uint32_t mark = Tape::PLAIN;
      f.write(reinterpret_cast<const char *>(&mark), 4), f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(&time), 4);
      const Tape::Step step{yaw, 0, 127, 0, 1};
      if (n) f.write(reinterpret_cast<const char *>(&step), sizeof step);
    };
    plain(12, std::numeric_limits<float>::quiet_NaN());
    check(Tape::load(file).steps.empty(), "a run with no real direction cannot poison the simulation");
    plain(std::numeric_limits<float>::infinity(), 0);
    check(Tape::load(file).steps.empty() && Tape::took(file) == 0, "an infinite run time is not a record");
    plain(.001f, 0, 0);
    check(Tape::load(file).steps.empty() && Tape::took(file) == 0, "an empty run cannot claim an unbeatable time");
    plain(12, 0);
    std::filesystem::resize_file(file, 12);
    check(Tape::load(file).steps.empty() && Tape::took(file) == 0, "a truncated run header is not a record either");
  }

  {
    // A directory where the part file belongs makes the open fail without touching permissions.
    for (const char *name : {"kept.history", "kept.run"}) {
      const std::filesystem::path file = scratch(name);
      write_file(file, "the old record, byte for byte\n");
      std::filesystem::create_directories(file.string() + ".part");
      const bool saved = std::string(name).ends_with("history") ? trips::save_file(file, {}) : Tape{}.save(file);
      std::ifstream in(file, std::ios::binary);
      const std::string kept{std::istreambuf_iterator<char>(in), {}};
      check(!saved && kept == "the old record, byte for byte\n", "a save that cannot open leaves the old record alone");
      std::filesystem::remove_all(file.string() + ".part");
    }
    const std::filesystem::path short_part = scratch("short.txt");
    write_file(short_part, "old\n");
    const bool saved = paths::replace_file(short_part, [](std::ofstream &f) { f.setstate(std::ios::failbit); });
    std::ifstream in(short_part);
    check(!saved && std::string{std::istreambuf_iterator<char>(in), {}} == "old\n", "a save that fails partway is never renamed over the old one");
  }

  {
    static Setting first{"records_test_first", "a test setting", 0, 0, 10}, second{"records_test_second", "another", 0, 0, 10};
    first.set(1.2345677f);
    const std::filesystem::path file = scratch("settings.txt");
    Setting::save(file);
    first.set(0);
    Setting::load(file);
    check(static_cast<float>(first) == 1.2345677f, "a setting comes back with every bit it left with");
    first.set(4), second.set(0);
    write_file(file, "records_test_first nan\nthis line is not a setting\nrecords_test_second 3\nrecords_test_first inf\n");
    Setting::load(file);
    check(static_cast<float>(first) == 4 && static_cast<float>(second) == 3, "bad settings lines lose only themselves");
    first.set(std::numeric_limits<float>::quiet_NaN()), first.set(std::numeric_limits<float>::infinity());
    check(static_cast<float>(first) == 4, "a setting refuses values that are not numbers");
    first.set(0), second.set(0);
  }

  {
    const std::filesystem::path file = scratch("48.splits");
    std::string marks;
    for (int i = 0; i < 21; i++) marks += std::format("{} {}\n", 100 - i, i);
    write_file(file, "0\ngates\n1 10 100\n-1 60 0\n999\n" + marks);
    const Splits read = trips::read_splits_file(file);
    check(read.over && read.gates.size() == 2 && read.been.test(0) && read.been.test(1) && read.been.count() == 2, "valid colorblind splits keep their gates");
    write_file(file, "2\ngates\n1 10 100\n-1 60 0\n999\n" + marks);
    check(!trips::read_splits_file(file).been.test(0), "the end gate does not pretend the run visited place 0");
    for (const std::string &bad : {"0\ngates\n64 10 5\n999\n" + marks, "0\ngates\n1 10\n999\n" + marks, "0\ngates\n1 1e30 5\n999\n" + marks})
      write_file(file, bad), check(!trips::read_splits_file(file).over && trips::read_splits_file(file).gates.empty(), "damaged colorblind splits are refused whole");
  }

  {
    const std::filesystem::path file = scratch("48-1-00-00.png");
    std::filesystem::remove(file), std::filesystem::remove(scratch("48-1-00-00-2.png"));
    auto write = [](const char *text) { return [text](const std::filesystem::path &chosen) { std::ofstream(chosen) << text; return true; }; };
    const auto first = paths::write_new_file(file, write("the first card"));
    const auto second = paths::write_new_file(file, write("another mode, same time"));
    std::ifstream in(file);
    check(first && second && second->filename() == "48-1-00-00-2.png" && std::string{std::istreambuf_iterator<char>(in), {}} == "the first card", "a second card never overwrites the first");
    const std::filesystem::path nowhere = scratch("cannot.png");
    std::filesystem::remove(nowhere);
    check(!paths::write_new_file(nowhere, [](const std::filesystem::path &chosen) { std::ofstream(chosen) << "half"; return false; }) && !std::filesystem::exists(nowhere), "a failed card export is reported and its stub removed");
  }

  {
    // A sentinel record in a profile of our own: borrowing a test home must point every path
    // elsewhere and leave that profile exactly as it was. The borrowed home also keeps the
    // rest of this test away from the player's book.
    const std::filesystem::path profile = scratch("player-profile");
    std::filesystem::create_directories(profile);
    for (const char *name : {"HOME", "APPDATA", "USERPROFILE"}) setenv(name, profile.c_str(), 1);
    std::filesystem::create_directories(paths::support()), std::filesystem::create_directories(paths::cache());
    write_file(paths::support() / "daily.txt", "daily 1\n20261227 2 60.500 3 2 0 0 GGYGR 0.000 1\n");
    const std::filesystem::path players_cache = paths::cache(), players_book = paths::support() / "daily.txt";
    for (int i = 0; i < 6; i++) write_file(players_cache / std::format("{}.ways", i), "kept routes");
    const std::filesystem::path borrowed = paths::a_home_for_tests();
    std::ifstream in(players_book);
    check(borrowed != profile && paths::support().string().starts_with(borrowed.string()) && paths::pictures().string().starts_with(borrowed.string()) && paths::cache().string().starts_with(borrowed.string()) &&
              std::string{std::istreambuf_iterator<char>(in), {}}.contains("20261227 2"),
          "a test script writes in its own home, not the player's");
    int cache_entries = 0;
    for (const auto &e : std::filesystem::directory_iterator(players_cache)) cache_entries += e.path().extension() == ".ways";
    check(cache_entries == 6 && daily::book().empty() && !std::filesystem::exists(paths::cache()), "the unit tests cannot see a counted day or evict kept routes");
  }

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

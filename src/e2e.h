#pragma once
// Plays the real game from a script, for the tests in tests/e2e. Afterhours reads the scripts and presses the keys, and this
// adds what only this game has. The clock stands still unless a script says how far to run it, so a key always goes down at
// the same moment, whatever the frame rate.
//   until SECONDS         let the station run until the clock says this
//   until_done            or until the trip is over
//   fps N                 frames a second from here on
//   film NAME             everything from here on goes into NAME.mp4 beside the screenshots, with its sound
//   cut                   that is the end of the film
//   stand ZONE X D YAW PITCH   puts you there, the way --stand does
//   type_its_seed         types the seed of the trip you are on
//   main_menu             opens the main menu, pausing the trip if there is one. The look is whatever --menu says
//   every_setting_once    the settings a player wants are each on one menu page, and the station's switches are on none of them
//   expect_volumes        the same trip mixed at each sound slider, and what the sliders leave behind
//   expect_saved_settings a saved 0 for part of the game is ignored, and a real choice is still kept
//   walking_rules N          how people walk from here on, as Tape::WALKING counts it
//   setting NAME N        one setting, by name, without the terminal flashing up in the middle of a film
//   daily_result DAYS_AGO SECONDS  a daily trip counted that many days ago, with today left unplayed, so a script can be played twice
//   daily_clock SECONDS  the daily clock, that many seconds before midnight in New York, or after it below zero
//   expect_cameras N  at least N station camera cuts settled with a body in the picture, by the depth
//   best_time SEED SECONDS  a finished trip on the shelf of the mode you picked
//   mode NAME            pick how you play, the way the menu row does
//   modifier NAME        turn one circle on or off
//   run_for SECONDS      let it run this long from here, across trips if it has to
//   until_over           let it run until the whole run is over, however many trips that is
//   expect_stop N        the chain is on this stop
//   expect_perfect_plays_back always|if_found   V plays exactly the run the computer promised, step for step
//   expect_pace_under X  nobody in the station walks faster than this
//   expect_record MODE SEED, expect_no_record MODE SEED   what is on that mode's shelf
//   steam_name NAME       a made-up Steam on this computer, signed in as that name
//   ghost_strength N    how strong a ghost is, for looking at it side by side
//   never_finished SEED   that trip has never been finished here, whatever an earlier script left
//   runs_here N           runs for this trip, made on the spot into this test's own friends folder. The game ships none
//   keep NAME             writes down everything: the trip, the trains, you, and everybody in the station
//   remember NAME         the same, and with --check it also has to be what an earlier game wrote down under that name in --notes
//   expect_screenshot NAME   it looks like tests/baselines/NAME.png, and what it looks like now is in tests/screenshots. --update-baselines keeps them all as they are
//   on_day YEAR MONTH DAY a quarter past seven in the evening of that day in New York, wherever a date is written
//   show_words on|off     the clock, the splits and the hints over the picture, for looking at the station alone
//   set_benchmark_fps 0   from here on every frame is drawn, as fast as it goes, and dump_profile, expect_fps_above and expect_p99_below say how fast
//   expect_same NAME      it is all exactly the way it was then
//   expect_other NAME     it is not
//   expect_people NAME N  at least N% of the people are the same ones as then, wherever they have got to
//   expect_in_place NAME N   and at least N% are within a metre of where they were
#include "src/plugins/e2e_testing/perf_commands.h"
#include "src/plugins/e2e_testing/terminal_commands.h"
#include "src/plugins/e2e_testing/screenshot_baseline.h"
#include <bit>
#include <map>

// The numbers as they are in memory, so nothing gets rounded on the way.
struct Snapshot {
  std::vector<uint32_t> run, people;
  static constexpr size_t EACH = 5;  // numbers for one person: who they are, where they stand, which way they look, and what they are up to
  bool operator==(const Snapshot &) const = default;

  explicit Snapshot(const Game &g) {
    auto number = [&](auto v) { run.push_back(std::bit_cast<uint32_t>(v)); };
    for (char c : g.options.seed.name) number(static_cast<int>(c));
    for (int v : {static_cast<int>(g.trip.from), static_cast<int>(g.trip.to), g.trip.want, g.trip.rode, static_cast<int>(g.trip.state), g.you.hits, static_cast<int>(g.beat)}) number(v);
    for (float v : {g.trip.clock, g.trip.leaves, g.trip.best, g.trip.time, g.trip.state >= Trip::MADE_IT ? g.trip.perfect : 0.f, g.you.x, g.you.z, g.you.yaw, g.you.breath, g.you.shaken}) number(v);
    for (float v : g.gone) number(v);
    for (const Train &t : g.trip.trains)
      for (const Train::Visit &v : t.visits) number(v.due), number(v.leaves), number(v.service);
    const Crowd &c = g.crowd;
    std::vector<size_t> order(c.x.size());
    for (size_t i = 0; i < order.size(); i++) order[i] = i;
    std::ranges::sort(order, {}, [&](size_t i) { return c.luck[i]; });
    for (size_t i : order) {
      for (float v : {c.luck[i], c.x[i], c.z[i], c.yaw[i]}) people.push_back(std::bit_cast<uint32_t>(v));
      people.push_back(c.kind[i] | static_cast<uint32_t>(c.who[i]) << 8 | static_cast<uint32_t>(c.from[i]) << 16 | static_cast<uint32_t>(c.goal[i]) << 24);
    }
  }
  explicit Snapshot(const std::filesystem::path &path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    const std::streampos whole = f.tellg();
    f.seekg(0);
    for (auto *v : {&run, &people}) {
      uint32_t n = 0;
      if (!f.read(reinterpret_cast<char *>(&n), 4) || static_cast<std::streamoff>(n) * 4 > whole - f.tellg()) { run.clear(), people.clear(); return; }
      v->resize(n);
      if (!f.read(reinterpret_cast<char *>(v->data()), static_cast<std::streamsize>(n) * 4)) { run.clear(), people.clear(); return; }
    }
    if (f.tellg() != whole || people.size() % EACH) run.clear(), people.clear();  // a partial person is not a snapshot to compare against
  }
  void save(const std::filesystem::path &path) const {
    std::filesystem::create_directories(path.parent_path());
    std::ofstream f(path, std::ios::binary);
    for (const auto *v : {&run, &people}) {
      const uint32_t n = static_cast<uint32_t>(v->size());
      f.write(reinterpret_cast<const char *>(&n), 4), f.write(reinterpret_cast<const char *>(v->data()), static_cast<std::streamsize>(n) * 4);
    }
  }

  // How many people are in both, and how many of those are within this far of where they were.
  struct Shared { size_t of = 0, both = 0, close_by = 0; };
  Shared with(const Snapshot &other, float reach) const {
    std::map<uint32_t, size_t> at;
    for (size_t i = 0; i < other.people.size(); i += EACH) at[other.people[i]] = i;
    Shared s;
    for (size_t i = 0; i < people.size(); i += EACH) {
      s.of++;
      const auto it = at.find(people[i]);
      if (it == at.end()) continue;
      auto apart = [&](size_t k) { return std::bit_cast<float>(people[i + k]) - std::bit_cast<float>(other.people[it->second + k]); };
      s.both++, s.close_by += std::hypot(apart(1), apart(2)) <= reach;
    }
    return s;
  }
  std::string against(const Snapshot &then) const {
    const Shared s = with(then, 0);
    return std::format("{}, and {} of {} people are the same ones in the same place", run == then.run ? "the trip, the trains and you are the same" : "the trip, the trains or you are different", s.close_by, s.of);
  }
};

static int play_scripts(Game &g, int argc, char **argv) {
  using namespace testing;
  std::map<std::string, Snapshot> notes;
  const std::filesystem::path folder = g.options.notes;
  auto halt = [&] { g.stop = [] { return true; }; };
  bool running = false;
  unsigned run_to = 0, progress_at = 0;  // on the way to somewhere, so only some of the pictures are worth drawing
  int still_frames = 0;  // frames a running command has waited without the game moving at all
  float dt = 0;
  Sounds sounds(true);
  Reel reel;
  std::string filming;
  bool every_frame = false;
  std::vector<GLsync> flying;
  std::vector<float> settings_at_first;
  for (const Setting *s : Setting::all()) settings_at_first.push_back(*s);
  auto afresh = [&] {
    for (size_t i = 0; i < settings_at_first.size() && i < Setting::all().size(); i++) Setting::all()[i]->set(settings_at_first[i]);
    notes.clear(), daily::forced_clock() = 0, ghosts::strength = .40f, g.feedback.open = false, g.feedback.kept.clear(), g.feedback.picture.clear();
    every_frame = false, dt = 1 / static_cast<float>(g.options.fps), g.typing.reset(), g.terminal.open = false, g.speed = 1, g.options.seed = Seed(), g.options.room.clear(), g.options.people = 0, g.you.alone = false, g.options.words = true, g.menu.open = false, g.menu.held.reset(), g.menu.riding.reset(), menu::station_setting.set(0), menu::look_setting.set(0), modes::setting.set(0), modes::practice() ? modes::practice()->set(0) : void(), g.enter(), halt(); if (!g.options.menu.empty()) g.menu.show(g, false); };

  auto stuck = [&] {
    const unsigned now = g.mode().chains ? g.mode_state.at : g.beat;
    if (now != progress_at) progress_at = now, still_frames = 0;
    return ++still_frames > 1200;  // generous for a fast frame rate, finite for a terminal left open
  };
  Feedback::folder = paths::support() / "feedback";  // this test's own home, not a folder every checkout shares
  auto app = E2EApp::create(argc, argv, [&](SystemManager &sm) {
    auto note = [&](PendingE2ECommand &cmd, const std::string &name) -> const Snapshot * {
      const auto it = notes.find(name);
      if (it == notes.end()) cmd.fail(std::format("nothing was kept under {}", name));
      return it == notes.end() ? nullptr : &it->second;
    };
    auto run_until = [&](PendingE2ECommand &cmd, std::function<bool()> there, const char *too_long = nullptr, std::function<bool()> really = {}) {
      if (cmd.start_running(0)) g.stop = there, running = true, progress_at = g.mode().chains ? g.mode_state.at : g.beat, still_frames = 0;
      else if (!there() && stuck()) return halt(), running = false, cmd.fail(std::format("{} waited while the game was not moving at all", cmd.name));
      if (there()) {
        halt(), running = false;
        if (too_long && !really()) cmd.fail(too_long);
        else cmd.consume();
      }
    };
    register_command<float>(sm, "until", [&, run_until](PendingE2ECommand &cmd, float t) { if (!std::isfinite(t) || t < -60 || t > 3600) return cmd.fail("until needs a clock time in the trip"); run_until(cmd, [&g, t] { return g.trip.clock >= t; }); });
    register_command(sm, "until_done", [&, run_until](PendingE2ECommand &cmd) { run_until(cmd, [&g] { return g.trip.state >= Trip::MADE_IT || g.trip.clock > 400; }, "the trip did not finish before the clock ran out", [&g] { return g.trip.state >= Trip::MADE_IT; }); });
    register_command<float>(sm, "run_for", [&](PendingE2ECommand &cmd, float t) {
      if (!std::isfinite(t) || t < 0 || t > 3600) return cmd.fail("run_for needs seconds from 0 to 3600");
      if (cmd.start_running(0)) run_to = (g.mode().chains ? g.mode_state.at : g.beat) + static_cast<unsigned>(t * 120), g.stop = [&] { return (g.mode().chains ? g.mode_state.at : g.beat) >= run_to; }, running = true, progress_at = g.mode().chains ? g.mode_state.at : g.beat, still_frames = 0;
      else if ((g.mode().chains ? g.mode_state.at : g.beat) < run_to && stuck()) return halt(), running = false, cmd.fail("run_for waited while the game was not moving at all");
      if ((g.mode().chains ? g.mode_state.at : g.beat) >= run_to) halt(), running = false, cmd.consume();
    });
    register_command(sm, "until_over", [&, run_until](PendingE2ECommand &cmd) { run_until(cmd, [&g] { return g.over || g.mode_state.at > 120 * 1800; }, "the run did not finish before the clock ran out", [&g] { return g.over; }); });
    register_command<float>(sm, "fps", [&](PendingE2ECommand &cmd, float n) { if (!std::isfinite(n) || n < 1 || n > 1000) return cmd.fail("fps needs a rate from 1 to 1000"); dt = 1 / n, cmd.consume(); });
    register_command<std::string>(sm, "film", [&](PendingE2ECommand &cmd, std::string name) { filming = name, cmd.consume(); });
    register_command(sm, "cut", [&](PendingE2ECommand &cmd) { reel.finish(), cmd.consume(); });
    register_command<std::string, float, float, float, float>(sm, "stand", [&](PendingE2ECommand &cmd, std::string zone, float x, float d, float yaw, float pitch) {
      const std::string was = std::exchange(g.options.stand, std::format("{} {} {} {} {}", zone, x, d, yaw, pitch));
      const std::vector<Standing> at = Standing::all(g);
      g.options.stand = was, g.fresh = true, g.you.alone = false;
      if (at.empty()) return cmd.fail(std::format("no part of the station is called {}", zone));
      at[0].take(g.you), cmd.consume();
    });
    // Put the camera round somebody carrying a pizza, for looking at the pose.
    register_command<int, float, float>(sm, "pizza_shot", [&](PendingE2ECommand &cmd, int which, float angle, float rest) {
      int seen = -1;
      for (size_t i = 0; i < g.crowd.x.size(); i++) {
        const float who = static_cast<float>(g.view.body(g.crowd.kind[i], Crowd::scramble(g.crowd.dice[i] + 977 * (g.crowd.place[i] + 1u)))) + g.crowd.luck[i] * .99f;
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        if (!CrowdView::carries_pizza(who) || g.floor->car[g.floor->zone[c]] >= 0 || g.floor->wall[c] < 1.2f || ++seen != which) continue;
        if (rest < 0) {  // on the stairs, mid-step
          for (size_t k = 0; k < g.floor->cells(); k++) if (g.floor->steep[k] && g.floor->open[k] && g.floor->wall[k] > 1.4f && g.floor->zones[g.floor->zone[k]] == "main") {
            g.crowd.x[i] = g.crowd.last_x[i] = g.floor->x0 + (static_cast<float>(k % static_cast<size_t>(g.floor->w)) + .5f) * FloorPlan::CELL;
            g.crowd.z[i] = g.crowd.last_z[i] = g.floor->z0 + (static_cast<float>(k / static_cast<size_t>(g.floor->w)) + .5f) * FloorPlan::CELL;
            break;
          }
          rest = 0;
        }
        g.crowd.pause[i] = rest > .5f ? 30.f : 0.f, g.crowd.rest[i] = rest, g.crowd.yaw[i] = g.crowd.last_yaw[i] = .6f, g.crowd.phase[i] = g.crowd.last_phase[i] = .3f;
        const float a = .6f + angle;
        g.you.x = g.you.last_x = g.crowd.x[i] + std::sin(a) * 2.2f, g.you.z = g.you.last_z = g.crowd.z[i] + std::cos(a) * 2.2f;
        g.you.yaw = std::atan2(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z), g.you.pitch = .12f, g.you.alone = false, g.fresh = true;
        std::printf("pizza carrier %zu body %.2f zone %s\n", i, who, g.floor->zones[g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))]].c_str());
        break;
      }
      cmd.consume();
    });
    // Walk into people on purpose, through the real simulation: the same person three times
    // with real separation between, three different people, or leaning on somebody.
    register_command<std::string>(sm, "punch_test", [&](PendingE2ECommand &cmd, std::string kind) {
      g.stop = {};
      auto frame = [&] {
        g.tick(1 / 60.f);
        g.sound(sounds, 1 / 60.f);
        if (!reel) sounds.hush();
        if (reel) g.draw(), reel.add(g.read(), sounds.mixed(1 / 60.f));
      };
      auto find = [&](uint32_t dice, uint8_t place) {
        for (size_t i = 0; i < g.crowd.x.size(); i++) if (g.crowd.dice[i] == dice && g.crowd.place[i] == place) return i;
        return size_t{0};
      };
      std::vector<std::pair<uint32_t, uint8_t>> people;
      for (size_t i = 0; i < g.crowd.x.size() && people.size() < 3; i++) {
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        int near = 0;
        for (size_t j = 0; j < g.crowd.x.size(); j++) near += j != i && std::hypot(g.crowd.x[j] - g.crowd.x[i], g.crowd.z[j] - g.crowd.z[i]) < 3.5f;
        if (!near && g.crowd.who[i] != PHONE && g.floor->wall[c] > 1.2f && !g.floor->steep[c] && g.floor->car[g.floor->zone[c]] < 0 && !g.floor->zones[g.floor->zone[c]].starts_with("up_") && !g.floor->zones[g.floor->zone[c]].starts_with("out_") && !g.crowd.bumps[i])
          if (std::ranges::none_of(people, [&](auto &p) { const size_t j = find(p.first, p.second); return std::hypot(g.crowd.x[j] - g.crowd.x[i], g.crowd.z[j] - g.crowd.z[i]) < 8; })) people.push_back({g.crowd.dice[i], g.crowd.place[i]});
      }
      if (people.size() < 3) return cmd.fail("nowhere open enough to bump anybody");
      auto approach = [&](std::pair<uint32_t, uint8_t> who, bool lean = false) {
        size_t i = find(who.first, who.second);
        g.crowd.pause[i] = 30, g.crowd.vx[i] = g.crowd.vz[i] = 0;
        bool placed = false;
        for (int k = 0; k < 96 && !placed; k++) {
          const float a = static_cast<float>(k % 32) * PI_F / 16, far = 2.4f - static_cast<float>(k / 32) * .5f, px = g.crowd.x[i] - std::sin(a) * far, pz = g.crowd.z[i] - std::cos(a) * far;
          if (g.crowd.walkable(px, pz) && g.crowd.can_reach(i, px, pz) && g.floor->zone[static_cast<size_t>(g.floor->cell(px, pz))] == g.floor->zone[static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]))])
            g.you.x = g.you.last_x = px, g.you.z = g.you.last_z = pz, g.you.yaw = a, placed = true;
        }
        g.you.alone = false, g.you.pitch = .16f, g.you.vx = g.you.vz = 0, g.you.since_hit = 9, g.fresh = true;
        const int hits = g.crowd.bumps[i];
        for (int n = 0; n < 360 && g.crowd.bumps[find(who.first, who.second)] == hits; n++) {
          i = find(who.first, who.second), g.crowd.pause[i] = std::max(g.crowd.pause[i], 2.f);
          g.crowd.player = {g.you.x, g.you.z, g.you.vx, g.you.vz, true};
          g.you.yaw = std::atan2(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z);
          g.you.keys = {1, 0, true, false};
          frame();
        }
        if (lean) for (int n = 0; n < 180; n++) { i = find(who.first, who.second), g.you.yaw = std::atan2(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z), g.you.keys = {1, 0, true, false}, frame(); }
        else for (int n = 0; n < 130; n++) {  // back off and let the separation become real, still looking at them
          i = find(who.first, who.second);
          g.you.yaw = std::atan2(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z);
          const float d = std::hypot(g.crowd.x[i] - g.you.x, g.crowd.z[i] - g.you.z);
          g.you.keys = {d < 1.6f ? -1.f : 0.f, 0, false, false};
          if (g.crowd.swing[i] > 0 && n > 8) g.you.keys = {0, 0, false, false};  // stay in reach for the swing itself
          frame();
        }
      };
      (void)0;
      const int punches = g.you.punches;
      if (kind == "shove" || kind == "follow" || kind == "gives_up" || kind == "no_train") {
        g.crowd.force_temper = kind == "shove" ? 1 : 2;
        approach(people[0]), approach(people[0]), approach(people[0]);
        if (kind == "gives_up") { size_t i=find(people[0].first,people[0].second); g.crowd.anger[i]=.2f; for(int n=0;n<120;n++) frame(); if(g.crowd.anger[find(people[0].first,people[0].second)]>0) return cmd.fail("follower did not give up"); }
        if (kind == "no_train") { g.you.x += 1000; for(int n=0;n<60;n++) frame(); if(g.crowd.anger[find(people[0].first,people[0].second)]>0) return cmd.fail("follower followed across zones"); }
        if (kind == "follow") for(int n=0;n<420;n++) { size_t i=find(people[0].first,people[0].second); g.you.yaw=std::atan2(g.crowd.x[i]-g.you.x,g.crowd.z[i]-g.you.z); g.you.keys={-.55f,0,false,false}; frame(); }
        g.crowd.force_temper=-1;
      } else if (kind.starts_with("same")) { g.crowd.force_temper=0;
        if (kind.size() > 4) { size_t i = find(people[0].first, people[0].second); g.crowd.kind[i] = static_cast<uint8_t>(std::stoi(kind.substr(4)) % 100), g.crowd.luck[i] = std::stoi(kind.substr(4)) >= 100 ? 0.f : g.crowd.luck[i]; }
        approach(people[0]), approach(people[0]), approach(people[0]);
      }
      else if (kind == "different") { for (auto &p : people) approach(p); }
      else if (kind == "lean") approach(people[0], true);
      else return cmd.fail("punch_test same, different or lean");
      g.crowd.force_temper=-1;
      const bool want = kind.starts_with("same") || kind == "shove" || kind == "follow";
      if (kind != "gives_up" && kind != "no_train" && kind != "follow" && (g.you.punches > punches) != want) return cmd.fail(std::format("{} gave {} punches and {} hits", kind, g.you.punches - punches, g.you.hits));
      cmd.consume();
      halt();
    });
    // Put the camera round somebody carrying a coffee, only where it can really see the cup:
    // walkable floor in the same zone, and no wall or body on the line to it.
    register_command<int, float, float>(sm, "coffee_shot", [&](PendingE2ECommand &cmd, int which, float angle, float rest) {
      auto clear = [&](size_t i, float yaw, float at, float &cx, float &cz) {
        cx = g.crowd.x[i] + std::sin(yaw + at) * 1.7f, cz = g.crowd.z[i] + std::cos(yaw + at) * 1.7f;
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        if (!g.crowd.walkable(cx, cz) || g.floor->zone[static_cast<size_t>(g.floor->cell(cx, cz))] != g.floor->zone[c]) return false;
        const float cup_x = g.crowd.x[i] + std::sin(yaw) * .29f, cup_z = g.crowd.z[i] + std::cos(yaw) * .29f;
        for (float k = .1f; k < 1; k += .1f) if (!g.crowd.walkable(cx + (cup_x - cx) * k, cz + (cup_z - cz) * k)) return false;
        for (size_t j = 0; j < g.crowd.x.size(); j++) {
          if (j == i) continue;
          const float dx = cup_x - cx, dz = cup_z - cz, t = std::clamp(((g.crowd.x[j] - cx) * dx + (g.crowd.z[j] - cz) * dz) / (dx * dx + dz * dz), 0.f, 1.f);
          if (std::hypot(g.crowd.x[j] - cx - dx * t, g.crowd.z[j] - cz - dz * t) < .42f) return false;
        }
        return true;
      };
      int seen = -1;
      for (size_t i = 0; i < g.crowd.x.size(); i++) {
        const float who = static_cast<float>(g.view.body(g.crowd.kind[i], Crowd::scramble(g.crowd.dice[i] + 977 * (g.crowd.place[i] + 1u)))) + g.crowd.luck[i] * .99f;
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        if (!CrowdView::carries_coffee(who) || g.floor->car[g.floor->zone[c]] >= 0 || g.floor->wall[c] < 1.2f) continue;
        float yaw = 99, cx = 0, cz = 0, sx = 0, sz = 0;
        for (int k = 0; k < 16 && yaw > 90; k++) {
          const float y = static_cast<float>(k) * PI_F / 8;
          if (clear(i, y, 0, cx, cz) && clear(i, y, 1.57f, sx, sz)) yaw = y;
        }
        if (yaw > 90 || ++seen != which) continue;
        clear(i, yaw, angle, cx, cz);
        g.crowd.who[i] = 0, g.crowd.pause[i] = rest > .5f ? 30.f : 0.f, g.crowd.rest[i] = rest, g.crowd.yaw[i] = g.crowd.last_yaw[i] = yaw, g.crowd.phase[i] = g.crowd.last_phase[i] = .3f;
        g.you.x = g.you.last_x = cx, g.you.z = g.you.last_z = cz;
        g.you.yaw = std::atan2(g.crowd.x[i] - cx, g.crowd.z[i] - cz), g.you.pitch = .12f, g.you.alone = false, g.fresh = true;
        std::printf("coffee carrier %zu body %.2f zone %s, clear line checked\n", i, who, g.floor->zones[g.floor->zone[c]].c_str());
        break;
      }
      if (seen != which) return cmd.fail("no coffee carrier with a clear front and side");
      cmd.consume();
    });
    // Put the camera round somebody carrying a coffee, only where it can really see the cup:
    // walkable floor in the same zone, and no wall or body on the line to it.
    register_command<int, float, float>(sm, "pizza_check", [&](PendingE2ECommand &cmd, int which, float angle, float rest) {
      auto clear = [&](size_t i, float yaw, float at, float &cx, float &cz) {
        cx = g.crowd.x[i] + std::sin(yaw + at) * 1.3f, cz = g.crowd.z[i] + std::cos(yaw + at) * 1.3f;
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        if (!g.crowd.walkable(cx, cz) || g.floor->zone[static_cast<size_t>(g.floor->cell(cx, cz))] != g.floor->zone[c]) return false;
        const float cup_x = g.crowd.x[i] + std::sin(yaw) * .29f, cup_z = g.crowd.z[i] + std::cos(yaw) * .29f;
        for (float k = .1f; k < 1; k += .1f) if (!g.crowd.walkable(cx + (cup_x - cx) * k, cz + (cup_z - cz) * k)) return false;
        for (size_t j = 0; j < g.crowd.x.size(); j++) {
          if (j == i) continue;
          const float dx = cup_x - cx, dz = cup_z - cz, t = std::clamp(((g.crowd.x[j] - cx) * dx + (g.crowd.z[j] - cz) * dz) / (dx * dx + dz * dz), 0.f, 1.f);
          if (std::hypot(g.crowd.x[j] - cx - dx * t, g.crowd.z[j] - cz - dz * t) < .42f) return false;
        }
        return true;
      };
      int seen = -1;
      for (size_t i = 0; i < g.crowd.x.size(); i++) {
        const float who = static_cast<float>(g.view.body(g.crowd.kind[i], Crowd::scramble(g.crowd.dice[i] + 977 * (g.crowd.place[i] + 1u)))) + g.crowd.luck[i] * .99f;
        const size_t c = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i]));
        if (!CrowdView::carries_pizza(who) || g.floor->car[g.floor->zone[c]] >= 0 || g.floor->wall[c] < 1.2f || g.floor->steep[c]) continue;
        float yaw = 99, cx = 0, cz = 0, sx = 0, sz = 0;
        for (int k = 0; k < 16 && yaw > 90; k++) {
          const float y = static_cast<float>(k) * PI_F / 8;
          if (clear(i, y, 0, cx, cz) && clear(i, y, 1.57f, sx, sz)) yaw = y;
        }
        if (yaw > 90 || ++seen != which) continue;
        clear(i, yaw, angle, cx, cz);
        g.crowd.who[i] = 0, g.crowd.pause[i] = rest > .5f ? 30.f : 0.f, g.crowd.rest[i] = rest, g.crowd.yaw[i] = g.crowd.last_yaw[i] = yaw, g.crowd.phase[i] = g.crowd.last_phase[i] = .3f;
        g.you.x = g.you.last_x = cx, g.you.z = g.you.last_z = cz;
        g.you.yaw = std::atan2(g.crowd.x[i] - cx, g.crowd.z[i] - cz), g.you.pitch = .12f, g.you.alone = false, g.fresh = true;
        std::printf("pizza carrier %zu body %.2f zone %s, clear line checked\n", i, who, g.floor->zones[g.floor->zone[c]].c_str());
        break;
      }
      if (seen != which) return cmd.fail("no pizza carrier with a clear front and side");
      cmd.consume();
    });
    terminal_commands::register_terminal_commands(sm, g.terminal.console, [&g] { return g.terminal.open; });
    register_command<std::string>(sm, "expect_feedback", [&](PendingE2ECommand &cmd, std::string has) {
      std::ifstream f(g.feedback.kept);
      const std::string all{std::istreambuf_iterator<char>(f), {}};
      cmd.expect(all.find(has) != std::string::npos, std::format("{} does not say {}: {}", g.feedback.kept, has, all));
    });
    register_command(sm, "expect_feedback_run", [&](PendingE2ECommand &cmd) {  // played back, it is where you were
      Run again = g.opening;
      const Tape t = Tape::load(std::filesystem::path(g.feedback.kept).replace_extension(".run"));
      while (again.beat < t.steps.size()) t.press(again.you, again.beat), again.step(g.cores);
      cmd.expect(!t.steps.empty() && again.beat == g.beat && again.you.x == g.you.x && again.you.z == g.you.z && again.crowd.x == g.crowd.x, "the run it kept does not lead here");
    });
    register_command(sm, "type_its_seed", [&](PendingE2ECommand &cmd) { test_input::push_text(g.options.seed.name), cmd.consume(); });
    register_command(sm, "main_menu", [&](PendingE2ECommand &cmd) { if (!g.menu.open) g.menu.show(g, g.trip.clock > -Trip::RIDE + .01f); cmd.consume(); });
    register_command(sm, "expect_saved_settings", [&](PendingE2ECommand &cmd) {
      // A 0 somebody saved before an idea became part of the game is ignored, and moving that idea in the
      // terminal is never written down. A real choice beside it is kept both ways.
      Setting *part = Setting::find("bags_at_feet"), *choice = Setting::find("colorblind");
      if (!part || !part->part || !choice) return cmd.fail("bags_at_feet is not part of the game, or colorblind is not here");
      const float part_was = *part, choice_was = *choice;
      const std::filesystem::path file = paths::support() / "settings_test.txt";
      { std::ofstream f(file); f << "bags_at_feet 0\ncolorblind 1\n"; }
      part->set(1), choice->set(0), Setting::load(file);
      const bool loaded = *part == 1 && *choice == 1;
      part->set(0), Setting::save(file);  // the way the terminal does it: set, then save everything
      std::ifstream f(file);
      const std::string kept{std::istreambuf_iterator<char>(f), {}};
      const bool session_only = *part == 0 && !kept.contains("bags_at_feet") && kept.contains("colorblind");
      part->set(part_was), choice->set(choice_was);
      std::error_code failed;
      std::filesystem::remove(file, failed);
      cmd.expect(loaded && session_only, std::format("a saved 0 for part of the game counted, or a choice was lost: {}", kept));
    });
    register_command<int>(sm, "walking_rules", [&](PendingE2ECommand &cmd, int rules) { g.walked(static_cast<uint32_t>(rules)), g.opening.walked(static_cast<uint32_t>(rules)), cmd.consume(); });
    register_command<std::string, float>(sm, "setting", [&](PendingE2ECommand &cmd, std::string name, float v) {
      Setting *s = Setting::find(name);
      if (!s) return cmd.fail(std::format("nothing is called {}", name));
      s->set(v), cmd.consume();
    });
    register_command(sm, "expect_volumes", [&](PendingE2ECommand &cmd) {
      // The same trip, mixed again at each setting of the four sliders. Nothing is drawn: the
      // station walks exactly as it does on film, and Sounds mixes the same samples a film gets.
      Setting *sliders[4] = {Setting::find("volume"), Setting::find("crowd_volume"), Setting::find("train_volume"), Setting::find("your_volume")};
      if (std::ranges::contains(sliders, nullptr)) return cmd.fail("a sound slider is missing");
      const bool solve = g.options.solve;
      g.options.solve = false;  // nobody needs the perfect run to listen to this one
      auto render = [&](std::array<float, 4> at, float seconds, bool in_menu = false, float your_after = -1) {
        for (int i = 0; i < 4; i++) sliders[i]->set(at[static_cast<size_t>(i)]);
        g.options.seed = Seed("48"), g.options.room.clear(), g.options.people = 300, g.menu.open = false, g.menu.held.reset(), g.menu.riding.reset();
        g.people(300), g.you.alone = true, g.stop = nullptr;
        if (in_menu) g.menu.show(g, false), g.menu.page = menu::Menu::SoundPage, g.menu.rebuild(g);
        Sounds heard(true);
        std::vector<float> out;
        const float step = 1 / 30.f;
        for (int i = 0; i < static_cast<int>(seconds / step); i++) {
          if (in_menu && i == 15) g.menu.noises.push_back({menu::Noise::Turn, 0});
          if (your_after >= 0 && i == 30) sliders[3]->set(your_after);
          g.tick(step), g.sound(heard, step);
          const std::vector<float> mixed = heard.mixed(step);
          out.insert(out.end(), mixed.begin(), mixed.end());
        }
        return out;
      };
      auto rms = [](const std::vector<float> &x) {
        double sum = 0;
        for (float v : x) sum += static_cast<double>(v) * v;
        return std::sqrt(sum / static_cast<double>(std::max<size_t>(1, x.size())));
      };
      auto apart = [&](const std::vector<float> &a, const std::vector<float> &b) {
        std::vector<float> out(a.size());
        for (size_t i = 0; i < a.size(); i++) out[i] = a[i] - b[i];
        return out;
      };
      auto loud = [](double x) { return x > 0 ? 20 * std::log10(x) : -999.0; };
      struct Take { const char *name; std::array<float, 4> at; std::vector<float> heard; };
      std::vector<Take> takes{{"everything", {1, 1, 1, 1}, {}}, {"volume 0", {0, 1, 1, 1}, {}}, {"volume half", {.5f, 1, 1, 1}, {}},
                              {"crowd 0", {1, 0, 1, 1}, {}}, {"trains 0", {1, 1, 0, 1}, {}}, {"you 0", {1, 1, 1, 0}, {}},
                              {"crowd alone", {1, 1, 0, 0}, {}}, {"trains alone", {1, 0, 1, 0}, {}}, {"you alone", {1, 0, 0, 1}, {}},
                              {"station alone", {1, 0, 0, 0}, {}}, {"crowd half", {1, .5f, 0, 0}, {}}, {"trains half", {1, 0, .5f, 0}, {}},
                              {"you half", {1, 0, 0, .5f}, {}}};
      for (Take &t : takes) {
        t.heard = render(t.at, 32);
        std::printf("volume: %-14s %7.1f dB  peak %.3f\n", t.name, loud(rms(t.heard)), static_cast<double>(*std::ranges::max_element(t.heard, {}, [](float v) { return std::fabs(v); })));
      }
      const auto &full = takes[0].heard;
      const auto &station = takes[9].heard;
      std::string wrong;
      auto check = [&](bool ok, const std::string &what) { if (!ok) wrong += (wrong.empty() ? "" : "; ") + what; };
      // The limits come from this same trip. A sound that leaks past its slider lifts the take
      // it should have left almost empty well over them, the way the old sliders did: the
      // station alone used to be only a decibel under everything.
      check(loud(rms(full)) > -23 && loud(rms(full)) < -19, std::format("the whole trip is {:.1f} dB", loud(rms(full))));
      check(rms(takes[1].heard) == 0, "Everything at 0 is not digital silence");
      check(std::fabs(rms(takes[2].heard) / rms(full) - .5) < .01, "Everything halfway is not half");
      const double alone[4][2] = {{-27, -23}, {-25, -21.5}, {-27.5, -23.5}, {-29, -24.5}};  // crowd, trains, you, then the station itself
      for (int i = 0; i < 4; i++) {
        const double db = loud(rms(takes[6 + static_cast<size_t>(i)].heard));
        check(db > alone[i][0] && db < alone[i][1], std::format("{} is {:.1f} dB, outside {} to {}", takes[6 + static_cast<size_t>(i)].name, db, alone[i][0], alone[i][1]));
      }
      for (int i = 0; i < 3; i++) {
        const auto own = apart(takes[6 + static_cast<size_t>(i)].heard, station);
        const auto removed = apart(full, takes[3 + static_cast<size_t>(i)].heard);
        const auto half = apart(takes[10 + static_cast<size_t>(i)].heard, station);
        std::printf("volume: part %d own %7.1f dB removed %7.1f dB error %7.1f dB half/own %.3f\n", i, loud(rms(own)), loud(rms(removed)), loud(rms(apart(own, removed))), rms(half) / std::max(1e-12, rms(own)));
        check(loud(rms(takes[3 + static_cast<size_t>(i)].heard)) < loud(rms(full)) - .25, std::format("{} barely moves the trip", takes[3 + static_cast<size_t>(i)].name));
        check(rms(own) > .015, std::format("part {} is not really there to take away", i));
        // What one slider takes away from the whole trip is what that part sounds like on its
        // own. A few sounds pick a different recording on a later trip, so this is not exact.
        check(rms(apart(own, removed)) < .35 * rms(own), std::format("part {} does not come out of the whole trip", i));
        check(std::fabs(rms(half) / rms(own) - .5) < .08, std::format("part {} halfway is not about half", i));
      }
      const std::vector<float> menu_silent = render({0, 1, 1, 1}, 4, true);
      const std::vector<float> menu_full = render({1, 1, 1, 1}, 4, true);
      const std::vector<float> menu_crowd0 = render({1, 0, 1, 1}, 4, true);
      const std::vector<float> menu_trains0 = render({1, 1, 0, 1}, 4, true);
      const std::vector<float> menu_still = render({1, 0, 0, 0}, 4, true);
      const std::vector<float> menu_step = render({1, 0, 0, 0}, 4, true, 1);
      std::printf("volume: menu silent %7.1f full %7.1f crowd0 %7.1f trains0 %7.1f still %7.1f step apart %7.1f dB\n", loud(rms(menu_silent)), loud(rms(menu_full)), loud(rms(menu_crowd0)), loud(rms(menu_trains0)), loud(rms(menu_still)), loud(rms(apart(menu_step, menu_still))));
      check(rms(menu_silent) == 0, "Everything at 0 is not silence in the menu");
      check(loud(rms(menu_full)) > -30 && loud(rms(menu_crowd0)) < loud(rms(menu_full)) && loud(rms(menu_trains0)) < loud(rms(menu_full)) - 6,
            "the station behind the menu does not answer to Crowd and Trains");
      check(loud(rms(apart(menu_step, menu_still))) > -55, "moving You on the Sound page plays no step");
      for (Setting *one : sliders) one->set(1);
      g.options.solve = solve, g.options.people = 0, g.menu.open = false, halt();
      if (!wrong.empty()) return cmd.fail(wrong);  // mixing it all again next frame would not change a sample
      cmd.consume();
    });
    // Waits for another letter to the same place as yours, then steps through its open doors.
    register_command(sm, "board_other_line", [&, run_until](PendingE2ECommand &cmd) {
      const auto open = [&g]() -> int {
        const Service &mine = g.floor->trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
        for (size_t t = 0; t < g.floor->trains.size(); t++)
          if (const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock); v && static_cast<int>(t) != g.trip.came && g.trip.clock > v->due + 2 && g.trip.clock < v->leaves - 3)
            if (const Service &s = g.floor->trains[t].services[static_cast<size_t>(v->service)]; s.letter != mine.letter && s.toward == mine.toward && s.bound == mine.bound) return static_cast<int>(t);
        return -1;
      };
      if (g.trip.boards < 0) return cmd.fail("this trip has no train to board");
      if (g.trip.on == g.trip.came && g.trip.state == Trip::WALKING) {  // off the first train, or the trip ends before the other one comes
        const Service &mine = g.floor->trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
        for (size_t t = 0; t < g.floor->trains.size(); t++)
          if (const Berth &b = g.floor->trains[t]; std::ranges::any_of(b.services, [&](const Service &s) { return s.letter != mine.letter && s.toward == mine.toward && s.bound == mine.bound; })) {
            const Spot d = b.doors[b.doors.size() / 2];
            g.you.x = g.you.last_x = d.x + b.out(d).x * 1.6f, g.you.z = g.you.last_z = d.z + b.out(d).z * 1.6f, g.you.vx = g.you.vz = 0;
            break;
          }
      }
      run_until(cmd, [open] { return open() >= 0; }, "no other line to the same place came", [open] { return open() >= 0; });
      if (!cmd.is_consumed()) return;
      if (const int t = open(); t >= 0) {
        const Berth &b = g.floor->trains[static_cast<size_t>(t)];
        const Spot d = b.doors[b.doors.size() / 2];
        g.you.x = g.you.last_x = d.x - b.out(d).x * .95f, g.you.z = g.you.last_z = d.z - b.out(d).z * .95f, g.you.vx = g.you.vz = 0;
      }
    });
    register_command(sm, "expect_made", [&](PendingE2ECommand &cmd) { cmd.expect(g.trip.state == Trip::MADE_IT, std::format("the trip was not made: it ended as {}", static_cast<int>(g.trip.state))); });
    register_command(sm, "expect_lost", [&](PendingE2ECommand &cmd) { cmd.expect(g.trip.state == Trip::WRONG_TRAIN && g.trip.on != g.trip.came, "getting on the other line was not the wrong train"); });
    register_command(sm, "expect_any_train", [&](PendingE2ECommand &cmd) {
      // The rule itself, against the cases next to it: with the modifier the other line to
      // the same place counts, without it nothing extra does, and a track whose other letter
      // goes somewhere else never joins.
      bool ok = true;
      for (const char *seed : {"6", "48", "1", "4", "5"}) {
        Trip t; t.any_train = true; t.plan(*g.floor, Seed(seed).number());
        Trip plain; plain.plan(*g.floor, Seed(seed).number());
        ok &= plain.also_counts.empty();
        if (t.boards >= 0) {
          const Service &mine = g.floor->trains[static_cast<size_t>(t.boards)].services[static_cast<size_t>(t.want)];
          for (const auto &[tr, q] : t.also_counts) ok &= g.floor->trains[static_cast<size_t>(tr)].services[static_cast<size_t>(q)].toward == mine.toward;
          ok &= std::ranges::contains(t.also_counts, std::pair(t.boards, t.want));
        }
      }
      cmd.expect(ok, "any train there counts a train that doesn't go there, or counts one without the modifier");
    });
    register_command(sm, "expect_modifier_pairs", [&](PendingE2ECommand &cmd) {
      using namespace menu;
      const auto every = all_modifiers();
      bool ok = every.size() == 12;
      for (size_t a = 0; a < every.size(); a++) for (size_t b = 0; b < every.size(); b++) if (a != b) {
        for (const Modifier &m : every) modifier_set(m, false);
        modifier_toggle(every, a), modifier_toggle(every, b);
        ok &= modifier_on(every[b]) && modifier_on(every[a]) == !modifiers_clash(every[a], every[b]);
      }
      for (const Modifier &m : every) modifier_set(m, false);
      Setting::find("noon")->set(1), Setting::find("rain_at_night")->set(1);
      reconcile_modifiers();
      ok &= *Setting::find("noon") > 0 && *Setting::find("rain_at_night") == 0;
      for (const Modifier &m : every) modifier_set(m, false);
      cmd.expect(ok, "a modifier pair doesn't follow the one clash rule");
    });
    register_command(sm, "every_setting_once", [&](PendingE2ECommand &cmd) {
      // The settings a player wants are each on one menu page, and the station's switches are on none of them.
      using namespace menu;
      Menu &m = g.menu;
      const Menu::Page was_page = m.page;
      const int was_at = m.at;
      std::map<std::string, int> seen;
      size_t first = 0;
      for (Menu::Page page : {Menu::Settings, Menu::SoundPage, Menu::CameraPage, Menu::GhostsPage, Menu::Accessibility}) {
        m.page = page, m.rebuild(g);
        if (page == Menu::Settings) first = m.choices.size();
        for (const Choice &c : m.choices)
          if (c.kind == Choice::SettingRow) seen[Setting::all()[static_cast<size_t>(c.index)]->name]++;
      }
      std::string wrong;
      for (const char *name : {"volume", "crowd_volume", "train_volume", "your_volume", "look_speed", "steps_in_camera", "best_ghost", "friends_ghost", "sound_captions", "colorblind", "keys_on_screen", "first_run_keys", "flickering_lights", "car_sway", "breath_line", "moving_smear"})
        if (seen[name] != 1) wrong += std::format(" {} x{}", name, seen[name]);
      if (seen.size() != 16) wrong += std::format(" ({} setting rows in all)", seen.size());
      m.page = was_page, m.rebuild(g), m.at = std::min(was_at, static_cast<int>(m.choices.size()) - 1);
      m.pos = m.ring = m.ring_to = static_cast<float>(m.at);
      cmd.expect(wrong.empty() && first <= 10 && volume_setting.usual == .5f && look_speed_setting.usual == 1 && steps_in_camera_setting.usual == 1,
                 std::format("the player's settings are not exactly once:{}, and the first page has {} rows", wrong, first));
    });
    register_command<std::string, float>(sm, "best_time", [&](PendingE2ECommand &cmd, std::string seed, float seconds) { if (!std::isfinite(seconds) || seconds <= 0 || seconds > 3600) return cmd.fail("best_time needs a real time"); Tape t; t.time = seconds, t.steps.assign(static_cast<size_t>(seconds * 120), {}), t.save(modes::shelf(modes::picked(), Seed(seed).name)), cmd.consume(); });
    register_command<int, float>(sm, "daily_result", [&](PendingE2ECommand &cmd, int ago, float seconds) { if (ago < 0 || ago > 3660 || !std::isfinite(seconds) || seconds <= 0 || seconds > 3600) return cmd.fail("daily_result needs a real day and time"); daily::Result r; r.ended = daily::Result::MADE, r.time = seconds, r.medal = 3, r.bumps = 2, r.squares = "GGYGR", r.tries = 1, daily::book().erase(daily::today()), daily::book()[daily::today() - ago] = r, daily::save(), cmd.consume(); });
    register_command<int>(sm, "daily_clock", [&](PendingE2ECommand &cmd, int seconds) { daily::forced_clock() = daily::midnight(daily::today() + 1) - seconds, cmd.consume(); });
    register_command<std::string>(sm, "show_words", [&](PendingE2ECommand &cmd, std::string how) { g.options.words = how != "off", cmd.consume(); });
    register_command<int, int, int>(sm, "on_day", [&](PendingE2ECommand &cmd, int year, int month, int day) {
      using namespace std::chrono;
      const year_month_day at{std::chrono::year{year} / month / day};
      if (!at.ok()) return cmd.fail("on_day needs a real date");
      daily::forced_clock() = daily::midnight(daily::Date{sys_days{at}}) + 19 * 3600 + 15 * 60, cmd.consume();
    });
    sm.register_update_system(std::make_unique<HandleExpectScreenshotCommand>([&](const std::string &path) {
      Idea::each(&More::settle, g);  // no board lands halfway through a picture: the route map and the medal board race each other otherwise
      for (int i = 0; i < 2; i++) g.fresh = true, g.draw();  // twice from a standstill, so that nothing of the frames before is in it
      std::vector<uint8_t> px = g.read();
      const raylib::Image now{px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8};
      std::filesystem::create_directories("tests/screenshots");
      return raylib::ExportImage(now, ("tests/screenshots/" + std::filesystem::path(path).filename().string()).c_str()) && raylib::ExportImage(now, path.c_str());
    }, screenshot_baseline_options(parse_e2e_args(argc, argv).update_baselines, "tests/baselines")));
    register_command<int>(sm, "expect_cameras", [&](PendingE2ECommand &cmd, int least) { std::printf("cameras: %d cuts on a body, %d blind domes rejected\n", replay_cameras::cameras.settled, replay_cameras::cameras.rejected), cmd.expect(replay_cameras::cameras.settled >= least, std::format("only {} camera cuts settled on a body, {} domes rejected, visible {}", replay_cameras::cameras.settled, replay_cameras::cameras.rejected, replay_cameras::cameras.visible)); });
    register_command<std::string>(sm, "mode", [&](PendingE2ECommand &cmd, std::string id) {
      const modes::Mode *m = modes::by_id(id);
      if (!m) return cmd.fail(std::format("there is no mode called {}", id));
      modes::pick(*m), cmd.consume();
    });
    register_command<std::string>(sm, "modifier", [&](PendingE2ECommand &cmd, std::string id) { const modes::Mode *m = modes::by_id(id); if (!m) return cmd.fail(id); modes::toggle(*m), cmd.consume(); });
    register_command<int>(sm, "expect_stop", [&](PendingE2ECommand &cmd, int n) { cmd.expect(g.mode_state.leg + 1 == n, std::format("stop {}, not {}", g.mode_state.leg + 1, n)); });
    register_command<float>(sm, "expect_pace_under", [&](PendingE2ECommand &cmd, float top) {
      if (g.crowd.pace.empty()) return cmd.fail("there is nobody in the station whose pace this could check");
      const float fastest = *std::ranges::max_element(g.crowd.pace);
      cmd.expect(fastest <= top, std::format("somebody walks at {:.2f} metres a second", fastest));
    });
    for (bool there : {true, false})
      register_command<std::string, std::string>(sm, there ? "expect_record" : "expect_no_record", [&, there](PendingE2ECommand &cmd, std::string id, std::string seed) {
        const modes::Mode *m = modes::by_id(id);
        if (!m) return cmd.fail(std::format("there is no mode called {}", id));
        cmd.expect(std::filesystem::exists(modes::shelf(*m, Seed(seed).name)) == there, std::format("{} record for {} in {}", there ? "no" : "a", seed, id));
      });

    register_command<std::string>(sm, "expect_perfect_plays_back", [&](PendingE2ECommand &cmd, std::string how) {
      // The promise and the playback, compared at every fixed step. The expected run is the
      // one the search steps, from opening, and the other one goes through watch() and the
      // whole game tick, the way V does it in a window. A modifier the search never saw
      // shows up here as a place that is not the promised place, long before the time is.
      g.learn(true);
      if (g.mode().chains) return cmd.expect(g.perfect.moves.empty() && g.trip.perfect == 0, "a chain was promised a perfect run");
      if (how == "if_found" && g.perfect.moves.empty()) return cmd.expect(g.trip.perfect == 0, "a time was promised without a run");  // a trip nobody picked can be one the search gives up on
      if (g.perfect.moves.empty()) return cmd.fail(std::format("no perfect run for {} in {}", g.options.seed.name, g.mode().id));
      struct At { unsigned beat; float x, z, clock; };
      std::vector<At> promised;
      Run q = g.opening;
      q.you.alone = true, q.you.moves = g.perfect.moves;
      while (q.trip.clock < 400 && q.trip.state < Trip::MADE_IT) q.step(g.cores), promised.push_back({q.beat, q.you.x, q.you.z, q.trip.clock});
      g.watch();
      if (!g.watching) return cmd.fail("V would not play the perfect run");
      g.stop = nullptr;
      std::string first;
      for (const At &at : promised) {
        g.tick(Player::STEP);
        if (first.empty() && (g.beat != at.beat || g.you.x != at.x || g.you.z != at.z || g.trip.clock != at.clock))
          first = std::format("first different at step {} ({:.2f}s): promised {:.5f}, {:.5f}, played {:.5f}, {:.5f}", at.beat, at.clock, at.x, at.z, g.you.x, g.you.z);
      }
      while (g.trip.clock < 400 && g.trip.state < Trip::MADE_IT) g.tick(Player::STEP);  // and where it really ends up, if it wasn't there
      halt();
      std::printf("perfect %s %s %s: promised %.3fs, V played %.3fs (%s), %zu steps, crowd %d, stop %.0f, wall %.0f%s\n", g.options.seed.name.c_str(), g.station->name.c_str(), g.mode().id.c_str(), g.perfect.time, g.trip.time, g.trip.state == Trip::MADE_IT ? "made it" : "did not make it", promised.size(), g.crowd.count(), g.modifiers.stop_until, g.modifiers.wall_until, first.empty() ? "" : ("; " + first).c_str());
      if (first.empty() && g.trip.state == Trip::MADE_IT && g.trip.time == g.perfect.time && q.trip.time == g.perfect.time) cmd.consume();
      else cmd.fail(std::format("{} was promised {:.3f}s and V played {:.3f}s. {}", g.options.seed.name, g.perfect.time, g.trip.time, first));  // fail, not expect: playing it again would only promise the same thing
    });
    register_command<std::string>(sm, "steam_name", [&](PendingE2ECommand &cmd, std::string name) {
      if (steam_configs().empty()) return cmd.fail("there is no Steam config folder on this system");
      const std::filesystem::path config = steam_configs().front();
      std::filesystem::create_directories(config);
      std::ofstream(config / "loginusers.vdf") << "\"users\" { \"76561198000000000\" { \"PersonaName\" \"" << name << "\" \"MostRecent\" \"1\" } }";
      your_name() = read_your_name();
      cmd.consume();
    });
    register_command(sm, "new_player", [&](PendingE2ECommand &cmd) { std::error_code failed; std::filesystem::remove(Tape::shelf("any").parent_path().parent_path() / "first_trip.txt", failed), g.menu.newcomer = true, cmd.consume(); });  // Play is for somebody who has never played
    register_command<std::string>(sm, "never_finished", [&](PendingE2ECommand &cmd, std::string seed) {
      std::error_code failed;
      for (const modes::Mode *m : modes::all()) std::filesystem::remove(modes::shelf(*m, Seed(seed).name), failed), std::filesystem::remove(modes::shelf(*m, Seed(seed).name).replace_extension(".history"), failed), finished_seeds().erase(m->id + ":" + Seed(seed).name);
      std::filesystem::remove_all(friends_ghost::folder() / Seed(seed).name, failed);
      cmd.consume();
    });
    register_command<float>(sm, "ghost_strength", [&](PendingE2ECommand &cmd, float n) { if (!std::isfinite(n) || n < 0 || n > 4) return cmd.fail("ghost_strength needs a number from 0 to 4"); ghosts::strength = n, cmd.consume(); });
    register_command<int>(sm, "runs_here", [&](PendingE2ECommand &cmd, int want) {
      // The computer's run in other styles, with hesitations and a late start, as real files in
      // this test's folder. Nobody invented is in the game itself.
      struct Variant { const char *name; int style; float delay, pause_at, pause_for; };
      int made = 0;
      const std::vector<Variant> every{{"Mara", 1, 0, -9, 0}, {"June", 2, .5f, 6.0f, 3.0f}, {"Sol", 1, 1.0f, 8.0f, 18.0f}, {"Dev", 2, 0, -9, 0}, {"Theo", 0, 0, 3.0f, 1.2f}, {"Priya", 0, 0, 4.0f, 4.5f}, {"Ana", 5, 0, 5.0f, 2.0f}, {"Ben", 4, 0, -9, 0}};
      for (Variant v : std::vector<Variant>(every.begin(), every.begin() + std::clamp(want, 0, static_cast<int>(every.size())))) {
        Run run = g.opening;
        run.you.alone = true, run.you.moves = {static_cast<uint8_t>(v.style)};
        Tape tape;
        while (run.trip.state < Trip::MADE_IT && run.trip.clock < 400) {
          const float t = run.trip.lasted();
          const bool holding = run.trip.state == Trip::WALKING && (t < v.delay || (t >= v.pause_at && t < v.pause_at + v.pause_for));
          run.you.alone = !holding;
          if (holding) run.you.keys = {};
          run.step(g.cores), tape.write(run.you), tape.note(run);
        }
        if (run.trip.state != Trip::MADE_IT || tape.went.size() < 30) continue;
        tape.time = run.trip.time, tape.seed = g.options.seed.name, tape.name = v.name, tape.mode = g.mode().id;
        tape.save(friends_ghost::folder() / g.options.seed.name / (std::string(v.name) + ".run")), made++;
      }
      friends_ghost::look(g);
      cmd.expect(made == want, std::format("only {} runs could be made here", made));
    });
    register_command<int>(sm, "set_benchmark_fps", [&](PendingE2ECommand &cmd, int most) {
      if (most) return cmd.fail("without a window there is no limit to set, only 0");
      every_frame = true, perf_commands::builtin_profile::reset(), perf_commands::builtin_profile::enable(), cmd.consume();
    });
    perf_commands::register_perf_commands(sm);
    register_command<std::string>(sm, "keep", [&](PendingE2ECommand &cmd, std::string name) { notes.insert_or_assign(name, Snapshot(g)), cmd.consume(); });
    register_command<std::string>(sm, "remember", [&](PendingE2ECommand &cmd, std::string name) {
      const Snapshot &now = notes.insert_or_assign(name, Snapshot(g)).first->second;
      if (folder.empty()) return cmd.consume();
      if (!g.options.check) return now.save(folder / name), cmd.consume();
      const Snapshot then(folder / name);
      cmd.expect(now == then, "an earlier game with the same seed and keys was not like this one: " + now.against(then));
    });
    register_command<std::string>(sm, "expect_same", [&, note](PendingE2ECommand &cmd, std::string name) {
      if (const Snapshot *then = note(cmd, name)) cmd.expect(Snapshot(g) == *then, Snapshot(g).against(*then));
    });
    register_command<std::string>(sm, "expect_other", [&, note](PendingE2ECommand &cmd, std::string name) {
      if (const Snapshot *then = note(cmd, name)) cmd.expect(Snapshot(g) != *then, "nothing is different");
    });
    register_command<std::string, float>(sm, "expect_people", [&, note](PendingE2ECommand &cmd, std::string name, float least) {
      if (const Snapshot *then = note(cmd, name)) {
        const auto s = Snapshot(g).with(*then, 0);
        cmd.expect(s.of > 0 && static_cast<float>(s.both) >= least / 100 * static_cast<float>(s.of), s.of ? std::format("only {} of {} people are the same ones", s.both, s.of) : "there is nobody in the station to compare");
      }
    });
    register_command<std::string, float>(sm, "expect_in_place", [&, note](PendingE2ECommand &cmd, std::string name, float least) {
      if (const Snapshot *then = note(cmd, name)) {
        const auto s = Snapshot(g).with(*then, 1);
        cmd.expect(s.of > 0 && static_cast<float>(s.close_by) >= least / 100 * static_cast<float>(s.of), s.of ? std::format("only {} of {} people are where they were", s.close_by, s.of) : "there is nobody in the station to compare");
      }
    });
  }, "output/e2e");
  if (!app) return 1;
  app->runner.set_reset_callback(afresh);
  afresh();
  for (unsigned frame = 0; !app->finished(); frame++) {
    app->tick(dt), EntityHelper::cleanup();
    const auto began = Clock::now();
    { AFTERHOURS_PROFILE_ZONE("everybody walks"); use_keys(g, dt), g.tick(dt); }
    { AFTERHOURS_PROFILE_ZONE("sounds"); g.sound(sounds, dt); }
    if (!reel) sounds.hush();
    if (!filming.empty()) reel = Reel(std::filesystem::path(screenshot_path(app->args, std::exchange(filming, ""), app->default_screenshot_dir)).replace_extension(".mp4").string(), g.film.out.w, g.film.out.h, static_cast<int>(std::lround(1 / dt)));
    if (running && frame % 8 && !reel && !every_frame) continue;
    VisibleTextRegistry::instance().clear();
    g.draw();
    if (every_frame) {  // the way a window does it: the graphics card is busy with the last picture while this one is being thought up
      flying.push_back(glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0));
      if (flying.size() > 2) glClientWaitSync(flying.front(), GL_SYNC_FLUSH_COMMANDS_BIT, 1000000000), glDeleteSync(flying.front()), flying.erase(flying.begin());
      profiling::default_collector().end_frame(since(began));
    }
    if (reel) reel.add(g.read(), sounds.mixed(dt));
    if (app->pending_screenshot.empty()) continue;
    const std::string path = screenshot_path(app->args, std::exchange(app->pending_screenshot, ""), app->default_screenshot_dir);
    std::filesystem::create_directories(std::filesystem::path(path).parent_path());
    auto px = g.read();
    raylib::ExportImage({px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, path.c_str());
  }
  return app->finish();
}

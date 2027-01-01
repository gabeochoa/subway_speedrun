// Subway Speedrun. Walk with W A S D and the mouse, hold shift to hurry, space to tap in at a turnstile.
//   / type a command   R start again   N new trip   T type a seed   V watch the tool-assisted run   B watch the best human run   P let it walk by itself   [ ] fewer or more people   C camera effects   H one giant hall   Esc the main menu
//   --room union_sq|times_sq|fulton_st|hall  --people N  --seed N  --size W H  --mute     without a room, the seed says which station
//   --bench                      how long a frame takes as the crowd grows
//   --shot out.png --at 5        one picture
//   --keys FILE                  a saved run plays instead of you
//   --cores N                    how many of them the crowd may use
//   --set name=value             any of the settings. An idea in src/more has one with its own name, and 0 turns it off
//   --menu NAME                  start in the main menu, wearing the look in src/menus/NAME.h. Without it a window starts there, and a test, a picture or a seed goes straight into the trip
//   --test-script FILE           plays from a script, see e2e.h. With --headless there is no window
//   --record out.mp4 --seconds 12  a film of it, with the sound. Seconds before it starts: --lead 8
//   --clip share                  this copy is filming a run in that look, upright, with the game and your name on it
//   --no-perfect                 do not work out the perfect run, which takes a few cores for a while
//   --stand "hall 10 5 90 0 ..."    pictures from these places, or a film that glides from one to the next
//   --frames N                   open the window, save window.png after N frames and quit
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#define AFTER_HOURS_ENABLE_E2E_TESTING
#ifndef _WIN32
#include <pwd.h>
#include <unistd.h>
#endif
#define AFTERHOURS_ENABLE_PROFILING 1
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "src/plugins/e2e_testing/app.h"
#include "src/plugins/profiling.h"

#include "crowd.h"
#include "crowd_view.h"
#include "clocks.h"
#include "feedback.h"
#include "demo.h"
#include "footage.h"
#include "hud.h"
#include "carried.h"
#include "more.h"
#include "perfect.h"
#include "reel.h"
#include "seed.h"
#include "sitters.h"
#include "sound.h"
#include "sprites.h"
#include "station.h"
#include "tape.h"
#include "terminal.h"
#include "menu.h"

#include <charconv>
#include <chrono>
#include <functional>
#include <future>
#include <optional>

using namespace afterhours;
using Clock = std::chrono::steady_clock;

static double since(Clock::time_point t) { return std::chrono::duration<double, std::milli>(Clock::now() - t).count(); }

struct Options {
  std::string room, record, shot, keys, clip;  // clip: which look this copy of the game is filming, if it is
  int frames = 0, people = 0, width = 1920, height = 1080, fps = 60, samples = 4;
  Seed seed;
  int cores = static_cast<int>(std::thread::hardware_concurrency()) - 2;
  float seconds = 12, lead = 0, at = 4, scale = 1.25f;
  std::vector<std::string> set;    // settings, as name=value
  std::string stand;               // stills from these places instead: zone x d yaw pitch, over and over
  float survey = 0;                // say where a person can stand, every so many metres, for tools/visual_baseline.py
  std::string menu;                // the look --menu asked for
  bool seed_asked = false;
  bool first_trip = false;  // seed 6 with 90 seconds, for somebody who has never played
  bool scripted = false;           // a test is playing
  std::string notes;               // where it writes down what it saw, or checks that it sees the same again
  bool check = false;
  bool loading_times = false, ride = false, no_ride = false;  // a window, where the train comes first and the station loads behind it
  bool bench = false, clean = false, words = true, mute = false, perfect = false, best = false, solve = true;
};

[[noreturn]] static void bad_option(const std::string &what) {
  std::fprintf(stderr, "%s\n", what.c_str());
  std::exit(2);
}
template <typename T> static T number_option(const std::string &option, const std::string &value, T low, T high) {
  T out{};
  bool whole = false;
  if constexpr (std::is_integral_v<T>) {
    const auto [end, failed] = std::from_chars(value.data(), value.data() + value.size(), out);
    whole = failed == std::errc{} && end == value.data() + value.size();
  } else {
    char *end = nullptr;
    errno = 0, out = std::strtof(value.c_str(), &end);
    whole = errno == 0 && end == value.data() + value.size() && std::isfinite(out);
  }
  if (value.empty() || !whole || !(out >= low && out <= high)) bad_option(std::format("{} needs a number from {} to {}, not '{}'", option, low, high, value));
  return out;
}

static Options read_options(int argc, char **argv) {
  Options o;
  o.scripted = testing::should_run_e2e(argc, argv);
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i];
    auto next = [&] {
      if (i + 1 >= argc) bad_option(a + " needs a value");
      return std::string(argv[++i]);
    };
    auto whole = [&](int low, int high) { return number_option<int>(a, next(), low, high); };
    auto real = [&](float low, float high) { return number_option<float>(a, next(), low, high); };
    if (a == "--room") {
      o.room = next();
      if (std::ranges::find(Seed::STATIONS, o.room) == Seed::STATIONS.end() && o.room != "hall") bad_option("--room is union_sq, times_sq, fulton_st or hall, not '" + o.room + "'");
    } else if (a == "--people") o.people = whole(0, 100000);
    else if (a == "--seed") o.seed = Seed(next()), o.seed_asked = true;
    else if (a == "--menu") o.menu = next();
    else if (a == "--cores") o.cores = whole(0, 256);
    else if (a == "--set") o.set.push_back(next());
    else if (a == "--notes") o.notes = next();
    else if (a == "--check") o.check = true;
    else if (a == "--size") o.width = whole(16, 16384), o.height = whole(16, 16384);
    else if (a == "--fps") o.fps = whole(1, 1000);
    else if (a == "--samples") o.samples = whole(1, 16);
    else if (a == "--scale") o.scale = real(.1f, 4);
    else if (a == "--record") o.record = next();
    else if (a == "--seconds") o.seconds = real(0, 3600);
    else if (a == "--lead") o.lead = real(0, 3600);
    else if (a == "--shot") o.shot = next();
    else if (a == "--keys") {
      o.keys = next();
      if (!std::filesystem::exists(o.keys)) bad_option("--keys cannot find " + o.keys);
    } else if (a == "--stand") o.stand = next();
    else if (a == "--survey") o.survey = real(.1f, 100);
    else if (a == "--frames") o.frames = whole(0, 1000000);
    else if (a == "--at") o.at = real(0, 3600);
    else if (a == "--loading-times") o.loading_times = true, loading_times::wanted() = true;
    else if (a == "--no-ride") o.no_ride = true;
    else if (a == "--bench") o.bench = true;
    else if (a == "--perfect") o.perfect = true;
    else if (a == "--best") o.best = true;
    else if (a == "--no-perfect") o.solve = false;
    else if (a == "--clip") o.clip = next();
    else if (a == "--clean") o.clean = true;
    else if (a == "--no-words") o.words = false;
    else if (a == "--mute") o.mute = true;
    else if (!o.scripted) bad_option("unknown option " + a);  // a script's own options belong to the test harness
  }
  return o;
}

struct Game : Run {
  struct Loading;
  std::unique_ptr<Loading> loading;  // first, so the plan is already being read while the people and shaders load
  Workers cores;
  std::shared_ptr<Station> station;
  std::unique_ptr<Clocks> clocks;
  Hud hud;
  Tape script;                     // keys to play instead of yours
  Tape best, tape;                 // the best anybody at these keys has done on this trip, and what they are doing now
  bool by_hand = true;             // no help from the computer so far
  struct Proof { float time = 0; std::vector<Splits> splits; };
  modes::State mode_state;  // how this run is being played, whatever the menu picks next
  const modes::Mode &mode() const { return mode_state.mode(); }
  std::string shown_seed() const { return mode().chains ? mode_state.base.name : options.seed.name; }
  unsigned played() const { return mode().chains ? mode_state.at : beat; }  // steps of the tape, across a whole chain
  std::future<Proof> proof;        // the best run, if it still works
  Splits splits, to_beat;          // how this run is going, and how the best one went
  Splits::Legs legs;               // the fastest there has been from each gate to the next since you got to this trip
  CrowdView view;
  Run opening;                     // how this trip started, for starting it again
  Footage film;
  Sprites sprites;
  Options options;
  Terminal terminal;                     // for trying things out. Nothing moves while it is open
  Feedback feedback;                     // or while you say what you think
  float speed = 1;                       // of time
  std::optional<std::string> typing;     // a seed, as far as it has been typed. Nothing moves until it is done
  std::function<bool()> stop;            // a test says how far to go
  raylib::Matrix before{};               // where the camera was in the last picture
  std::array<float, 16> gone_before{};   // and the trains
  float before_best = 0;
  int heard_hits = 0, heard_punches = 0;
  bool window = false;             // somebody is playing, so never keep them waiting
  bool quit = false;
  menu::Menu menu;
  bool fresh = true, over = false, heard_end = false;
  int heard_count = 0;
  const char *watching = nullptr;  // what is playing back, if anything is
  Perfect perfect;
  std::future<Perfect> soon;       // on its way
  std::stop_source enough;
  double step_ms = 0, prepare_ms = 0;
  bool in_tunnel = false, portal = false, sync_loading = false;
  Sounds *live_sounds = nullptr;
  static std::unique_ptr<Loading> make_loading(const Options &o);
  void loading_first();
  bool loading_people(int n);
  void loading_tick(float dt);
  void loading_draw();
  void loading_keys(float dt);
  void loading_sound(Sounds &s, float dt);
  void loading_tunnel(const View &v);
  void loading_cancel();
  void loading_admit();
  void loading_audio();

  // The words over the picture fade in when they first appear, and only then. This runs on
  // drawn time, capped a picture at a time, so a slow frame can't swallow it and the trip's
  // clock never knows it happened. Scripts, films and restarts don't fade at all.
  gpu::Target ui_layer;
  bool ui_layer_on = false, ui_no_fade = false, ui_restarting = false, ui_menu_first = true;
  int ui_kind = 0, ui_pending = 0;  // 1 the main menu, 2 the ride card, 3 the clock when the doors open
  float ui_at = 0;
  Trip::State ui_state = Trip::RIDING;
  Clock::time_point ui_last{};
  const gpu::Target *ui_out() const { return ui_layer_on ? &ui_layer : &film.out; }
  bool ui_wanted() const { return options.ride && !options.scripted && !ui_no_fade; }
  void ui_begin(int kind) { if (ui_wanted()) ui_kind = kind, ui_at = 0, ui_last = Clock::now(); }
  void ui_step() {
    if (!ui_kind) return;
    const auto now = Clock::now();
    ui_at += std::min(static_cast<float>(since(ui_last)) / 1000.f, 1 / 30.f), ui_last = now;
  }
  float ui_alpha(float delay = 0) const {
    const float k = std::clamp((ui_at - delay) / .25f, 0.f, 1.f);
    return 1 - std::pow(1 - k, 3.f);  // ease out, fade only: nothing slides or grows
  }
  bool ui_done(float delay = 0) const { return ui_at >= .25f + delay; }
  template <class Draw> void faded(float alpha, Draw &&draw) {
    if (alpha >= .999f) return draw(film.out);
    if (ui_layer.w != film.out.w || ui_layer.h != film.out.h) ui_layer = gpu::Target(film.out.w, film.out.h, 1, false, GL_RGBA8);
    ui_layer.begin();
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glDisable(GL_BLEND), glDisable(GL_SCISSOR_TEST);
    glClearColor(0, 0, 0, 0), glClear(GL_COLOR_BUFFER_BIT);
    ui_layer_on = true;
    draw(ui_layer);
    ui_layer_on = false;
    if (alpha <= .001f) return;  // it was drawn, so its keys and hit boxes are real, but nobody sees it yet
    raylib::RenderTexture2D paper{film.out.draw, {film.out.color, film.out.w, film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, film.out.w, film.out.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    const auto a = static_cast<unsigned char>(std::lround(alpha * 255));
    raylib::DrawTexturePro({ui_layer.color, ui_layer.w, ui_layer.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, 0, static_cast<float>(ui_layer.w), -static_cast<float>(ui_layer.h)}, {0, 0, static_cast<float>(film.out.w), static_cast<float>(film.out.h)}, {0, 0}, 0, {a, a, a, a});
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }
  void draw_menu() {
    if (ui_menu_first) ui_menu_first = false, ui_begin(1);
    if (ui_kind == 1) {
      ui_step();
      faded(ui_alpha(), [&](const gpu::Target &) { menu.draw(*this); });
      if (ui_done()) ui_kind = 0;
    } else menu.draw(*this);
  }

  explicit Game(const Options &o);
  ~Game();

  // The lit crowd modifiers go into the run itself, before the opening is taken, so the
  // computer solves the station you are actually in. Today's trip never has them, the
  // same rule the ideas follow.
  void light_modifiers() {
    if (daily::of_seed(options.seed.name)) return;
    auto on = [](const char *name) { const Setting *s = Setting::find(name); return s && *s > 0; };
    set_out_modifiers({.rush_hour = on("rush_hour"), .three_in_the_morning = on("three_in_the_morning"), .train_unloading = on("train_unloading"), .sudden_stop = on("sudden_stop"), .wall_of_three = on("wall_of_three")});
  }

  // The computer plays the same trip in the background, to find out how good a run can be.
  void work_it_out() {
    if (!riding() || options.bench || !options.solve) return;
    enough = {};
    if (counts() && !options.scripted) best = Tape::load(modes::shelf(mode(), shown_seed()));
    if (best.time > 0) proof = std::async(std::launch::async, [start = opening, run = best, seed = mode().chains ? mode_state.base : options.seed, where = station->name, m = &mode(), held = mode().check ? std::make_shared<FloorPlan>(*opening.floor) : nullptr, stop = enough.get_token()]() mutable {
        Proof p;
        if (held) start.floor = held.get(), start.crowd.plan = held.get();  // a chain changes the floor as its seeds change, and this check needs its own
        if (m->check) {
          modes::Checked c = m->check(start, run, seed, where, stop);
          p.time = c.time, p.splits = std::move(c.splits);
        } else p.splits.resize(1), p.time = run.holds_up(start, stop, &p.splits[0]);
        return p;
      });
    if (mode().chains) return;  // the computer can perfect one trip, not a whole chain of them
    soon = std::async(std::launch::async, [start = opening, helpers = std::max(1, static_cast<int>(std::thread::hardware_concurrency()) / 3), stop = enough.get_token()] { return find_perfect(start, helpers, stop); });
  }
  void forget() {
    enough.request_stop();
    if (soon.valid()) soon.wait(), soon = {};
    if (proof.valid()) proof.wait(), proof = {};
    perfect = {}, best = {}, to_beat = {}, legs = {};
  }
  bool halted() const { return typing || terminal.open || feedback.open; }
  bool counts() const { return !options.first_trip && riding() && mode().counts && options.people == 0 && station->name == options.seed.station(); }  // the way it is for everybody else
  void learn(bool wait) {
    if (proof.valid() && (wait || !window || proof.wait_for(std::chrono::seconds(0)) == std::future_status::ready)) {
      Proof p = proof.get();
      best.proven = p.time > 0 && best.rules >= 1;  // an older tape is proven under its own rules, so it still counts
      if (p.time > 0) {
        mode_state.best = std::move(p.splits);
        if (mode_state.leg < static_cast<int>(mode_state.best.size())) to_beat = mode_state.best[static_cast<size_t>(mode_state.leg)], to_beat.teach(legs);
      }
    }
    if (!soon.valid() || (!wait && soon.wait_for(std::chrono::seconds(0)) != std::future_status::ready)) return;
    perfect = soon.get();
    trip.perfect = opening.trip.perfect = perfect.time;
  }
  void watch() {
    if (perfect.moves.empty()) return;
    again();
    if (perfect.moves.empty()) return;
    watching = "Tool-assisted perfect run", you.alone = true, you.moves = perfect.moves;
  }
  void watch_best() {
    if (best.steps.empty() || !best.proven) return;  // its keys only lead here in the game they were pressed in
    again();
    if (best.steps.empty()) return;
    if (walked(best.rules)) { if (mode().began) mode().began(*this); Idea::each(&More::start, *this); }
    watching = "Best human run", you.alone = false;
  }

  std::string room() const { return options.room.empty() ? options.seed.station() : options.room; }
  void enter() {
    loading_times::Span timed("enter " + room());
    forget();
    clocks.reset();
    if (!station || station->name != room()) station = room() == "hall" ? big_hall(16, 8) : real_station(room());
    if (!station->plan->trains.empty()) hang_clocks();
    people(options.people);
  }

  void hang_clocks() {
    loading_times::Span timed("clocks");
    const FloorPlan &f = *station->plan;
    clocks = std::make_unique<Clocks>(f, station->countdowns, hud.bold);
    if (!station->countdowns.empty()) {
      std::vector<int> rows;
      for (const Rooms::Countdown &q : station->countdowns) rows.push_back(clocks->row_for(q));
      station->rooms.make_countdowns(clocks->picture(), station->countdowns, rows);
    }
    Piece &screens = station->rooms.make_screens(clocks->picture());
    screens.reach = 2, screens.placed = station->rooms.piece("clock").placed;
    for (Placed &p : screens.placed) p.pick = static_cast<float>(clocks->row(f.zones[static_cast<size_t>(p.own) - 1]));
  }

  void people(int n) {
    if (loading && loading_people(n)) return;
    loading_times::Span timed_all("people " + options.seed.name);
    const bool next = mode_state.next;  // the next trip of a chain, which keeps its clock, its tape and its best run
    if (!next) {
      if (mode().chains && mode_state.leg > 0 && options.seed == mode_state.seed) options.seed = mode_state.base;  // more people, or the hall, starts the run and not the trip it was on
      forget();
    }
    options.people = std::clamp(n, 0, 100000);
    if (station->name != room()) return enter();
    if (!next) {
      const modes::Mode &chosen = mode_state.pending ? *mode_state.pending : mode_state.own && options.seed == mode_state.base ? mode() : modes::picked();
      const bool own = mode_state.pending || (mode_state.own && options.seed == mode_state.base);
      mode_state.begin(chosen, options.seed), mode_state.own = own;
    }
    else mode_state.next = false;
    if (!next && !station->plan->trains.empty() && mode().starting) mode().starting(*this);
    if (!station->plan->trains.empty() && station->by_the_seed(options.seed.name, options.seed.number()) && clocks) {  // a clock that is only there some days still tells the time
      Piece &screens = station->rooms.piece("screens");
      screens.placed = station->rooms.piece("clock").placed;
      for (Placed &q : screens.placed) q.pick = static_cast<float>(clocks->row(station->plan->zones[static_cast<size_t>(q.own) - 1]));
    }
    const int crowd_size = n > 0 ? options.people : modes::crowd_for(options.seed, *station->plan);
    if (watching) you.alone = false;
    if (!next) crowd.files = true;  // a new trip always walks the new way; the next leg of a watched chain keeps its tape's
    you.can_hurry = mode().can_hurry, crowd.pace_rule = mode().pace;
    if (options.seed.name != "6") options.first_trip = false;
    trip.first = options.first_trip;
    trip.any_train = [] { const Setting *s = Setting::find("any_train_there"); return s && *s > 0; }();
    begin(*station->plan, view.kinds, options.seed.number(), crowd_size, station->start, cores);
    { loading_times::Span timed("litter"); if (riding()) drop_litter(*floor, options.seed.number(), station->rooms); }
    fresh = true, over = false, splits = {}, hud.pages.now = 0;
    if (!next) watching = nullptr, tape = {}, by_hand = true;
    if (!next) mode_state.counted = counts();
    if (riding() && mode().began) mode().began(*this);
    light_modifiers();
    opening = *this;
    if (next) {
      to_beat = mode_state.leg < static_cast<int>(mode_state.best.size()) ? mode_state.best[static_cast<size_t>(mode_state.leg)] : Splits{};
      legs = {};
      if (to_beat.over) to_beat.teach(legs);
    } else work_it_out();
    { loading_times::Span timed("ideas start"); Idea::each(&More::start, *this); }
    if (!ui_restarting) ui_no_fade = false;
    if (!menu.open && riding()) ui_pending = 2;
    ui_state = trip.state;
  }

  // Same trip, same people in the same places, with nothing to load.
  void again() {
    ui_no_fade = true, ui_kind = 0, ui_pending = 0;  // a restart is instant, or it feels slow
    const bool alone = you.alone && !watching;
    // A chain starts again from its first trip, and a mode picked since this run began takes over.
    if (mode().chains || (!mode_state.own && modes::picked().id != mode().id)) {
      if (mode().chains) options.seed = mode_state.base;
      ui_restarting = true, people(options.people), ui_restarting = false, ui_pending = 0;
      you.alone = alone;
      return;
    }
    static_cast<Run &>(*this) = opening;
    you.alone = alone;
    doors();
    fresh = true, over = false, watching = nullptr, tape = {}, splits = {}, by_hand = true, hud.pages.now = 0;
    Idea::each(&More::start, *this);
  }

  void tick(float dt) {
    auto t = Clock::now();
    if (terminal.open || feedback.open) return void(step_ms = since(t));  // nothing moves while you type, the menu included
    if (loading && menu.riding) {  // the real train instead of the menu's drawing of one, with no bar and no wait for its own sake
      const std::string seed = menu.riding->seed;
      menu.riding.reset(), options.seed = Seed(seed), options.room.clear(), menu.held.reset(), menu.hide(*this), people(options.people);
      return void(step_ms = since(t));
    }
    if (in_tunnel) return loading_tick(dt), void(step_ms = since(t));
    if (loading && !view.hidden.empty()) loading_admit();
    menu.tick(*this, dt);            // behind it the station carries on, and a held trip does not move
    if (menu.open) return void(step_ms = since(t));
    dt *= typing ? 0.f : speed;
    behind += dt;
    while (behind >= Player::STEP) {
      if (stop && stop()) {
        behind = 0;
        break;
      }
      behind -= Player::STEP;
      if (!script.steps.empty() && !watching) script.press(you, played());
      if (watching && !you.alone) best.press(you, played());
      else if (you.alone) by_hand &= trip.state != Trip::WALKING && played() == tape.steps.size();
      else if (!over) tape.write(you);
      step(cores);
      if (!watching && !over && !mode().chains) tape.note(*this);  // a chain has no ghost, and its clock is all five trips
      splits.follow(*this, watching && !you.alone ? nullptr : &to_beat, by_hand && !watching ? &legs : nullptr);
      Idea::each(&More::step, *this);
      if (riding() && mode().stepped) mode().stepped(*this);
    }
    step_ms = since(t);
    if (riding()) learn(!window && trip.state >= Trip::MADE_IT);
    if (!riding() || over || mode().chains || trip.state < Trip::MADE_IT) return;  // a chain saves itself, once the whole run is over
    over = true;
    before_best = best.time;
    if (options.scripted || trip.state != Trip::MADE_IT || !by_hand || watching || !counts() || tape.steps.size() != beat) return;
    if (best.time > 0 && best.time <= trip.time) return;
    if (proof.valid()) proof.wait(), proof = {};
    best = std::move(tape), best.time = trip.time, best.seed = options.seed.name, best.name = your_name(), best.mode = mode().id, best.proven = true, best.save(modes::shelf(mode(), options.seed.name)), to_beat = splits;
  }

  // From the plan to where you really are, plus however far the train has taken you.
  Berth::Moved where() const {
    const Spot s = floor->shift[floor->zone[here()]];
    Berth::Moved m{{0, 0}};
    if (const int t = inside(); t >= 0) {
      m = floor->trains[static_cast<size_t>(t)].carry({you.x, you.z}, gone[static_cast<size_t>(t)]);
      m.at.x -= you.x, m.at.z -= you.z;
    }
    m.at.x += s.x, m.at.z += s.z;
    return m;
  }

  // Trains in sight, drawn car by car with each pair of doors as far open as it should be.
  void place_trains(const Zones &seen) {
    Rooms &rooms = station->rooms;
    for (const Car &c : floor->cars)
      for (const char *part : {"", "_leaf", "_front", "_headlight", "_taillight"}) rooms.piece(c.name + part).placed.clear();
    for (size_t t = 0; t < floor->trains.size(); t++) {
      const Berth &b = floor->trains[t];
      if (std::fabs(gone[t]) > 400 || !seen[static_cast<size_t>(b.zone)] || crowd.doors.showing[t] < 0) continue;
      const int kind = b.services[static_cast<size_t>(crowd.doors.showing[t])].car;
      const Car &car = floor->cars[static_cast<size_t>(kind >= 0 ? kind : b.car)];
      const Spot s = floor->shift[static_cast<size_t>(b.zone)];
      const float open = trip.trains[t].doors(trip.clock) * .63f;
      const float row = static_cast<float>(b.services[static_cast<size_t>(crowd.doors.showing[t])].row);
      // The steel shows the platform's columns, so it has to know what color they are and where, even while it moves.
      const raylib::Vector3 paint = b.name.starts_with("shuttle") ? raylib::Vector3{.12f, .13f, .15f} : b.name.starts_with("irt") || b.name.starts_with("seven") ? raylib::Vector3{.10f, .30f, .20f} : b.name[0] == 'l' && b.name[1] == '/' ? raylib::Vector3{1.f, .62f, .10f} : b.name[0] == 'b' ? raylib::Vector3{.16f, .42f, .22f} : raylib::Vector3{.10f, .16f, .30f};
      const float start = (157.85f - static_cast<float>(b.cars) * car.pitch) / 2 + gone[t];
      auto put = [&](int k, const char *part, float right, float ahead, float turn, float looks_out = 0) {
        const Stand c = b.car_at(k, car, gone[t]);
        const Spot p = c.at.at(right, ahead);
        const float y = c.y + c.tilt * ahead;
        rooms.piece(car.name + part).placed.push_back({p.x + s.x, y, p.z + s.z, c.at.turn + turn, paint.x, paint.y, paint.z, row, start + static_cast<float>(k) * car.pitch + ahead, y, turn > 0 ? -1.f : 1.f, looks_out, -std::sin(c.at.turn) * c.tilt, -std::cos(c.at.turn) * c.tilt});
      };
      for (int k = 0; k < b.cars; k++) {
        put(k, "", 0, 0, 0);
        for (float d : car.doors)
          for (float side : {-1.f, 1.f}) {
            const float o = side == b.side ? open : 0.f, x = side * (car.half - .045f);
            put(k, "_leaf", x, d - .65f - o, 0, side - 2), put(k, "_leaf", x, d + .65f + o, PI_F, -side - 2);
          }
      }
      const float ln = car.pitch - Berth::BETWEEN;
      const bool forward = b.drives > 0;
      put(0, "_front", 0, 0, 0), put(b.cars - 1, "_front", 0, ln, PI_F);
      put(0, forward ? "_taillight" : "_headlight", 0, 0, 0), put(b.cars - 1, forward ? "_headlight" : "_taillight", 0, ln, PI_F);
    }
  }

  // The steps go round whether or not anyone is on them.
  void run_escalators() {
    if (station->escalators.empty()) return;
    Piece &step = station->rooms.piece("escalator_step");
    step.placed.clear();
    for (const Station::Moving &e : station->escalators)
      for (int i = 0; i < e.shape.steps(); i++) {
        const EscalatorPoint at = e.shape.step_at(crowd.time() * Escalator::SPEED * e.way + static_cast<float>(i) * Escalator::PITCH);
        const raylib::Vector3 p = to_world(e.at, 0, at.d);
        Placed q = e.at;
        q.x = p.x, q.y = e.at.y + at.h, q.z = p.z, q.floor = q.y;
        step.placed.push_back(q);
      }
  }

  // What there is to hear since the last frame.
  Sounds::Moment listen(float dt) {
    Sounds::Moment m;
    const size_t here = this->here();
    int close_by = 0;
    for (int i = 0; i < crowd.count(); i++) close_by += std::hypot(crowd.x[static_cast<size_t>(i)] - you.x, crowd.z[static_cast<size_t>(i)] - you.z) < 8;
    m.dt = dt, m.steps = you.steps, m.speed = std::hypot(you.vx, you.vz), m.crowd = std::min(1.f, static_cast<float>(close_by) / 45), m.shaken = you.shaken;
    { const std::string &zone = floor->zones[floor->zone[here]]; m.outside = zone.starts_with("up_") ? 1.f : zone.starts_with("st_") || zone.starts_with("ex_") ? .5f : 0.f; }
    m.hit = you.hits > heard_hits, heard_hits = you.hits;
    m.punched = you.punches > heard_punches, heard_punches = you.punches;
    m.beep = you.heard & Player::BEEP, m.refused = you.heard & Player::NO, m.clunk = you.heard & (Player::CLUNK | Player::BEEP), you.heard = 0;
    if (!riding()) return m;
    const int inside = this->inside();
    m.inside_train = inside < 0 ? 0.f : 1 - .7f * trip.trains[static_cast<size_t>(inside)].doors(trip.clock);
    for (size_t t = 0; t < trip.trains.size(); t++) {
      const Berth &b = floor->trains[t];
      bool close = floor->sees[floor->zone[here]][static_cast<size_t>(b.zone)], mine = static_cast<int>(t) == inside;
      const Train &train = trip.trains[t];
      float now = train.along(trip.clock), was = train.along(trip.clock - .1f), fast = now > 1e5f || was > 1e5f ? 0.f : std::fabs(now - was) / .1f / Train::FULL, off = mine ? 0.f : std::hypot(b.track(gone[t]).at.x + b.home.x - you.x, b.track(gone[t]).at.z + b.home.z - you.z) * .5f;
      // A train you cannot see is rumble through the floor, and trains_below already makes that. The
      // rolling loop here is only a train beside you.
      m.train = std::max(m.train, std::min(1.f, fast) * (mine ? .75f : close ? 1 / (1 + off / 45) : 0.f));
      if (!close) continue;
      const Train::Visit *v = train.visit(trip.clock);
      auto passed = [&](float when) { return trip.clock >= when && trip.clock - dt < when; };
      const bool braking = v && passed(v->due - 4.5f), opened = v && passed(v->due + .5f), shut = v && passed(v->leaves - 2.1f), chime = train.chimes(trip.clock, dt);
      if (!braking && !opened && !shut && !chime) continue;
      float how = mine ? 1.f : 0.f;  // by the closest car, not by whether some part of the platform is in sight
      const Spot shift = floor->shift[static_cast<size_t>(b.zone)];
      for (int k = 0; k <= 24 && !mine; k++) {
        const Frame at = b.track(gone[t] + static_cast<float>(b.cars) * floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 24).at;
        how = std::max(how, ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 16).volume);
      }
      if (braking && how > (m.braking ? m.braking_how : 0)) m.braking = true, m.braking_how = how;
      if (chime && how > (m.chime ? m.chime_how : 0)) m.chime = true, m.chime_how = how;
      if ((opened || shut) && how > (m.doors_open || m.doors_shut ? m.doors_how : 0)) m.doors_open |= opened, m.doors_shut |= shut, m.doors_how = how;
    }
    const int left = trip.countdown();
    m.count = left > 0 && left != heard_count, m.go = heard_count == 1 && !left && trip.lasted() >= 0 && trip.lasted() < 1, heard_count = left;
    const bool ended = over || mode_state.between;
    m.made_it = ended && trip.state == Trip::MADE_IT && !heard_end, heard_end = ended;
    return m;
  }

  // A real place in the station, the way --stand says it: which part, metres east, and metres uptown. What is not in this station is
  // never seen or heard.
  struct Place { size_t zone = 0; raylib::Vector3 at{0, 0, 0}; Spot to{0, 0}; };
  Place place(std::string_view zone, float x, float d) const {
    const size_t z = static_cast<size_t>(std::ranges::find(floor->zones, zone) - floor->zones.begin());
    if (z == floor->zones.size()) return {z, {x, 0, -d}, {0, 0}};
    const Spot to = floor->shift[z];
    return {z, {x, floor->height(x - to.x, -d - to.z), -d}, to};
  }
  // Something for a piece to draw there. faces: which way its front looks, 0 is uptown and 90 is east.
  static Placed stands(const Place &p, float faces, float up = 0) {
    Placed q{p.at.x, p.at.y + up, p.at.z, (180 - faces) * DEG2RAD};
    q.sx = p.to.x, q.floor = p.at.y, q.sz = p.to.z, q.own = static_cast<float>(p.zone + 1);
    return q;
  }
  // Somebody there. who: which body, in the order of resources/people/people.txt (view.named says), and what comes after the point picks their clothes. rest: 0 walks,
  // 1 stands, CrowdView::SITTING sits, and CrowdView::BOWING and its neighbours play. steps: how many they have taken, if they walk.
  CrowdView::Seat somebody(const Place &p, float faces, float who, float rest = 1, float steps = 0) const {
    const float luck = who - std::floor(who), beat_ = crowd.time() / view.idle_time(static_cast<size_t>(who)) + luck * 7, idle = rest >= CrowdView::PLAYING ? std::fmod(crowd.time() * .8f + luck * 2, 2.f) : rest == CrowdView::SITTING ? std::fmod(crowd.time() * .5f + luck * 8, 8.f) : (beat_ - std::floor(beat_)) * 24;
    return {p.at.x - p.to.x, p.at.y, p.at.z - p.to.z, PI_F - faces * DEG2RAD, (steps / 2 - std::floor(steps / 2)) * 24, idle, rest, who, p.to.x, p.to.z};
  }

  // How loud something is from here, and on which side. Round a corner it is a good deal quieter.
  struct Ear { float volume, pan; };
  Ear ear(float x, float z, size_t zone, float reach) const {
    const Berth::Moved m = where();
    const float dx = x - you.x - m.at.x, dz = z - you.z - m.at.z, off = std::hypot(dx, dz), side = off > .5f ? (dx * std::cos(you.yaw + m.turn) - dz * std::sin(you.yaw + m.turn)) / off : 0.f;
    if (off > reach * 6 || zone >= floor->zones.size()) return {0, .5f};
    const size_t here = floor->zone[this->here()];
    float through = here == zone ? 1.f : floor->sees[here][zone] ? .7f : .22f;
    if (here != zone && !floor->sees[here][zone]) {  // and a floor between you takes nearly all of it
      const float up = std::fabs(floor->height(x - floor->shift[zone].x, z - floor->shift[zone].z) - floor->height(you.x, you.z) - m.up);
      if (up > 2) through /= 1 + (up - 2) * (up - 2) / 4;
    }
    return {through / (1 + off * off / (reach * reach)) * std::min(1.f, 6 - off / reach), std::clamp(.5f + side * .34f * std::min(1.f, off / 3), .1f, .9f)};
  }
  // Everything there is to hear.
  void sound(Sounds &s, float dt) {
    if (in_tunnel) return loading_sound(s, dt);
    Sounds::Moment m = halted() ? Sounds::Moment{.dt = dt} : listen(dt);
    if (menu.open && !terminal.open) m.crowds = m.trains = menu.look().station_sound, m.mine = 0, m.count = m.go = m.made_it = m.hit = m.beep = m.refused = m.clunk = false, m.steps = 0, m.speed = 0;
    s.all = options.record.empty() ? static_cast<float>(menu::volume_setting) : 1;  // a film keeps its loudness
    // The three sliders too, before any idea can ask for a sound. Sounds applies them where a
    // sound is played, not where its level is worked out, so moving one is heard at once and a
    // slider at 1 leaves every sample as it was.
    if (const Setting *one = Setting::find("crowd_volume")) s.crowds = *one;
    if (const Setting *one = Setting::find("train_volume")) s.trains = *one;
    if (const Setting *one = Setting::find("your_volume")) s.mine = *one;
    Idea::each(&More::heard, *this, s, m);
    if (options.mute || options.frames) s.all = 0;  // --mute wins over the setting and over every idea
    s.play(m);
    menu.sound(*this, s, dt);
    if (halted() || menu.open || !riding()) return;
    for (size_t i = 0; i < station->voices.size(); i++) {
      const Station::Voice &v = station->voices[i];
      const Ear e = ear(v.x, v.z, v.zone, v.reach);
      if (e.volume <= .004f) continue;
      if (v.every == 0) s.loop(v.name, v.volume * e.volume, e.pan);
      else if (const float now = crowd.time() / v.every + Crowd::share(static_cast<uint32_t>(i) + 77, 0); std::floor(now) != std::floor(now - dt / v.every)) s.once(v.name, v.volume * e.volume, .94f + .12f * Crowd::share(static_cast<uint32_t>(now) * 31 + static_cast<uint32_t>(i), 1), e.pan);
    }
    Idea::each(&More::sound, *this, s, dt);
  }

  gpu::Target station_behind;
  Clock::time_point station_at{};
  double station_ms = 0;
  void draw() {
    if ((window || options.scripted) && options.scale == Options{}.scale) film.sharp(std::array{.5f, .85f, 1.25f}[static_cast<size_t>(std::clamp(static_cast<int>(menu::sharpness_setting), 0, 2))], options.samples);
    if (in_tunnel) return loading_draw();
    // While you move through the menu, a slow station behind it doesn't get to hold the highlight: its last
    // finished picture stands in. The moment you rest, the station goes on.
    if (menu.open && (window || std::getenv("SUBWAY_SLOW_STATION_PASSES")) && station_behind.w == film.out.w && station_behind.h == film.out.h && station_ms > 8 && !menu.riding && menu.time - std::max(menu.mouse_last, menu.moved) < .15f && since(station_at) < 250) {
      glBindFramebuffer(GL_READ_FRAMEBUFFER, station_behind.read), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, film.out.draw);
      glBlitFramebuffer(0, 0, film.out.w, film.out.h, 0, 0, film.out.w, film.out.h, GL_COLOR_BUFFER_BIT, GL_NEAREST);
      draw_menu(), write_over();
      return;
    }
    const auto station_started = Clock::now();
    if (menu.open && (menu.riding || !menu.look().station)) {
      draw_menu();
      write_over();
      return;
    }
    float part = behind / Player::STEP, steps = you.last_steps + (you.steps - you.last_steps) * part;
    const Berth::Moved real = where();
    Zones seen = floor->sees[floor->zone[here()]];
    View v = you.eyes(static_cast<float>(film.out.w) / static_cast<float>(film.out.h), part, *floor, real.at, real.up, real.turn, menu::steps_in_camera_setting);
    view.whole = false;
    if (!menu.open) v.cam.fovy += menu::fov_setting - 86, v.aim();  // on top of the camera's own, so a tall picture stays wide
    { AFTERHOURS_PROFILE_ZONE("ideas about the camera"); Idea::each(&More::camera, *this, v, seen); }
    if (menu.open && menu.look().camera) menu.look().camera(*this, menu, v, seen);
    menu.view = v, menu.have_view = menu.open;
    const bool cut = std::exchange(fresh, false);
    if (cut) before = v.vp, gone_before = gone;
    auto t = Clock::now();
    float bx = you.last_x + (you.x - you.last_x) * part, bz = you.last_z + (you.z - you.last_z) * part;
    bx -= std::sin(you.yaw) * you.back, bz -= std::cos(you.yaw) * you.back;  // you are behind the camera
    view.longer = you.stride() / view.kinds[static_cast<size_t>(view.you_kind)].stride - 1;
    const CrowdView::Footing on = CrowdView::footing(*floor, bx, bz, you.yaw);
    view.you = {bx, (menu.open ? -200.f : on.y + real.up), bz, you.yaw + real.turn, (steps * .5f - std::floor(steps * .5f)) * 24, std::fmod(you.time, 8.f) * 3, you.stopped, static_cast<float>(view.you_kind) + .45f, real.at.x, real.at.z, on.slope};
    if (cut) film.you_before = view.you, film.cut = true;
    { AFTERHOURS_PROFILE_ZONE("seats and ideas about people");
    if (riding()) take_seats(*this, options.seed.number(), view, v.cam.position, seen, view.sitters);
    else view.sitters.clear();
    Idea::each(&More::people, *this, view.sitters); }
    { AFTERHOURS_PROFILE_ZONE("sorting people");
    view.prepare(crowd, v, (static_cast<float>((beat + 3) % 4) + part) / 4, 1080.f / static_cast<float>(std::max(720, film.out.h)), cores, gone, seen); }
    prepare_ms = since(t);
    { AFTERHOURS_PROFILE_ZONE("trains, clocks and bags"); if (riding()) place_trains(seen), run_escalators(), clocks->update(*floor, trip), hand_out_bags(view, station->rooms), let_the_rats_out(*this, options.seed.number(), seen, station->rooms); }
    { AFTERHOURS_PROFILE_ZONE("ideas about things"); sprites.face(v), Idea::each(&More::things, *this, v, seen); if (portal) loading_tunnel(v); }
    film.scene.begin();
    glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE), glDisable(GL_BLEND);
    glClearColor(0, 0, 0, 1), glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    { AFTERHOURS_PROFILE_ZONE("drawing the station"); station->rooms.draw(v, station->light, seen); }
    { AFTERHOURS_PROFILE_ZONE("drawing people"); view.draw(v, station->light); }
    { AFTERHOURS_PROFILE_ZONE("glass and sprites"); station->rooms.draw_glass(v, station->light), sprites.draw(v); }
    if (!view.ghosts.empty()) { AFTERHOURS_PROFILE_ZONE("ghosts");  // how far the real station is, so a ghost can melt where it meets a wall
      film.scene.resolve();
      film.scene.begin();
      glEnable(GL_DEPTH_TEST);
      view.draw_ghosts(v, station->light, film.scene.draw != film.scene.read ? film.scene.depth : 0, film.scene.w, film.scene.h);
    }
    film.rolling.clear();
    for (size_t t = 0; t < floor->trains.size(); t++) {
      const Berth &b = floor->trains[t];
      const Car &car = floor->cars[static_cast<size_t>(b.car)];
      const float went = gone[t] - gone_before[t];
      if (seen[static_cast<size_t>(b.zone)] && std::fabs(went) > 1e-4f && std::fabs(went) < 2) {
        // The camera only sees a little of a train at a time, so the track bends the way it does nearest to you.
        const Spot s = floor->shift[static_cast<size_t>(b.zone)];
        const float close_by = b.how_far({v.cam.position.x - s.x, v.cam.position.z - s.z});
        const Stand on = b.track(close_by);
        const float bend = std::remainder(b.track(close_by - 10).at.turn - b.track(close_by + 10).at.turn, 2 * PI_F) / 20;
        film.rolling.push_back({on.at.x + s.x, on.at.z + s.z, -on.at.turn, std::fabs(bend) > 1e-5f ? bend : 0.f, gone[t] - .3f - close_by, gone[t] + static_cast<float>(b.cars) * car.pitch - close_by, on.y, went, car.half + .04f});
      }
    }
    gone_before = gone;
    { AFTERHOURS_PROFILE_ZONE("the film"); film.develop(v, before, view, you.time); }
    before = v.vp;
    if (menu.open && (window || std::getenv("SUBWAY_SLOW_STATION_PASSES"))) {
      if (station_behind.w != film.out.w || station_behind.h != film.out.h) station_behind = gpu::Target(film.out.w, film.out.h, 1, false, GL_RGBA8);
      glBindFramebuffer(GL_READ_FRAMEBUFFER, film.out.read), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, station_behind.draw);
      glBlitFramebuffer(0, 0, film.out.w, film.out.h, 0, 0, film.out.w, film.out.h, GL_COLOR_BUFFER_BIT, GL_NEAREST);
      station_at = Clock::now(), station_ms = since(station_started);
      // A test can make the station truly expensive with repeated graphics passes.
      if (const char *passes = std::getenv("SUBWAY_SLOW_STATION_PASSES")) for (int i = 0; i < std::atoi(passes); i++) { glBindFramebuffer(GL_READ_FRAMEBUFFER, film.out.read), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, station_behind.draw); glBlitFramebuffer(0, 0, film.out.w, film.out.h, 0, 0, film.out.w, film.out.h, GL_COLOR_BUFFER_BIT, GL_LINEAR); }
      glFinish(), station_ms = since(station_started);
    }
    AFTERHOURS_PROFILE_ZONE("the words");
    if (menu.open) draw_menu();
    else if (typing) hud.ask(film.out, *typing);
    else if (riding() && options.words) {
      hud.wording = mode().words ? mode().words(*this) : Hud::Wording{.note = mode().note};
      for (const modes::Mode *m : modes::modifiers())
        if (mode().set & m->set) hud.wording.circles.push_back({m->id, m->color});
      if (trip.state == Trip::WALKING && ui_state == Trip::RIDING && ui_kind != 3) ui_begin(3);
      ui_state = trip.state;
      if (ui_pending == 2 && trip.state == Trip::RIDING) ui_pending = 0, ui_begin(2);
      auto words = [&](const gpu::Target &t, int part) {
        hud.part = part;
        hud.at_gate = !you.paid && !you.alone && std::ranges::any_of(floor->gates, [&](const FloorPlan::Gate &q) { return std::fabs(q.aside(you.x, you.z)) < 1.1f && q.past(you.x, you.z) > -.16f && q.past(you.x, you.z) < 4.3f; });
        hud.draw(t, trip, *floor, shown_seed(), before_best, best.proven ? best.time : 0.f, hud.at_gate, watching, splits, to_beat, [&](float w, float h) { Idea::each(&More::hud, *this, hud, w, h); });
        hud.part = 0;
      };
      if (ui_kind == 2 && trip.state == Trip::RIDING) {
        ui_step();
        faded(ui_alpha(), [&](const gpu::Target &t) { words(t, 1); });          // the card first
        faded(ui_alpha(.07f), [&](const gpu::Target &t) { words(t, 2); });      // then the hint and the seed, together
        if (ui_done(.07f)) ui_kind = 0;
      } else if (ui_kind == 3 && trip.state == Trip::WALKING) {
        ui_step();
        hud.counted_apart = true;
        faded(ui_alpha(), [&](const gpu::Target &t) { words(t, 0); });
        hud.counted_apart = false, hud.over(film.out, [&](float wide, float tall) { hud.count_in(trip, wide, tall); });
        if (ui_done()) ui_kind = 0;
      } else if (ui_kind = 0; Hud::fade < 1) faded(Hud::fade, [&](const gpu::Target &t) { words(t, 0); });
      else words(film.out, 0);
    }
    write_over();
  }
  void write_over() {
    if (terminal.open || feedback.showing()) hud.over(film.out, [&](float wide, float tall) {
        if (terminal.open) terminal.draw(hud, tall);
        feedback.draw(hud, wide, tall);
      });
  }

  // What was going on when somebody said something about it.
  void keep_feedback() {
    std::vector<std::pair<std::string, std::string>> facts;
    const auto fact = [&](const char *what, std::string is) { facts.push_back({what, std::move(is)}); };
    fact("doing", menu.open ? std::format("in the menu, {}, on {}", menu::Menu::page_name(menu.page), menu.here().label) : typing ? "typing a seed" : watching ? std::format("watching the {}", watching) : trip.state == Trip::RIDING ? "before the doors open" : over ? "at the end" : "playing");
    fact("seed", shown_seed()), fact("mode", mode().label), fact("station", station->name);
    if (riding()) {
      const auto train = [&](int t, int s) { const Service &v = floor->trains[static_cast<size_t>(t)].services[static_cast<size_t>(s)]; return std::format("{} to {}", v.letter, v.toward); };
      fact("trip", std::format("{}, then {}", trip.came < 0 ? "in from " + floor->goals[trip.from].label : "off the " + train(trip.came, trip.rode), trip.boards < 0 ? "out to " + floor->goals[trip.to].label : "onto the " + train(trip.boards, trip.want)));
      fact("clock", std::format("{:.2f}", trip.lasted()));
      const Spot to = floor->shift[floor->zone[here()]];
      fact("stand", std::format("{} {:.2f} {:.2f} {:.1f} {:.2f}", floor->zones[floor->zone[here()]], you.x + to.x, -(you.z + to.z), std::fmod((PI_F - you.yaw) * RAD2DEG + 720.f, 360.f), you.pitch));
      if (inside() >= 0) fact("on", floor->trains[static_cast<size_t>(inside())].name);
    }
    fact("people", std::to_string(crowd.count())), fact("bumps", std::to_string(you.hits)), fact("window", std::format("{} x {}", film.out.w, film.out.h));
    for (const Setting *s : Setting::all())
      if (*s != s->usual) fact("setting", std::format("{}={}", s->name, static_cast<float>(*s)));
    const bool yours = !watching && !menu.open && (over ? !best.steps.empty() && best.time == trip.time : by_hand && tape.steps.size() == beat);
    const Tape &run = over ? best : tape;
    if (yours && !run.steps.empty()) fact("again", std::format("--seed {} --keys THE_RUN --at {:.2f}", options.seed.name, static_cast<float>(beat) * Player::STEP));
    feedback.keep(facts, film.out.w, film.out.h, yours ? run : Tape{});
  }

  std::vector<uint8_t> read() const {
    size_t row = static_cast<size_t>(film.out.w) * 4, h = static_cast<size_t>(film.out.h);
    std::vector<uint8_t> px(row * h), up(row * h);
    glBindFramebuffer(GL_FRAMEBUFFER, film.out.read);
    glReadPixels(0, 0, film.out.w, film.out.h, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
    for (size_t y = 0; y < h; y++) std::memcpy(&up[y * row], &px[(h - 1 - y) * row], row);
    for (size_t i = 3; i < up.size(); i += 4) up[i] = 255;
    return up;
  }

  // Asking for one dot back cannot return until the whole frame is really finished.
  void wait() const {
    uint8_t dot[4];
    glBindFramebuffer(GL_FRAMEBUFFER, film.out.read);
    glReadPixels(film.out.w / 2, film.out.h / 2, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, dot);
  }
};

// Where a frame goes, found by drawing with parts left out.
static void where_it_goes(Game &g) {
  auto time = [&](auto draw) {
    for (int i = 0; i < 20; i++) draw();
    g.wait();
    auto t = Clock::now();
    for (int i = 0; i < 120; i++) draw(), g.wait();
    return since(t) / 120;
  };
  View v = g.you.eyes(static_cast<float>(g.film.out.w) / static_cast<float>(g.film.out.h), 0, *g.floor, g.where().at);
  const Zones all_of_it = Zones{}.set();
  auto open = [&] {
    g.film.scene.begin();
    glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE), glDisable(GL_BLEND);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
  };
  auto finish = [&] { g.film.develop(v, v.vp, g.view, g.you.time); };
  double empty = time([&] { open(), finish(); });
  double room = time([&] { open(), g.station->rooms.draw(v, g.station->light, all_of_it), finish(); });
  double all = time([&] { open(), g.station->rooms.draw(v, g.station->light, all_of_it), g.view.prepare(g.crowd, v, 0, 1, g.cores, g.gone, all_of_it), g.view.draw(v, g.station->light), finish(); });
  std::printf("camera effects %.2f ms, station %.2f ms, people %.2f ms (%d on screen)\n", empty, room - empty, all - room, g.view.drawn);
}

static void bench(Game &g) {
  std::printf("%s, %d x %d\n%8s %9s %12s %8s %8s %8s %10s %10s\n", g.station->name.c_str(), g.film.out.w, g.film.out.h, "people", "on screen", "triangles", "ms", "worst", "fps", "crowd ms", "sort ms");
  for (int n : g.riding() ? std::vector{1000, 1700, 3000, 6000} : std::vector{1000, 3000, 6000, 10000, 15000, 20000}) {
    g.people(n);
    for (int i = 0; i < 30; i++) g.tick(1 / 60.f), g.draw(), g.wait();
    double worst = 0, steps = 0, sorts = 0, seen = 0, tris = 0;
    constexpr int FRAMES = 240;
    auto start = Clock::now();
    for (int i = 0; i < FRAMES; i++) {
      auto t = Clock::now();
      g.tick(1 / 60.f), g.draw(), g.wait();
      worst = std::max(worst, since(t)), steps += g.step_ms, sorts += g.prepare_ms, seen += g.view.drawn, tris += static_cast<double>(g.view.triangles);
    }
    double ms = since(start) / FRAMES;
    std::printf("%8d %9.0f %12.0f %8.2f %8.1f %8.0f %10.2f %10.2f\n", n, seen / FRAMES, tris / FRAMES, ms, worst, 1000 / ms, steps / FRAMES, sorts / FRAMES);
    std::fflush(stdout);
  }
  g.people(g.riding() ? 1700 : 20000);
  where_it_goes(g);
}

// Places in --stand, measured the way the station tools do: metres east and uptown, and 90 looks east.
struct Standing {
  Spot at;
  float yaw, pitch;
  static std::vector<Standing> all(const Game &g) {
    std::vector<Standing> out;
    std::istringstream in(g.options.stand);
    std::string zone;
    for (float x, d, yaw, pitch; in >> zone >> x >> d >> yaw >> pitch;) {
      const auto &names = g.floor->zones;
      const size_t z = static_cast<size_t>(std::find(names.begin(), names.end(), zone) - names.begin());
      if (z == names.size()) log_warn("no zone called {}", zone);
      else out.push_back({{x - g.floor->shift[z].x, -d - g.floor->shift[z].z}, PI_F - yaw * DEG2RAD, pitch});
    }
    return out;
  }
  void take(Player &you) const { you.x = you.last_x = at.x, you.z = you.last_z = at.z, you.yaw = yaw, you.pitch = pitch, you.vx = you.vz = 0; }
};

// With --stand the camera glides from one place to the next, and otherwise it goes where you go.
static void record(Game &g) {
  const std::vector<Standing> places = Standing::all(g);
  if (!places.empty()) g.you.alone = false;  // a camera put somewhere does not run on the spot
  Sounds sounds(true);
  Reel reel(g.options.record, g.film.out.w, g.film.out.h, g.options.fps);
  const float dt = 1.f / static_cast<float>(g.options.fps);
  for (float t = 0; t < g.options.lead; t += dt) g.tick(dt), g.listen(dt);
  const int frames = static_cast<int>(g.options.seconds * static_cast<float>(g.options.fps));
  for (int i = 0; i < frames; i++) {
    g.tick(dt);
    if (!places.empty()) {
      const float distance = static_cast<float>(i) / static_cast<float>(frames) * static_cast<float>(places.size() - 1);
      const size_t a = static_cast<size_t>(distance), b = std::min(a + 1, places.size() - 1);
      const float t = distance - static_cast<float>(a), k = t * t * (3 - 2 * t);
      const Standing &p = places[a], &q = places[b];
      Standing{{p.at.x + (q.at.x - p.at.x) * k, p.at.z + (q.at.z - p.at.z) * k}, p.yaw + std::remainder(q.yaw - p.yaw, 2 * PI_F) * k, p.pitch + (q.pitch - p.pitch) * k}.take(g.you);
    }
    g.draw(), g.sound(sounds, dt), reel.add(g.read(), sounds.mixed(dt));
  }
}

// One picture from each place in --stand.
static bool stills(Game &g) {
  int k = 0;
  const std::vector<Standing> places = Standing::all(g);
  if (places.empty()) return std::fprintf(stderr, "--stand named nowhere in this station\n"), false;
  for (const Standing &s : places) {
    s.take(g.you);
    for (int i = 0; i < 2; i++) g.fresh = true, g.draw();
    auto px = g.read();
    const std::string to = std::format("{}_{:02}.png", g.options.shot, k++);
    if (!raylib::ExportImage({px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, to.c_str())) return std::fprintf(stderr, "could not write %s\n", to.c_str()), false;
  }
  return true;
}

// Everywhere a person can stand, on a grid, in the words --stand reads.
static void survey(const Game &g) {
  const FloorPlan &f = *g.floor;
  const int by = std::max(1, static_cast<int>(g.options.survey / FloorPlan::CELL));
  for (int j = by / 2; j < f.h; j += by)
    for (int i = by / 2; i < f.w; i += by) {
      const float x = f.x0 + (static_cast<float>(i) + .5f) * FloorPlan::CELL, z = f.z0 + (static_cast<float>(j) + .5f) * FloorPlan::CELL;
      if (!f.walkable(x, z)) continue;
      const size_t zone = f.zone[static_cast<size_t>(f.cell(x, z))];
      std::printf("%s %.2f %.2f\n", f.zones[zone].c_str(), x + f.shift[zone].x, -z - f.shift[zone].z);
    }
}

// The station waits while you do this.
static void type_seed(Game &g) {
  auto pressed = [](std::initializer_list<int> any) { return std::ranges::any_of(any, [](int k) { return graphics::is_key_pressed(k); }); };
  auto down = [](std::initializer_list<int> any) { return std::ranges::any_of(any, [](int k) { return graphics::is_key_down(k); }); };
  std::string &s = *g.typing;
  const bool command = down({raylib::KEY_LEFT_SUPER, raylib::KEY_RIGHT_SUPER, raylib::KEY_LEFT_CONTROL, raylib::KEY_RIGHT_CONTROL});
  for (int c; (c = testing::platform_input::get_char_pressed()) > 0;)
    if (c < 128 && !command) s = Seed::clean(s + static_cast<char>(c));
  if (const char *copied = command && pressed({raylib::KEY_V}) ? raylib::GetClipboardText() : nullptr) s = Seed::clean(copied);
  if (!s.empty() && (pressed({raylib::KEY_BACKSPACE}) || graphics::is_key_pressed_repeat(raylib::KEY_BACKSPACE))) s.pop_back();
  if (pressed({raylib::KEY_ESCAPE})) return g.typing.reset();
  if (!pressed({raylib::KEY_ENTER, raylib::KEY_KP_ENTER}) || s.empty()) return;
  g.options.seed = Seed(s);
  g.typing.reset();
  g.people(g.options.people);
}

static std::filesystem::path settings_file() { return Tape::shelf("any").parent_path().parent_path() / "settings.txt"; }

static void use_keys(Game &g, float dt) {
  if (g.feedback.open) return g.feedback.type() ? g.keep_feedback() : void();
  if (Feedback::plus() && (!g.terminal.open || g.terminal.console.input.empty())) return g.feedback.show(g.read());  // wherever you are
  if (g.terminal.open) {  // Esc closes the terminal first, wherever it is open
    g.terminal.type();
    if (!g.terminal.open && g.menu.open) {  // and the menu reads whatever was set in there
      const int keep = g.menu.at;
      g.menu.rebuild(g), g.menu.at = std::min(keep, static_cast<int>(g.menu.choices.size()) - 1);
      g.menu.pos = g.menu.ring = g.menu.ring_to = static_cast<float>(g.menu.at);
    }
    return;
  }
#ifndef SUBWAY_DEMO
  if (graphics::is_key_pressed(raylib::KEY_SLASH) && !g.typing) return g.terminal.show();
#endif
  if (g.menu.open) return g.menu.keys(g, dt);
  if (g.in_tunnel) return g.loading_keys(dt);
  if (g.typing) return type_seed(g);
  if (controls::pressed("menu") && g.riding() && (g.window || g.options.scripted || !g.options.menu.empty())) return g.menu.show(g, true);
  if (controls::pressed("practice"))
    if (Setting *practice = Setting::find("practice_mode")) practice->set(*practice > 0 ? 0.f : 1.f), Setting::save(settings_file());
  Idea::each(&More::keys, g);
  controls::edges.update(0);
  auto held = [](const char *id) { return controls::down(id) ? 1.f : 0.f; };
  float forward = held("forward") - held("back"), right = held("right") - held("left");
  raylib::Vector2 look = raylib::GetMouseDelta();
  if (g.options.scripted) look = {testing::input_injector::get_mouse_delta().x, testing::input_injector::get_mouse_delta().y};
  if (afterhours::input::is_gamepad_available(0)) {
    auto stick = [](int a) { float v = afterhours::input::get_gamepad_axis_mvt(0, static_cast<raylib::GamepadAxis>(a)); if (std::fabs(v) >= .15f) controls::last = afterhours::input::Device::Gamepad; return std::fabs(v) < .15f ? 0.f : v; };
    forward -= stick(raylib::GAMEPAD_AXIS_LEFT_Y), right += stick(raylib::GAMEPAD_AXIS_LEFT_X);
    look.x += stick(raylib::GAMEPAD_AXIS_RIGHT_X) * 900 * dt, look.y += stick(raylib::GAMEPAD_AXIS_RIGHT_Y) * 600 * dt;
  }
  look.x *= menu::look_speed_setting, look.y *= menu::look_speed_setting;  // 1 unless the player turned it, so a same-seed run is bit for bit what it was
  if ((forward != 0 || right != 0) && !g.watching) g.you.alone = false;
#ifndef SUBWAY_DEMO
  if (graphics::is_key_pressed(raylib::KEY_P) && !g.watching) g.you.alone = !g.you.alone;
#endif
  if (!g.you.alone && !g.watching) {
    g.you.yaw -= look.x * .0024f, g.you.pitch = std::clamp(g.you.pitch - look.y * .0020f, -1.2f, .7f);
    g.you.keys = {std::clamp(forward, -1.f, 1.f), std::clamp(right, -1.f, 1.f), controls::down("hurry"), g.you.keys.tap};
  }
  if (!g.watching && (controls::pressed("tap") || testing::platform_input::is_mouse_button_pressed(raylib::MOUSE_BUTTON_LEFT))) g.you.keys.tap = true;
  if (controls::pressed("again")) g.again();
  if (controls::pressed("watch")) g.watch();
  if (controls::pressed("best")) g.watch_best();
  if (controls::pressed("camera")) g.film.on = !g.film.on;
  if (controls::pressed("new_trip")) g.options.seed = Seed::any(), g.people(g.options.people);
  if (controls::pressed("seed")) {
    while (testing::platform_input::get_char_pressed() > 0) {}  // the T itself
    g.typing = "";
  }
  if (controls::pressed("boards")) g.hud.pages.now++;
#ifndef SUBWAY_DEMO
  if (graphics::is_key_pressed(raylib::KEY_H)) g.options.room = g.riding() ? "hall" : "", g.people(g.riding() ? 6000 : 0);
#endif
#ifndef SUBWAY_DEMO
  if (graphics::is_key_pressed(raylib::KEY_RIGHT_BRACKET)) g.people(std::max(1, g.crowd.count() * 3 / 2));
#endif
#ifndef SUBWAY_DEMO
  if (graphics::is_key_pressed(raylib::KEY_LEFT_BRACKET)) g.people(std::max(1, g.crowd.count() * 2 / 3));  // zero means the seed's crowd, not nobody
#endif
}

static void play(Game &g) {
  raylib::DisableCursor();
  g.window = true, g.you.alone = g.options.frames > 0;
  std::optional<Sounds> sounds;  // after the first picture, for the same reason the diagnostic waits
  float smooth = 1 / 60.f;
  int shown = 0;
  bool cursor = false;
  int rate = 240;
  std::vector<GLsync> flying;
  while (!graphics::window_should_close() && !g.quit) {
    // A trip keeps the 240 limit it has always had. The menu only needs the display's own rate, and never more than 60,
    // because drawing a station faster than the screen can show it just holds the graphics card at full load until a
    // fanless laptop gets hot. A window in the background or minimized gets a few pictures a second.
    const int refresh = raylib::GetMonitorRefreshRate(raylib::GetCurrentMonitor());
    if (raylib::IsWindowFullscreen() != (menu::fullscreen_setting > 0)) raylib::ToggleFullscreen();
    const int limit = static_cast<int>(menu::frame_limit_setting);
    const int want = !raylib::IsWindowFocused() || raylib::IsWindowMinimized() || raylib::IsWindowHidden() ? 5 : g.in_tunnel ? std::min(60, limit) : g.menu.open ? std::min({refresh > 0 ? refresh : 60, 60, limit}) : menu::vsync_setting > 0 ? std::min(limit, refresh > 0 ? refresh : limit) : limit;
    if (want != rate) raylib::SetTargetFPS(rate = want);
    // The highlight must not wait behind finished pictures.
    while (flying.size() >= static_cast<size_t>(g.menu.open ? 1 : 2)) glClientWaitSync(flying.front(), GL_SYNC_FLUSH_COMMANDS_BIT, 1000000000), glDeleteSync(flying.front()), flying.erase(flying.begin());
    float dt = std::min(graphics::get_frame_time(), .05f);
    smooth += (graphics::get_frame_time() - smooth) * .05f;
    if (g.menu.open) g.tick(dt), use_keys(g, dt); else use_keys(g, dt), g.tick(dt); g.draw();
    if (g.menu.open != cursor) cursor = g.menu.open, cursor ? raylib::EnableCursor() : raylib::DisableCursor();
    raylib::SetExitKey(raylib::KEY_NULL);  // Esc is the menu now, and the menu has a way out
    if (sounds) g.sound(*sounds, dt);
    graphics::begin_drawing();
    glBindFramebuffer(GL_READ_FRAMEBUFFER, g.film.out.read), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, 0);
    glBlitFramebuffer(0, 0, g.film.out.w, g.film.out.h, 0, 0, graphics::get_render_width(), graphics::get_render_height(), GL_COLOR_BUFFER_BIT, GL_LINEAR);
    glViewport(0, 0, graphics::get_render_width(), graphics::get_render_height());
    glBindFramebuffer(GL_FRAMEBUFFER, 0), glUseProgram(0), glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    if (!g.riding()) draw_text(std::format("{:.0f} fps   {} people, {} on screen", 1 / smooth, g.crowd.count(), g.view.drawn).c_str(), 14, 12, 20, Color{255, 255, 255, 220});
    // No more than two pictures wait on the graphics card, the way the test loop in e2e.h does it.
    flying.push_back(glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0));
    graphics::end_drawing();
    if (!sounds) {
      g.loading_audio(), sounds.emplace(false, g.loading != nullptr), g.live_sounds = &*sounds;
      if (g.options.mute || g.options.frames) raylib::SetMasterVolume(0);
    }
    if (++shown == g.options.frames) {
      graphics::take_screenshot("window.png");
      std::printf("%d frames, %.0f fps\n", shown, 1 / smooth);
      break;
    }
  }
}


#include "ghosts.h"
#include "clip.h"
#include "all_more.h"
#include "loading.h"
#include "commands.h"
#include "e2e.h"

// A script finishes trips, types names and turns settings, and none of that is ever done to the player's own. It always gets a
// fresh folder of its own, the way Cartographer's do. A folder somebody gave it kept the last run's learned keys and finished
// ways, so the same picture test showed different hints the second time it ran.
int main(int argc, char **argv) {
  loading_times::began();
  loading_times::mark("main");
  // Before demo setup asks where support lives, or a script's log and records land with the player's.
  const std::filesystem::path borrowed = testing::should_run_e2e(argc, argv) ? paths::a_home_for_tests() : "";
#ifdef SUBWAY_DEMO
  demo::setup(argv[0]);
#endif
  Options o = read_options(argc, argv);
  bool quiet = o.loading_times || o.scripted || o.bench || o.survey > 0 || !o.shot.empty() || !o.record.empty();
  o.ride = !o.no_ride && (o.loading_times || !quiet) && !o.scripted && o.room != "hall" && !o.perfect && !o.best && o.keys.empty() && !o.bench;
  controls::file = settings_file().parent_path() / "controls.txt";  // a script has a home of its own, so what it changes stays there
  if (!quiet) controls::load(controls::file);
  if (!quiet) Setting::load(settings_file()), menu::reconcile_modifiers();  // a test or a picture is the same for everybody
  for (const std::string &s : o.set) {
    const size_t is = s.find('=');
    Setting *it = Setting::find(s.substr(0, is));
    if (!it) bad_option("no setting called " + s.substr(0, is));
    it->set(is == std::string::npos ? 1.f : number_option<float>("--set " + s.substr(0, is), s.substr(is + 1), -1e9f, 1e9f));
  }
  loading_times::mark("options and settings done");
  graphics::Config cfg;
  cfg.display = quiet ? graphics::DisplayMode::Headless : graphics::DisplayMode::Windowed;
  cfg.width = quiet ? 64 : 1280, cfg.height = quiet ? 64 : 720, cfg.title = "Subway Speedrun", cfg.target_fps = 240, cfg.enable_msaa = false;
  graphics::set_trace_log_level(raylib::LOG_WARNING);
  { loading_times::Span timed("graphics init"); if (!graphics::init(cfg)) return log_error("could not start graphics"), 1; }
  loading_times::mark("window open");
  int failed = 0;
  {
    Game g(o);
    loading_times::mark("game built");
    Commands commands{g};
    commands.add();
    if (!o.menu.empty() || (o.loading_times && !o.seed_asked) || (!quiet && !o.seed_asked && !o.perfect && !o.best && !o.bench && o.keys.empty() && o.room != "hall")) { loading_times::Span timed("menu show"); g.menu.show(g, false); }
    if (o.loading_times) return loading_times_run(g);
    if (o.scripted) failed = play_scripts(g, argc, argv);
    if (o.survey > 0) return survey(g), 0;
    if (o.perfect) g.learn(true), g.watch();
    if (o.best) g.learn(true), g.watch_best();
    if (o.bench) bench(g);
    if (!o.shot.empty()) {
      bool over = false;
      for (float t = 0; t < o.at; t += 1 / 60.f) {
        int before = g.you.hits;
        g.tick(1 / 60.f);
        if (g.you.hits > before) std::printf("hit at %.1f s\n", t);
        if (g.riding() && g.trip.state >= Trip::MADE_IT && !over) over = true, std::printf("finished in %.1f s, shortest way %.1f s, %d hits, %s\n", g.trip.time, g.trip.best, g.you.hits, g.trip.state == Trip::MADE_IT ? g.trip.missed ? "missed the first one" : "made it" : "wrong train");
      }
      if (!o.stand.empty()) failed |= !stills(g);
      else {
        g.draw(), g.tick(1 / 60.f), g.draw();
        auto px = g.read();
        if (!raylib::ExportImage({px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, o.shot.c_str())) std::fprintf(stderr, "could not write %s\n", o.shot.c_str()), failed = 1;
        else std::printf("%s: %d people, %d on screen, %ld triangles, hit %d times\n", o.shot.c_str(), g.crowd.count(), g.view.drawn, g.view.triangles, g.you.hits);
      }
    }
    if (!o.record.empty()) record(g);
    if (!quiet) play(g);
  }
  graphics::shutdown();
  if (std::error_code gone; !borrowed.empty()) std::filesystem::remove_all(borrowed, gone);
  return failed;
}

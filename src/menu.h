#pragma once
// The main menu: what can be picked, where you are in it, and the keys. It knows nothing about how it looks.
// A look is a file of its own in src/menus. It registers itself the way an idea in src/more does, and it gets
// the choices, which one you are on and how long since that changed, the page, the size of the picture, and the
// Game. The station keeps running behind the menu, so a look can put its own camera in it, or show only itself.
#include "modes.h"
#include "daily.h"
#include "trips.h"

#include <ctime>
#include <map>
#include <optional>

struct Game;

namespace menu {

using Ink = raylib::Color;
using Dot = raylib::Vector2;

inline float clamp01(float t) { return std::clamp(t, 0.f, 1.f); }
inline float smooth(float t) { t = clamp01(t); return t * t * (3 - 2 * t); }
inline float ease_out(float t) { t = clamp01(t); return 1 - (1 - t) * (1 - t) * (1 - t); }
inline float ease_in_out(float t) { t = clamp01(t); return t < .5f ? 4 * t * t * t : 1 - std::pow(-2 * t + 2, 3.f) / 2; }
// Past the mark a little, then back. For a thing with some weight in it.
inline float back_out(float t, float over = 1.4f) { t = clamp01(t) - 1; return 1 + t * t * ((over + 1) * t + over); }
inline float share(int i) { return static_cast<float>(Crowd::scramble(static_cast<uint32_t>(i * 2654435761u + 97)) >> 8) / 16777216.f; }
inline Ink mix(Ink a, Ink b, float t) {
  t = clamp01(t);
  auto one = [t](unsigned char x, unsigned char y) { return static_cast<unsigned char>(static_cast<float>(x) + (static_cast<float>(y) - static_cast<float>(x)) * t); };
  return {one(a.r, b.r), one(a.g, b.g), one(a.b, b.b), one(a.a, b.a)};
}
// The menu's colours, in one place. Dim means you can't use this right now, and nothing else:
// everything you can pick or need to read is white, and smaller is enough to make a thing second.
namespace ink {
inline constexpr Ink usable{244, 244, 242, 255};     // every row, value and arrow that does something
inline constexpr Ink second{220, 222, 220, 255};     // group names and the small words beside a row, near white
inline constexpr Ink unavailable{126, 128, 126, 255}; // an arrow at the end of its range, a row that does nothing now
inline constexpr Ink picked{12, 12, 14, 255};        // all the text on the white picked row
inline constexpr Ink alert{226, 62, 48, 255};
inline constexpr Ink yellow{252, 204, 10, 255};
inline Ink on_row(Ink colour, float close_by) { return mix(colour, picked, close_by); }
}  // namespace ink
inline Ink alpha(Ink c, float t) { c.a = static_cast<unsigned char>(std::clamp(static_cast<float>(c.a) * t, 0.f, 255.f)); return c; }
inline Dot between(Dot a, Dot b, float t) { return {a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t}; }
// A point inside a four cornered shape, s across and t down. The corners go round from the top left.
inline Dot in_quad(const std::array<Dot, 4> &q, float s, float t) { return between(between(q[0], q[1], s), between(q[3], q[2], s), t); }
inline std::string upper(std::string s) {
  for (char &c : s)
    if (c >= 'a' && c <= 'z') c = static_cast<char>(c - 'a' + 'A');
  return s;
}
inline std::string lower(std::string s) {
  for (char &c : s)
    if (c >= 'A' && c <= 'Z') c = static_cast<char>(c - 'A' + 'a');
  return s;
}

// Which look the menu wears, by the number the look gave itself, so adding a look never moves another one.
inline Setting look_setting{"menu", "How the main menu looks", 0, 0, 99};
// Which station new trips are in: 0 any of the three, and then the stations in Seed::STATIONS order.
inline Setting station_setting{"station", "Which station new trips are in", 0, 0, static_cast<float>(Seed::STATIONS.size())};
// The two things every player looks for, which had no setting at all. Both start at 1, which is exactly the
// game as it was: a film, a test and a same-seed run come out no different until somebody turns one.
inline Setting volume_setting{"volume", "How loud everything is together", .5f, 0, 1};
inline Setting look_speed_setting{"look_speed", "How fast the mouse and controller turn your head", 1, .2f, 2.2f};
// How much of the walking is in the camera. It is an amount, so the terminal can say any of it, but the
// row offers the four a player means, and it starts at 1, which is the picture as it was.
inline Setting fullscreen_setting{"fullscreen", "Full screen", 0};
inline Setting vsync_setting{"vsync", "V-sync", 1};
inline Setting frame_limit_setting{"frame_limit", "Frame rate limit", 240, 60, 1000};
inline Setting fov_setting{"fov", "Field of view", 86, 70, 110};
inline Setting sharpness_setting{"sharpness", "Picture sharpness", 2, 0, 2};  // Low, Medium, High
inline Setting steps_in_camera_setting{"steps_in_camera", "How much the camera moves with your steps", 1, 0, 2};
inline constexpr std::array<std::pair<float, const char *>, 4> STEP_AMOUNTS{{{0.f, "None"}, {.5f, "A little"}, {1.f, "Normal"}, {2.f, "More"}}};
inline std::string station_short(const std::string &id) { return id == "times_sq" ? "Times Sq" : id == "union_sq" ? "Union Sq" : id == "fulton_st" ? "Fulton St" : id; }

// What belongs to the player. The station's hundred switches stay in the terminal, where `set NAME` still reaches every one.
struct PersonalSetting { const char *name, *label, *detail; };
// Four more of the player's own, on a page behind one row.
inline const std::array<PersonalSetting, 5> &accessibility_settings() {
  static constexpr std::array<PersonalSetting, 5> all{{
      {"sound_captions", "Captions for sounds", ""},
      {"colorblind", "Colorblind colors", "Blue and orange splits, with a shape as well as a color"},
      {"keys_on_screen", "Keys on screen", ""},
      {"first_run_keys", "First-trip hints", ""},
      {"flickering_lights", "Flickering lights", ""},
  }};
  return all;
}


// Every circle on Play, modes first. A mode keeps its own records; one that changes the crowd
// doesn't count at all, and weather and noon count as before.
struct Modifier { std::string id, label, about; Ink color; const modes::Mode *mode = nullptr; const char *group = ""; bool counts = true; };
inline std::vector<Modifier> all_modifiers() {
  std::vector<Modifier> out;
  for (const modes::Mode *m : modes::modifiers()) out.push_back({m->id, m->label, m->id == "trip_after_trip" ? "Five trips in the same station, on one clock, for one total time." : m->id == "walk_only" ? "Shift does nothing, and nobody else hurries either." : "Every board, plate and arrival clock is blank. You find your train from the tile, the columns and what you remember.", m->color, m, ""});
  out.insert(out.end(), {
      {"rush_hour", "Rush hour", "About three times as many people, all in a hurry.", {0, 57, 166, 255}, nullptr, "time", false},
      {"three_in_the_morning", "Three in the morning", "Nearly nobody around, and other trains a long time coming.", {185, 51, 173, 255}, nullptr, "time", false},
      {"train_unloading", "A train empties", "A full train empties in front of you as your doors open.", {108, 190, 69, 255}, nullptr, "", false},
      {"sudden_stop", "Somebody stops", "Somebody ahead of you stops dead and looks round.", {153, 102, 51, 255}, nullptr, "", false},
      {"wall_of_three", "Three friends", "Three friends walk in front of you abreast, taking up the whole way.", {0, 173, 208, 255}, nullptr, "", false},
      {"rain_at_night", "Rain at night", "Rain outside, signs shining back from the wet pavement.", {0, 57, 166, 255}, nullptr, "weather"},
      {"snow_storm", "Snow storm", "The air outside is white, and the steps hold snow.", {128, 129, 131, 255}, nullptr, "weather"},
      {"any_train_there", "Any train that goes there", "Every train whose sign shows your destination counts, not only the letter you were told.", {238, 53, 46, 255}, nullptr, "", false},
      {"noon", "Noon", "The street is flat and bright, and your eyes need a moment either way at the top of the stairs.", {252, 180, 10, 255}, nullptr, "time"},
  });
  std::ranges::stable_sort(out, {}, [](const Modifier &m) { return std::string(m.group) == "time" ? 0 : std::string(m.group) == "weather" ? 1 : 2; });
  return out;
}
inline bool modifier_on(const Modifier &m) { if (m.mode) return modes::on(*m.mode); const Setting *s = Setting::find(m.id); return s && *s > 0; }
inline bool modifiers_clash(const Modifier &a, const Modifier &b) {
  if (a.id == b.id) return false;
  if (*a.group && std::string(a.group) == b.group) return true;
  auto pair = [&](const char *x, const char *y) { return (a.id == x && b.id == y) || (a.id == y && b.id == x); };
  return pair("rain_at_night", "noon") || pair("walk_only", "rush_hour");
}
inline void modifier_set(const Modifier &m, bool on) {
  if (m.mode) { if (modes::on(*m.mode) != on) modes::toggle(*m.mode); }
  else if (Setting *s = Setting::find(m.id)) s->set(on ? 1.f : 0.f);
}
inline void modifier_toggle(const std::vector<Modifier> &every, size_t at) {
  const bool lighting = !modifier_on(every[at]);
  if (lighting) for (const Modifier &m : every) if (modifiers_clash(every[at], m)) modifier_set(m, false);
  modifier_set(every[at], lighting);
}
inline std::string modifier_instead(const std::vector<Modifier> &every, const Modifier &m) {
  std::vector<std::string> names;
  for (const Modifier &o : every) if (modifiers_clash(m, o)) names.push_back(o.label == "Walking only" ? "Walk only" : o.label);
  if (names.empty()) return "";
  std::string out = "Instead of ";
  for (size_t i = 0; i < names.size(); i++) out += (i ? i + 1 == names.size() ? " and " : ", " : "") + names[i];
  return out + ".";
}
inline void reconcile_modifiers() {
  const auto every = all_modifiers();
  for (size_t i = 0; i < every.size(); i++) if (modifier_on(every[i])) for (size_t j = i + 1; j < every.size(); j++) if (modifiers_clash(every[i], every[j])) modifier_set(every[j], false);
}

struct Canvas;
struct Menu;
struct Look;
inline std::vector<const Look *> &looks();

struct Choice {
  enum Kind { None, Continue, Play, Today, GoSeed, GoTrips, GoSettings, Quit, Back, StartSeed, ModeRow, StationRow, LookRow, CameraRow, SettingRow, TripRow, DailyRow, GoAccessibility, GoSound, GoCamera, GoGhosts, GoPlan, GoGraphics, GoPlay, NextTripRow, PracticeRow, GoControls, ControlRow };
  Kind kind = None;
  std::string id, label, detail, value;
  int index = -1;              // which setting, for a setting
  std::string seed, medal, station;  // station: which one this seed is in, small     // and what was done on it, for a best time
  float seconds = 0;
  std::string section;   // a heading the look draws before this row, when a group starts here
  bool changed = false;  // not how the game came, so the look can let it stand out
  bool turns() const { return kind == StationRow || kind == CameraRow || kind == SettingRow || kind == NextTripRow || kind == PracticeRow; }
};

struct Noise {
  enum Kind { Move, Pick, Start, Back, Denied, Turn, Type } kind;
  int at = 0;
};

// One look for the menu. Any of the three turns can be left out, and without its file the menu is what it was.
struct Look {
  std::string name, title;
  int number = 0;
  bool station = false;        // the real station is drawn behind it, from wherever camera puts you
  float station_sound = 0;     // how much of the crowd and the trains you hear
  float stiff = 190, damp = 24;
  std::function<void(Game &, Menu &, View &, Zones &)> camera{};
  std::function<void(Game &, Menu &, Canvas &)> draw{};
  std::function<void(Game &, Menu &, Sounds &, float)> sound{};  // it makes its own sounds out of m.noises, and any noise of its own that goes on
};

struct Menu {
  enum Page { Main, Daily, SeedPage, YourTrips, Settings, Accessibility, SoundPage, CameraPage, GhostsPage, PlanPage, GraphicsPage, PlayPage, Controls };
  bool open = false;
  Page page = Main, was_page = Main;
  std::vector<Choice> choices;
  int at = 0, was_at = 0, picked_at = -1;
  // Where the picking is shown, on a spring, so a look with some weight in it can lag behind the keys without
  // ever answering late: at changes the frame you press, and pos catches up. ring counts on past the end of the
  // main page, for a look that goes round instead of coming back.
  float pos = 0, vel = 0, ring = 0, ring_vel = 0, ring_to = 0;
  float time = 0, moved = -9, turned = 0, picked = -9, opened = 0;
  int modifier_at = 0;
  bool modifiers_open = true;  // which circle the picking is on               // which group of the station's settings is open, on the group page
  std::string typed, wanted, shown_day;  // the seed so far, the look --menu asked for, and the day on the page, so midnight rebuilds it under you
  struct Ride { std::string seed, from, to; float since = 0; };
  std::optional<Ride> riding;  // on the train to the other station, while it is found
  std::optional<Run> held;     // the trip waiting behind the menu, exactly as it was
  std::vector<Noise> noises;
  View view;                   // where the station was seen from this picture
  bool have_view = false;
  const modes::Mode *mode_here = nullptr;
  std::string seed_here;  // the trip behind the menu, for rows that depend on it
  Dot mouse{-9999, -9999};
  bool mouse_moved = false;
  float mouse_last = -9;  // one sound for a movement of the mouse, not one for every row
  // Your trips, loaded when the page is first opened and forgotten when the menu is. A station
  // page can open it for one station and say where Esc goes back to.
  std::string trips_station;  // empty is all of them, otherwise a Seed::STATIONS id
  Page trips_return = Main;
  int waiting_key = -1;
  std::string refused;
  int refused_at = -1;
  float refused_time = -9;
  struct TripPage {
    struct One {
      std::string seed, station, where, medal, mode;
      float best = 0;
      trips::History history;
      int ways_made = 0, ways = 0;
    };
    bool loaded = false;
    std::string for_station;
    std::vector<One> trips;
  } trips_page;

  float since_move() const { return time - moved; }
  float since_page() const { return time - turned; }
  const Choice &here() const { return choices[static_cast<size_t>(std::clamp(at, 0, static_cast<int>(choices.size()) - 1))]; }
  bool paused() const { return held.has_value(); }
  // The first row of a list this many rows tall, moving smoothly rather than a page at a time.
  float scroll(int showing) const { return std::clamp(pos - static_cast<float>(showing - 1) / 2, 0.f, std::max(0.f, static_cast<float>(choices.size()) - static_cast<float>(showing))); }
  static const char *page_name(Page p) { return p == Main ? "Main menu" : p == Daily ? "Today's trip" : p == SeedPage ? "Seed" : p == YourTrips ? "Your trips" : p == Settings ? "Settings" : p == Accessibility ? "Accessibility" : p == PlayPage ? "Play" : p == PlanPage ? "Plan a trip" : p == GraphicsPage ? "Graphics" : p == Controls ? "Controls" : p == CameraPage ? "Camera" : p == GhostsPage ? "Game" : "Sound"; }
  // What this page is called, which on a group page is the group's own name. A look that only knows the
  // pages still gets a sensible name from page_name.
  std::string title() const { return page_name(page); }

  struct Hit { int at; float x, y, w, h; int circle = -1; };
  std::vector<Hit> hits;
  struct Slider { int at; float x, y, w, h; };
  std::vector<Slider> sliders;  // where the last picture put each amount, for dragging
  int dragging = -1, drag_step = -999;       // where the last picture put the choices, for the mouse
  std::map<std::pair<bool, int>, raylib::Font> fonts;
  std::map<std::string, raylib::RenderTexture2D> layers;
  std::optional<Run> ambient;
  float stick_wait = 0;
  Dot mouse_was{-9999, -9999};

  const struct Look &look() const;

  bool newcomer = false;  // a script asked for somebody who has never played
  template <class G> void show(G &g, bool pause) {
    if (open) return;
    if (pause && g.options.first_trip) {  // finished it or left it: either way Play is ordinary from now on
      const auto marker = Tape::shelf("any").parent_path().parent_path() / "first_trip.txt";
      std::error_code failed; std::filesystem::create_directories(marker.parent_path(), failed);
      std::ofstream(marker) << "done\n";  // the trip itself keeps its 90 seconds, so Continue and R are still that trip
    }
    wanted = g.options.menu;
    held = pause ? std::optional<Run>(static_cast<Run &>(g)) : std::nullopt;
    ambient = g.opening;
    open = true, page = was_page = Main, at = was_at = 0, pos = ring = ring_to = 0, vel = ring_vel = 0;
    opened = turned = time, moved = time - 9, modifier_at = 0, typed.clear(), hits.clear(), have_view = false, trips_page = {}, trips_station.clear(), trips_return = Main;
    g.you.keys = {}, g.fresh = true;
    rebuild(g);
  }
  template <class G> void hide(G &g) { open = false, have_view = false, g.fresh = true; }

  template <class G> void rebuild(G &g) {
    seed_here = g.options.seed.name, mode_here = &g.mode();
    choices.clear();
    if (page == Main) {
      if (held && held->trip.state < Trip::MADE_IT) choices.push_back({Choice::Continue, "continue", "Continue", "", Hud::timer(std::max(0.f, g.mode_state.mode().chains ? g.mode_state.clock(held->trip) : held->trip.lasted()))});
      choices.push_back({Choice::GoPlay, "play", "Play", "", ""});
      choices.push_back({Choice::GoTrips, "trips", "Your trips", "", ""});
      choices.push_back({Choice::GoSettings, "settings", "Settings", "", ""});
      choices.push_back({Choice::Quit, "quit", "Quit", "", ""});
    } else if (page == PlayPage) {
      const daily::Date date = daily::today();
      Choice day{Choice::Today, "today", std::format("Today's trip #{}", date.number()), "", ""};
      day.station = Seed(date.trip_seed()).station();
      choices.push_back(day);
      choices.push_back({Choice::GoPlan, "plan", "Plan a trip", "", ""});
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == PlanPage) {
      choices.push_back({Choice::Play, "play", "Start", "", ""});
      Choice station{Choice::StationRow, "station", "Station", "", station_setting == 0 ? "Any" : station_short(Seed::STATIONS[static_cast<size_t>(station_setting) - 1])};
      station.changed = station_setting > 0;
      choices.push_back(station);
      choices.push_back({Choice::GoSeed, "seed", "Seed", "", ""});
      choices.push_back({Choice::ModeRow, "modes", "Modifiers", "", ""});
      if (modes::practice()) choices.push_back({Choice::PracticeRow, "practice", "Practice", "", *modes::practice() > 0 ? "On" : "Off"});
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == Daily) {
      for (daily::Date date = daily::today(); date >= daily::Date::first(); date = date - 1) {
        const daily::Result *r = daily::kept(date);
        Choice c{Choice::DailyRow, "daily:" + date.seed(), std::format("{}{}  {}", date == daily::today() ? "Today " : "", std::format("#{}", date.number()), date.said()), "", r && r->counted() && r->over() ? daily::short_result(*r) : r && r->practice ? Hud::timer(r->practice) : ""};
        c.seed = date.trip_seed(), c.station = station_short(Seed(date.trip_seed()).station());
        if (choices.size() == 1) c.section = "Earlier days";
        choices.push_back(c);
      }
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == SeedPage) {
      choices.push_back({Choice::StartSeed, "start", typed.empty() ? "Start the trip" : "Start at " + station_short(Seed(typed).station()), "", typed});  // a seed keeps its own station, so the row says which
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == YourTrips) {
      load_trips(g);
      for (size_t i = 0; i < trips_page.trips.size(); i++) {
        const auto &one = trips_page.trips[i];
        Choice c{Choice::TripRow, "trip:" + one.mode + ":" + one.seed, one.seed, one.where, Hud::timer(one.best), static_cast<int>(i)};
        c.seed = one.seed, c.medal = one.medal, c.seconds = one.best, c.station = station_short(one.station);
        choices.push_back(std::move(c));
      }
      if (choices.empty()) choices.push_back({Choice::None, "none", "No trips yet", "", ""});
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == Accessibility) {
      for (const PersonalSetting &p : accessibility_settings())
        if (const Setting *s = Setting::find(p.name)) setting_row(*s, p.label, p.detail);
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == SoundPage) {
      if (const Setting *one = Setting::find("volume")) setting_row(*one, "Everything", "");
      for (auto [name, label] : {std::pair{"crowd_volume", "Crowd"}, {"train_volume", "Trains"}, {"your_volume", "You"}})
        if (const Setting *one = Setting::find(name)) setting_row(*one, label, "");
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == CameraPage) {
      if (const Setting *one = Setting::find("look_speed")) setting_row(*one, "Look speed", "");
      Choice camera{Choice::CameraRow, "camera", "Camera effects", "", g.film.on ? "On" : "Off"};
      camera.changed = !g.film.on;
      choices.push_back(camera);
      setting_row(steps_in_camera_setting, "Camera bob", "");
      for (auto [name, label] : {std::pair{"car_sway", "Car sway"}, {"breath_line", "Out of breath"}, {"moving_smear", "People smear"}})
        if (const Setting *one = Setting::find(name)) setting_row(*one, label, "");
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == GhostsPage) {
      for (auto [name, label] : {std::pair{"best_ghost", "Your ghost"}, {"friends_ghost", "Their ghosts"}})
        if (const Setting *one = Setting::find(name)) setting_row(*one, label, "");
      const Setting *itself = Setting::find("ride_by_itself");
      choices.push_back({Choice::NextTripRow, "next_trip", "Next trip starts", "", itself && *itself > 0 ? "Right away" : "When I'm ready"});
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == GraphicsPage) {
      setting_row(fullscreen_setting, "Full screen", "");
      setting_row(vsync_setting, "V-sync", "");
      setting_row(frame_limit_setting, "Frame rate limit", "");
      setting_row(fov_setting, "FOV", "");
      setting_row(sharpness_setting, "Picture sharpness", "");
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == Settings) {
      // A short list of big rows. Each opens a small page, apart from Next trip, which is one value.
      choices.push_back({Choice::GoSound, "sound", "Sound", "", ""});  // a folder shows no value
      choices.push_back({Choice::GoCamera, "camera_page", "Camera", "", ""});
      choices.push_back({Choice::GoGhosts, "ghosts", "Game", "", ""});
      choices.push_back({Choice::GoControls, "controls", "Controls", "", ""});
      choices.push_back({Choice::GoAccessibility, "accessibility", "Accessibility", "", ""});
      choices.push_back({Choice::GoGraphics, "graphics", "Graphics", "", ""});
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    } else if (page == Controls) {
      for (size_t i = 0; i < controls::all().size(); i++) {
        auto &a = controls::all()[i];
        const std::string pad = controls::button_of(a);
        Choice c{Choice::ControlRow, "control:" + std::string(a.id), a.label, "", (waiting_key == static_cast<int>(i) ? std::string("Press a key") : refused_at == static_cast<int>(i) && !refused.empty() && time - refused_time < 2 ? refused : controls::short_key_name(controls::key_of(a))) + (pad.empty() ? "" : "   " + pad), static_cast<int>(i)};
        static const std::map<std::string, const char *> SECTIONS{{"forward", "Walking"}, {"again", "The trip"}, {"practice", "Practice"}, {"replay_back", "Watching a run"}, {"camera", "The screen"}};
        if (auto it = SECTIONS.find(a.id); it != SECTIONS.end()) c.section = it->second;
        choices.push_back(c);
      }
      choices.push_back({Choice::Back, "back", "Back", "", ""});
    }
    at = 0;
    pos = ring = ring_to = static_cast<float>(at), vel = ring_vel = 0;
  }

  // The time and the picture behind it. The crowd and the trains carry on while nobody plays, and a trip held
  // behind the menu does not move at all, so Continue gives it back exactly as it was.
  template <class G> void tick(G &g, float dt) {
    time += dt;
    const Look &l = look();
    for (float left = dt; left > 0;) {  // in small pieces, so the spring is the same at any frame rate
      const float h = std::min(left, 1 / 240.f);
      left -= h;
      vel += (l.stiff * (static_cast<float>(at) - pos) - l.damp * vel) * h, pos += vel * h;
      ring_vel += (l.stiff * (ring_to - ring) - l.damp * ring_vel) * h, ring += ring_vel * h;
    }
    if (!open) return;
    if (shown_day != daily::today().seed()) {  // the new day, whether anybody pressed anything or not
      shown_day = daily::today().seed();
      if (page == Main || page == PlayPage || page == Daily) rebuild(g);
    }
    if (riding && time - riding->since > 1.15f) {
      const std::string seed = riding->seed;
      riding.reset(), g.options.seed = Seed(seed), g.options.room.clear(), held.reset();
      hide(g);
      g.people(g.options.people);  // the other station, found while the ride was on the screen
      return;
    }
    g.behind += dt;
    while (g.behind >= Player::STEP) {
      g.behind -= Player::STEP, g.you.keys = {};
      g.step(g.cores);
    }
    if (ambient && g.trip.clock > 360) static_cast<Run &>(g) = *ambient, g.fresh = true, g.behind = 0;
  }

  template <class G> void keys(G &g, float dt);
  template <class G> void draw(G &g);
  template <class G> void sound(G &g, Sounds &s, float dt);

  void setting_row(const Setting &s, std::string label, std::string detail) {
    if (s.part) return;
    const int i = static_cast<int>(std::ranges::find(Setting::all(), &s) - Setting::all().begin());
    const bool ghost = s.name == "best_ghost" || s.name == "friends_ghost";
    const bool locked = ghost && mode_here && (mode_here->chains || !modes::finished(*mode_here, seed_here));
    Choice c{Choice::SettingRow, "setting:" + s.name, std::move(label), std::move(detail), locked ? mode_here->chains ? "One trip only" : "After you finish" : amount(s), i};
    c.changed = !locked && static_cast<float>(s) != s.usual;
    choices.push_back(c);
  }
  // The sound runs from nothing to full, so it has a switch's range without being one.
  static bool switch_only(const Setting &s) { return &s != &volume_setting && s.low == 0 && s.high == 1 && (s.usual == 0 || s.usual == 1); }
  // An amount the way a player reads it: the sound and the look in percent, never 0.83.
  // Which of the four named amounts a value is nearest to. The row only ever sets one of the four, and a
  // number from the terminal reads as the one it is closest to.
  static int step_amount(float v) {
    int best = 0;
    for (size_t i = 1; i < STEP_AMOUNTS.size(); i++)
      if (std::fabs(STEP_AMOUNTS[i].first - v) < std::fabs(STEP_AMOUNTS[static_cast<size_t>(best)].first - v)) best = static_cast<int>(i);
    return best;
  }
  static std::string amount(const Setting &s) {
    if (&s == &frame_limit_setting) return s > 240 ? "No limit" : std::format("{}", static_cast<int>(s));
    if (&s == &sharpness_setting) return std::array{"Low", "Medium", "High"}[static_cast<size_t>(std::clamp(static_cast<int>(s), 0, 2))];
    if (&s == &steps_in_camera_setting) return STEP_AMOUNTS[static_cast<size_t>(step_amount(static_cast<float>(s)))].second;
    if (&s == &volume_setting || &s == &look_speed_setting || s.name.ends_with("_volume")) return std::format("{}%", std::lround(static_cast<float>(s) * 100));
    return switch_only(s) ? (s > 0 ? "On" : "Off") : std::format("{:.2g}", static_cast<float>(s));
  }

private:
  std::map<std::string, std::shared_ptr<FloorPlan>> plans;
  template <class G> const FloorPlan *plan_for(G &g, const std::string &station) {
    if (g.station && g.station->name == station) return g.floor;
    auto [it, fresh] = plans.try_emplace(station);
    if (fresh) it->second = std::make_shared<FloorPlan>(FloorPlan::read("resources/rooms/" + station + ".plan"));
    return it->second.get();
  }
  template <class G> void load_trips(G &g);  // in menus/your_trips.h, with the page it feeds
};

// Drawing a look. The looks are drawn for a wide picture 1080 tall, so a narrow window scales that whole picture
// down and centres it, rather than cutting the sides off. A look over the real station keeps the station's shape.
struct Canvas {
  Menu &m;
  const gpu::Target *out;
  float u, w, h, oy;
  bool lens = true;

  Canvas(Menu &menu_, const gpu::Target *target)
      : m(menu_), out(target), u(std::min(static_cast<float>(target->h) / 1080.f, static_cast<float>(target->w) / (menu_.look().station ? 1280.f : 1920.f))),
        w(static_cast<float>(target->w) / u), h(menu_.look().station ? static_cast<float>(target->h) / u : 1080.f), oy((static_cast<float>(target->h) - h * u) / 2) {}
  float Y(float y) const { return oy + y * u; }

  // Letters are read at about the size they are drawn, so big type stays crisp and small type stays even.
  raylib::Font font(bool bold, float size) {
    const float dots = size * u;
    const int read = dots <= 46 ? 64 : dots <= 100 ? 128 : dots <= 210 ? 256 : dots <= 400 ? 448 : 640;
    auto [it, fresh] = m.fonts.try_emplace(std::pair{bold, read});
    if (fresh) {
      it->second = raylib::LoadFontEx(bold ? "resources/fonts/LiberationSans-Bold.ttf" : "resources/fonts/LiberationSans-Regular.ttf", read, nullptr, 0);
      raylib::GenTextureMipmaps(&it->second.texture);
      raylib::SetTextureFilter(it->second.texture, raylib::TEXTURE_FILTER_TRILINEAR);
    }
    return it->second;
  }
  float wide(const std::string &s, float size, bool bold = true, float tracking = 0) { return s.empty() ? 0.f : raylib::MeasureTextEx(font(bold, size), s.c_str(), size * u, tracking * u).x / u; }
  // y is the top of the line, the way raylib has it. align: 0 left, 1 middle, 2 right.
  float text(const std::string &was, float x, float y, float size, Ink c, bool bold = true, float tracking = 0, int align = 0) {
    const std::string &s = was;
    if (s.empty() || c.a == 0) return 0;
    const float across = wide(s, size, bold, tracking);
    x -= align == 1 ? across / 2 : align == 2 ? across : 0.f;
    raylib::DrawTextEx(font(bold, size), s.c_str(), {x * u, Y(y)}, size * u, tracking * u, c);
    if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(s);
    return across;
  }
  void text_turned(const std::string &s, Dot at, float size, Ink c, float turn, bool bold = true, float tracking = 0, int align = 1) {
    if (s.empty() || c.a == 0) return;
    const float across = wide(s, size, bold, tracking), from = align == 1 ? across / 2 : align == 2 ? across : 0.f;
    raylib::DrawTextPro(font(bold, size), s.c_str(), {at.x * u, Y(at.y)}, {from * u, size * u / 2}, turn, size * u, tracking * u, c);
    if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(s);
  }
  float fits(const std::string &s, float size, float room, bool bold = true, float tracking = 0) {
    while (size > 10 && wide(s, size, bold, tracking) > room) size -= 2;
    return size;
  }
  // How wide some words are, in capitals, which is what warp measures in.
  float capitals(const std::string &s, bool bold = true, float tracking = 0) {
    const raylib::Font f = font(bold, 256);
    const float tall = f.recs[raylib::GetGlyphIndex(f, 'H')].height;
    float n = 0;
    for (char ch : s) n += static_cast<float>(f.glyphs[raylib::GetGlyphIndex(f, ch)].advanceX) / tall + tracking;
    return n;
  }
  // Letters laid on something that is not flat to the picture: a road going away, a sign over a platform, a
  // stair riser. put says where a point is, across in capitals from the left of the words and up in capitals
  // from the line they stand on.
  template <class Put> void warp(const std::string &s, Ink c, bool bold, Put put, float tracking = 0, int pieces = 6) {
    if (s.empty() || c.a == 0) return;
    const raylib::Font f = font(bold, 448);
    const int cap = raylib::GetGlyphIndex(f, 'H');
    const float tall = f.recs[cap].height, base = static_cast<float>(f.glyphs[cap].offsetY) + tall, pad = static_cast<float>(f.glyphPadding), tw = static_cast<float>(f.texture.width), th = static_cast<float>(f.texture.height);
    float x = 0;
    raylib::rlSetTexture(f.texture.id), raylib::rlBegin(RL_QUADS), raylib::rlColor4ub(c.r, c.g, c.b, c.a);
    for (char ch : s) {
      const int g = raylib::GetGlyphIndex(f, ch);
      const raylib::Rectangle r = f.recs[g];
      const float l = x + static_cast<float>(f.glyphs[g].offsetX) - pad, top = static_cast<float>(f.glyphs[g].offsetY) - pad, gw = r.width + 2 * pad, gh = r.height + 2 * pad;
      if (ch != ' ')
        for (int i = 0; i < pieces; i++)
          for (auto [a, b] : {std::pair{0, 0}, {0, 1}, {1, 1}, {1, 0}}) {
            const float s_ = static_cast<float>(i + a) / static_cast<float>(pieces), t = static_cast<float>(b);
            const Dot p = put((l + gw * s_) / tall, (base - top - gh * t) / tall);
            raylib::rlTexCoord2f((r.x - pad + gw * s_) / tw, (r.y - pad + gh * t) / th), raylib::rlVertex2f(p.x * u, Y(p.y));
          }
      x += static_cast<float>(f.glyphs[g].advanceX) + tracking * tall;
    }
    raylib::rlEnd(), raylib::rlSetTexture(0);
    if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(s);
  }

  void rect(float x, float y, float across, float down, Ink c) { raylib::DrawRectangleV({x * u, Y(y)}, {across * u, down * u}, c); }
  void frame(float x, float y, float across, float down, float thick, Ink c) { raylib::DrawRectangleLinesEx({x * u, Y(y), across * u, down * u}, thick * u, c); }
  void rounded(float x, float y, float across, float down, float round, Ink c) { raylib::DrawRectangleRounded({x * u, Y(y), across * u, down * u}, std::clamp(2 * round / std::min(across, down), 0.f, 1.f), 12, c); }
  void rounded_frame(float x, float y, float across, float down, float round, float thick, Ink c) { raylib::DrawRectangleRoundedLinesEx({x * u, Y(y), across * u, down * u}, std::clamp(2 * round / std::min(across, down), 0.f, 1.f), 12, thick * u, c); }
  void circle(Dot at, float r, Ink c) { raylib::DrawCircleV({at.x * u, Y(at.y)}, r * u, c); }
  void ellipse(Dot at, float rx, float ry, Ink c) { raylib::DrawEllipse(static_cast<int>(at.x * u), static_cast<int>(Y(at.y)), rx * u, ry * u, c); }
  void ring(Dot at, float in, float outer, Ink c, float from = 0, float to = 360) { raylib::DrawRing({at.x * u, Y(at.y)}, in * u, outer * u, from, to, 64, c); }
  void line(Dot a, Dot b, float thick, Ink c) { raylib::DrawLineEx({a.x * u, Y(a.y)}, {b.x * u, Y(b.y)}, std::max(thick * u, .7f), c); }
  // Clips nest. The bottom one is the menu picture itself, so nothing paints into the bars round it.
  std::vector<std::array<float, 4>> clips;
  void apply_clip() {
    const auto &r = clips.back();
    raylib::BeginScissorMode(static_cast<int>(r[0] * u), static_cast<int>(Y(r[1])), static_cast<int>(std::max(0.f, r[2] - r[0]) * u), static_cast<int>(std::max(0.f, r[3] - r[1]) * u));
  }
  void clip(float x, float y, float across, float down) {
    std::array<float, 4> r{x, y, x + across, y + down};
    if (!clips.empty()) for (int i = 0; i < 2; i++) r[i] = std::max(r[i], clips.back()[i]), r[i + 2] = std::min(r[i + 2], clips.back()[i + 2]);
    clips.push_back(r), apply_clip();
  }
  void unclip() { if (clips.size() > 1) clips.pop_back(), apply_clip(); }
  void hit(int at, float x, float y, float across, float down) { m.hits.push_back({at, x, y, across, down}); }

  template <class Paint> void shape(const std::vector<Dot> &p, Paint paint) {
    raylib::rlBegin(RL_TRIANGLES);
    for (size_t i = 1; i + 1 < p.size(); i++)
      for (const Dot &q : {p[0], p[i], p[i + 1]}) {
        const Ink c = paint(q);
        raylib::rlColor4ub(c.r, c.g, c.b, c.a), raylib::rlVertex2f(q.x * u, Y(q.y));
      }
    raylib::rlEnd();
  }
  void shape(const std::vector<Dot> &p, Ink c) { shape(p, [c](Dot) { return c; }); }
  void quad(const std::array<Dot, 4> &q, Ink c) { shape({q[0], q[1], q[2], q[3]}, c); }
  // Colour at each corner of a four cornered shape, the way light falls across a surface.
  void quad(const std::array<Dot, 4> &q, const std::array<Ink, 4> &c) {
    raylib::rlBegin(RL_QUADS);
    for (int i = 0; i < 4; i++) raylib::rlColor4ub(c[static_cast<size_t>(i)].r, c[static_cast<size_t>(i)].g, c[static_cast<size_t>(i)].b, c[static_cast<size_t>(i)].a), raylib::rlVertex2f(q[static_cast<size_t>(i)].x * u, Y(q[static_cast<size_t>(i)].y));
    raylib::rlEnd();
  }
  void shade(float x, float y, float across, float down, Ink top, Ink bottom) { quad({{{x, y}, {x + across, y}, {x + across, y + down}, {x, y + down}}}, {top, top, bottom, bottom}); }
  void shade_across(float x, float y, float across, float down, Ink left, Ink right) { quad({{{x, y}, {x + across, y}, {x + across, y + down}, {x, y + down}}}, {left, right, right, left}); }
  // A soft shadow under a box, and the dark a picture gets at its edges.
  void shadow(float x, float y, float across, float down, float soft = 26, unsigned char dark = 110) {
    for (int i = 6; i >= 1; i--) {
      const float k = static_cast<float>(i) / 6;
      rounded(x - soft * k, y - soft * k * .6f + 8, across + 2 * soft * k, down + 2 * soft * k * .6f, 30, {0, 0, 0, static_cast<unsigned char>(dark / 7)});
    }
  }
  void vignette(unsigned char dark = 120, float reach = 300) {
    const Ink c{0, 0, 0, dark}, none{0, 0, 0, 0};
    shade(0, 0, w, reach, c, none), shade(0, h - reach, w, reach, none, c);
    shade_across(0, 0, reach * 1.4f, h, c, none), shade_across(w - reach * 1.4f, 0, reach * 1.4f, h, none, c);
  }

  // Something that never changes, drawn once and kept: a tiled wall, a machine's smudges, the grain in a floor.
  template <class Paint> void layer(const std::string &name, Paint paint) {
    const std::string key = std::format("{} {}x{}", name, out->w, out->h);
    auto [it, fresh] = m.layers.try_emplace(key);
    if (fresh) {
      raylib::rlDrawRenderBatchActive();
      it->second = raylib::LoadRenderTexture(out->w, out->h);
      raylib::BeginTextureMode(it->second);
      raylib::ClearBackground({0, 0, 0, 0});
      glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
      clips = {{{0, 0, w, h}}}, apply_clip();
      paint();
      raylib::rlDrawRenderBatchActive();
      raylib::EndTextureMode();
      begin();
    }
    raylib::DrawTexturePro(it->second.texture, {0, 0, static_cast<float>(out->w), -static_cast<float>(out->h)}, {0, 0, static_cast<float>(out->w), static_cast<float>(out->h)}, {0, 0}, 0, {255, 255, 255, 255});
  }
  void begin() {
    raylib::RenderTexture2D paper{out->draw, {out->color, out->w, out->h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, out->w, out->h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    raylib::EndScissorMode();
    if (oy > 0) raylib::DrawRectangle(0, 0, out->w, static_cast<int>(oy + 1), {8, 8, 10, 255}), raylib::DrawRectangle(0, static_cast<int>(oy + h * u), out->w, out->h, {8, 8, 10, 255});
    clips = {{{0, 0, w, h}}}, apply_clip();
  }

  // The letter of a train, in its own colour.
  void bullet(const std::string &letter, Dot at, float r, float see = 1) {
    Ink c{128, 129, 131, 255}, ink{255, 255, 255, 255};
    if (letter == "N" || letter == "Q" || letter == "R" || letter == "W") c = {252, 204, 10, 255}, ink = {10, 10, 10, 255};
    else if (letter == "4" || letter == "5" || letter == "6") c = {0, 147, 60, 255};
    else if (letter == "1" || letter == "2" || letter == "3") c = {238, 53, 46, 255};
    else if (letter == "A" || letter == "C" || letter == "E") c = {0, 57, 166, 255};
    else if (letter == "B" || letter == "D" || letter == "F" || letter == "M") c = {255, 99, 25, 255};
    else if (letter == "G") c = {108, 190, 69, 255};
    else if (letter == "J" || letter == "Z") c = {153, 102, 51, 255};
    else if (letter == "7") c = {185, 51, 173, 255};
    circle(at, r, alpha(c, see));
    text(letter, at.x, at.y - r * .78f, r * 1.5f, alpha(ink, see), true, 0, 1);
  }

  std::optional<Dot> project(raylib::Vector3 q, float *distance = nullptr) const {
    return m.have_view ? on_picture(m.view.vp, m.view.aspect, q, w, h, .1f, lens, .30f, .10f, .74f, distance) : std::optional<Dot>{};
  }
};

// The black sign every page is written on, whichever look is wearing the menu.
inline void sign_box(Canvas &c, float x, float y, float w, float h, bool hung = false) {
  if (hung) for (float at : {x + 54, x + w - 54}) c.rect(at - 4, 0, 8, y + 6, {38, 40, 42, 255}), c.circle({at, y + 8}, 7, {70, 74, 78, 255});
  c.shadow(x, y, w, h, 20, 130);
  c.rect(x, y, w, h, {13, 13, 15, 250});
  c.rect(x, y, w, 3, {86, 88, 92, 255});
  c.rect(x, y + h - 4, w, 4, {0, 0, 0, 255});
  c.shade(x, y, w, h * .42f, {255, 255, 255, 13}, {255, 255, 255, 0});
}
void draw_your_trips(Game &g, Menu &m, Canvas &c);  // a core page, in menus/your_trips.h

inline std::vector<const Look *> &looks() {
  static std::vector<const Look *> every;
  return every;
}
struct Worn {
  Look what;
  explicit Worn(Look l) : what(std::move(l)) { looks().push_back(&what); }
};
inline const Look &Menu::look() const {
  for (const Look *l : looks())
    if (!wanted.empty() && l->name == wanted) return *l;
  for (const Look *l : looks())
    if (l->number == static_cast<int>(look_setting)) return *l;
  return *looks().front();
}

// A camera standing somewhere in the station, the way --stand says it: metres east, metres uptown, 0 looks
// uptown and 90 looks east.
template <class G> void stand(G &g, View &v, Zones &seen, std::string_view zone, float x, float d, float faces, float pitch, float up = 1.62f, float fovy = 72) {
  const auto at = g.place(zone, x, d);
  seen = at.zone < g.floor->sees.size() ? g.floor->sees[at.zone] : Zones{};
  const float a = faces * DEG2RAD;
  v.cam.position = {at.at.x, at.at.y + up, at.at.z};
  v.cam.target = {at.at.x + std::sin(a) * std::cos(pitch), at.at.y + up + std::sin(pitch), at.at.z - std::cos(a) * std::cos(pitch)};
  v.cam.up = {0, 1, 0}, v.cam.fovy = fovy;
  v.aim();
}

template <class G> void Menu::draw(G &g) {
  Canvas c(*this, g.ui_out());
  c.lens = g.film.on;
  hits.clear(), sliders.clear();
  c.begin();
  if (riding) {
    // The ride to the other station: a window, tunnel lights going past, and the names of both ends.
    const float p = clamp01((time - riding->since) / 1.15f);
    c.rect(0, 0, c.w, c.h, {10, 11, 15, 255});
    const float x = c.w / 2 - 620, y = 190, w = 1240, h = 560;
    c.rounded(x - 22, y - 22, w + 44, h + 44, 90, {64, 72, 82, 255});
    c.clip(x, y, w, h);
    c.shade(x, y, w, h, {6, 8, 16, 255}, {26, 32, 44, 255});
    for (int i = 0; i < 60; i++) {
      const float at = std::fmod(share(i * 7) * 2600 - time * 1500 * (.7f + share(i) * .7f), 2600.f);
      const float lx = x - 200 + (at < 0 ? at + 2600 : at) * .62f, ly = y + 40 + share(i + 3) * (h - 90);
      const Ink light = i % 9 == 0 ? Ink{255, 70, 50, 255} : i % 3 ? Ink{255, 214, 150, 255} : Ink{190, 220, 255, 255};
      c.shade_across(lx, ly, 220, 8, alpha(light, 0), light);
      c.circle({lx + 222, ly + 4}, 8, light);
    }
    for (float ly : {90.f, 210.f, 470.f}) c.line({x, y + ly}, {x + w, y + ly + 14}, 6, {54, 68, 84, 180});
    c.unclip();
    c.rounded_frame(x - 22, y - 22, w + 44, h + 44, 90, 8, {110, 120, 132, 255});
    c.text(station_short(riding->from), x, 820, 62, {150, 154, 160, 255}, true, -1);
    c.text(station_short(riding->to), x + w, 820, 62, {245, 246, 244, 255}, true, -1, 2);
    c.rect(x, 926, w, 7, {70, 76, 86, 255});
    c.rect(x, 926, w * ease_in_out(p), 7, {252, 204, 10, 255});
    c.circle({x + w * ease_in_out(p), 930}, 17, {245, 246, 244, 255});
    c.text("One stop", c.w / 2, 972, 32, {150, 154, 160, 255}, false, 4, 1);
  } else if (page == YourTrips) draw_your_trips(g, *this, c);
  else if (look().draw) look().draw(g, *this, c);
  raylib::EndScissorMode();
  raylib::EndTextureMode();
  glDisable(GL_BLEND);
}

template <class G> void Menu::sound(G &g, Sounds &s, float dt) {
  if (look().sound) look().sound(g, *this, s, dt);
  else
    for (const Noise &n : noises)
      if (n.kind == Noise::Move) s.once("menu_move", .5f);
      else if (n.kind == Noise::Pick) s.once("card_swoosh", .5f);  // a card at the turnstile, not its beep
      else if (n.kind == Noise::Start) s.once("card_swoosh", .7f);
      else if (n.kind == Noise::Back) s.once("menu_back_card", .38f, .88f);  // the card again, shorter, softer and lower
      else if (n.kind == Noise::Denied) s.once("menu_denied", .5f);
      else if (n.kind == Noise::Turn) s.once("menu_move", .7f);
      else s.once("menu_move", .3f);
  if (riding) s.loop("train", .55f);
  noises.clear();
}

template <class G> void Menu::keys(G &g, float dt) {
  if (riding) return;
  if (waiting_key >= 0) {
    if (afterhours::input::is_gamepad_button_pressed(0, raylib::GAMEPAD_BUTTON_RIGHT_FACE_RIGHT)) { waiting_key = -1; const int keep = at; rebuild(g); at = keep; return; }
    if (const int k = afterhours::graphics::get_key_pressed()) {
      (void)afterhours::input::is_key_pressed(k);
      if (k != raylib::KEY_ESCAPE && k != raylib::KEY_ENTER && k != raylib::KEY_KP_ENTER) refused_at = waiting_key, refused_time = time, refused = controls::rebind(controls::all()[static_cast<size_t>(waiting_key)], k);
      waiting_key = -1;
      const int keep = at; rebuild(g); at = std::min(keep, static_cast<int>(choices.size()) - 1); pos = ring = ring_to = static_cast<float>(at);
    }
    return;
  }
  namespace input = afterhours::graphics;
  using namespace raylib;
  auto pressed = [](std::initializer_list<int> any) { return std::ranges::any_of(any, [](int k) { return input::is_key_pressed(k) || input::is_key_pressed_repeat(k); }); };
  auto once = [](std::initializer_list<int> any) { return std::ranges::any_of(any, [](int k) { return input::is_key_pressed(k); }); };
  auto pad = [](int b) { const bool yes = afterhours::input::is_gamepad_available(0) && afterhours::input::is_gamepad_button_pressed(0, static_cast<GamepadButton>(b)); if (yes) controls::last = afterhours::input::Device::Gamepad; return yes; };
  const bool typing = page == SeedPage;

  auto go = [&](Page to) { if (to == PlayPage) modifiers_open = true;
    was_page = page, page = to, turned = time, moved = time, hits.clear();
    // Coming back lands on the row you went in by, however many levels down you were.
    const std::string keep = to == Main ? (was_page == PlayPage ? "play" : was_page == YourTrips ? "trips" : was_page == Settings ? "settings" : "")
                             : to == PlayPage ? (was_page == Daily ? "today" : was_page == SeedPage ? "seed" : "")
                             : to == Settings ? (was_page == Accessibility ? "accessibility" : was_page == Controls ? "controls" : was_page == SoundPage ? "sound" : was_page == CameraPage ? "camera_page" : was_page == GhostsPage ? "ghosts" : "")
                             : "";
    rebuild(g);
    for (size_t i = 0; i < choices.size(); i++)
      if (choices[i].id == keep) at = static_cast<int>(i);
    pos = ring = ring_to = static_cast<float>(at), vel = ring_vel = 0;
  };
  auto start = [&](const std::string &seed, bool first = false) {
    g.options.first_trip = first;
    noises.push_back({Noise::Start, at});
    if (!g.mode_state.pending) g.mode_state.own = false;
    if (g.station && g.riding() && Seed(seed).station() != g.station->name) {
      riding = Ride{seed, g.station->name, Seed(seed).station(), time};
      return;
    }
    g.options.seed = Seed(seed), g.options.room.clear(), held.reset();
    hide(g);
    g.people(g.options.people);
  };
  auto move = [&](int by) {
    if (!choices.empty() && here().kind == Choice::ModeRow && modifiers_open) {  // up and down cross the grid first, then leave it
      const int total = static_cast<int>(all_modifiers().size());
      if (by > 0 && modifier_at < 5) { modifier_at = std::min(total - 1, modifier_at + 5), noises.push_back({Noise::Move, at}); return; }
      if (by < 0 && modifier_at >= 5) { modifier_at -= 5, noises.push_back({Noise::Move, at}); return; }
    }
    const int n = static_cast<int>(choices.size());
    if (!n) return;
    const int to = page == Main ? ((at + by) % n + n) % n : std::clamp(at + by, 0, n - 1);
    if (to == at) return noises.push_back({Noise::Denied, at});
    ring_to += static_cast<float>(page == Main ? by : to - at);
    was_at = at, at = to, moved = time;
    noises.push_back({Noise::Move, at});
  };
  // One level up, which is what Back and Esc both do. A page added to the settings only has to say its own parent here.
  auto up = [&] { return page == Daily ? PlayPage : page == SeedPage || page == PlanPage ? (page == SeedPage ? PlanPage : PlayPage) : page == SoundPage || page == CameraPage || page == GhostsPage || page == GraphicsPage || page == Accessibility || page == Controls ? Settings : page == YourTrips ? trips_return : Main; };
  // Left and right say which way: off or on, less or more. Picking a row flips a switch, and walks an
  // amount up and round again, so the mouse on its own can set everything on the page.
  auto turn = [&](int by, bool picking = false) {
    const Choice c = here();
    if (c.kind == Choice::ModeRow) {
      const auto every = all_modifiers();
      if (picking) modifier_toggle(every, static_cast<size_t>(std::clamp(modifier_at, 0, static_cast<int>(every.size()) - 1)));
      else {
        const int to = std::clamp(modifier_at + by, 0, static_cast<int>(every.size()) - 1);
        if (to == modifier_at) return noises.push_back({Noise::Denied, at});
        modifier_at = to, noises.push_back({Noise::Move, at});
        return;
      }
    } else if (c.kind == Choice::PracticeRow) {
      if (Setting *on = modes::practice()) on->set(picking ? (*on > 0 ? 0.f : 1.f) : by > 0 ? 1.f : 0.f);
    }
    else if (c.kind == Choice::NextTripRow) {
      Setting *itself = Setting::find("ride_by_itself");
      if (!itself) return;
      itself->set(picking ? (*itself > 0 ? 0.f : 1.f) : by > 0 ? 1.f : 0.f);
    } else if (c.kind == Choice::StationRow) station_setting.set(static_cast<float>((static_cast<int>(station_setting) + by + static_cast<int>(Seed::STATIONS.size()) + 1) % (static_cast<int>(Seed::STATIONS.size()) + 1)));
    else if (c.kind == Choice::LookRow) {
      std::vector<const Look *> all = looks();
      std::ranges::sort(all, {}, &Look::number);
      int now = 0;
      for (size_t i = 0; i < all.size(); i++)
        if (all[i]->name == look().name) now = static_cast<int>(i);
      const Look &next = *all[static_cast<size_t>(((now + by) % static_cast<int>(all.size()) + static_cast<int>(all.size())) % static_cast<int>(all.size()))];
      look_setting.set(static_cast<float>(next.number)), wanted.clear(), g.fresh = true, layers.clear();
    } else if (c.kind == Choice::CameraRow) g.film.on = picking ? !g.film.on : by > 0;
    else if (c.kind == Choice::SettingRow) {
      Setting &s = *Setting::all()[static_cast<size_t>(c.index)];
      if ((s.name == "best_ghost" || s.name == "friends_ghost") && (g.mode().chains || !modes::finished(g.mode(), g.options.seed.name))) return noises.push_back({Noise::Denied, at});
      if (&s == &sharpness_setting) s.set(static_cast<float>(picking ? (static_cast<int>(s) + 1) % 3 : std::clamp(static_cast<int>(s) + by, 0, 2)));
      else if (&s == &frame_limit_setting) { static constexpr float LIMITS[] = {60, 120, 144, 240, 1000}; int now = 3; for (int i = 0; i < 5; i++) if (LIMITS[i] == s) now = i; s.set(LIMITS[picking ? (now + 1) % 5 : std::clamp(now + by, 0, 4)]); }
      else if (&s == &steps_in_camera_setting) {
        const int now = step_amount(static_cast<float>(s)), next = picking ? (now + 1) % 4 : std::clamp(now + by, 0, 3);
        s.set(STEP_AMOUNTS[static_cast<size_t>(next)].first);
      } else if (switch_only(s)) s.set(picking ? (s > 0 ? 0.f : 1.f) : by > 0 ? 1.f : 0.f);
      else if (picking && static_cast<float>(s) >= s.high - 1e-4f) s.set(s.low);
      else s.set(static_cast<float>(s) + static_cast<float>(by) * (s.name.ends_with("_volume") ? .1f : (s.high - s.low) / 20));
    } else return;
    picked = time, picked_at = at;
    noises.push_back({Noise::Turn, at});
    if (g.window) Setting::save(Tape::shelf("any").parent_path().parent_path() / "settings.txt");
    const int keep = at;
    rebuild(g), at = keep, pos = ring = ring_to = static_cast<float>(at);
  };
  auto race = [&](int by) {
    const Choice c = here();
    if (c.kind != Choice::TripRow) return move(by);
    auto &one = trips_page.trips[static_cast<size_t>(c.index)];
    if (one.mode == "trip_after_trip") return;
    one.history.race = (one.history.race + by + 3) % 3;
    if (one.history.race == 1 && !one.history.last.over) one.history.race = (one.history.race + by + 3) % 3;
    trips::save_file(modes::shelf(*modes::by_id(one.mode), one.seed).replace_extension(".history"), one.history);
    noises.push_back({Noise::Turn, at});
  };
  std::function<void()> pick = [&] {
    const Choice c = here();
    picked = time, picked_at = at;
    if (c.kind == Choice::ControlRow) { waiting_key = c.index, refused.clear(); while (afterhours::graphics::get_key_pressed()) {} const int keep = at; rebuild(g); at = keep; pos = ring = ring_to = static_cast<float>(at); return; }
    if (c.kind == Choice::ModeRow && !modifiers_open) { modifiers_open = true, modifier_at = 0, noises.push_back({Noise::Pick, at}); return; }
    if (c.turns() || c.kind == Choice::ModeRow) return turn(1, true);
    if (c.kind == Choice::None) return noises.push_back({Noise::Denied, at});
    if (c.kind == Choice::Continue) {
      noises.push_back({Noise::Start, at});
      static_cast<Run &>(g) = *held, held.reset(), g.behind = 0;
      return hide(g);
    }
    if (c.kind == Choice::Play) {
      return start((station_setting > 0 ? Seed::any_for(Seed::STATIONS[static_cast<size_t>(station_setting) - 1]) : Seed::any()).name);
    }
    if (c.kind == Choice::DailyRow) return g.mode_state.pending = &modes::one_trip(), start(c.seed);  // the daily is always its own one trip
    if (c.kind == Choice::StartSeed) return typed.empty() ? noises.push_back({Noise::Denied, at}) : start(typed);
    if (c.kind == Choice::TripRow) return modes::pick(*modes::by_id(trips_page.trips[static_cast<size_t>(c.index)].mode)), start(c.seed);
    if (c.kind == Choice::Quit) return noises.push_back({Noise::Back, at}), void(g.quit = true);
    if (c.kind == Choice::GoPlay && (g.window || newcomer)) {
      // Somebody who has never finished a trip gets one fixed easy one first: off the L to the Q
      // at Union Sq, with time for a wrong turn. After it, Play is as it always was.
      const auto home = Tape::shelf("any").parent_path().parent_path();
      std::error_code failed;
      bool played = std::filesystem::exists(home / "first_trip.txt");
      if (!newcomer) for (const auto &e : std::filesystem::recursive_directory_iterator(home, failed)) played |= e.path().extension() == ".run" || e.path().extension() == ".history";
      if (!played) return start("6", true);
    }
    noises.push_back({c.kind == Choice::Back ? Noise::Back : Noise::Pick, at});
    if (c.kind == Choice::GoTrips) trips_return = page;
    // A Go row opens its page, and Back goes one level up. New pages in the settings join this line.
    go(c.kind == Choice::Today ? Daily : c.kind == Choice::GoSeed ? SeedPage : c.kind == Choice::GoTrips ? YourTrips : c.kind == Choice::GoSettings ? Settings : c.kind == Choice::GoAccessibility ? Accessibility : c.kind == Choice::GoControls ? Controls : c.kind == Choice::GoPlay ? PlayPage : c.kind == Choice::GoSound ? SoundPage : c.kind == Choice::GoCamera ? CameraPage : c.kind == Choice::GoGhosts ? GhostsPage : c.kind == Choice::GoPlan ? PlanPage : c.kind == Choice::GoGraphics ? GraphicsPage : up());
  };

  if (typing) {
    const bool command = input::is_key_down(KEY_LEFT_SUPER) || input::is_key_down(KEY_RIGHT_SUPER) || input::is_key_down(KEY_LEFT_CONTROL) || input::is_key_down(KEY_RIGHT_CONTROL);
    for (int ch; (ch = afterhours::testing::platform_input::get_char_pressed()) > 0;)
      if (ch < 128 && !command) {
        const std::string was = typed;
        typed = Seed::clean(typed + static_cast<char>(ch));
        if (typed != was) noises.push_back({Noise::Type, at}), at = 0, pos = ring = ring_to = 0;
      }
    if (const char *copied = command && once({KEY_V}) ? GetClipboardText() : nullptr) typed = Seed::clean(copied);
    if (!typed.empty() && pressed({KEY_BACKSPACE})) typed.pop_back(), noises.push_back({Noise::Type, at});
    if (!choices.empty()) choices[0].value = typed;
  }
  if (pressed({KEY_UP}) || (!typing && pressed({KEY_W})) || pad(GAMEPAD_BUTTON_LEFT_FACE_UP)) move(-1);
  if (pressed({KEY_DOWN}) || (!typing && pressed({KEY_S})) || pad(GAMEPAD_BUTTON_LEFT_FACE_DOWN)) move(1);
  // A row with an arrow into a page opens to the right, and left comes back out of a page whose
  // picked row isn't using left itself.
  auto sideways = [&](int by) {
    if (page == YourTrips && here().kind == Choice::TripRow) return race(by);
    if (here().turns() || (here().kind == Choice::ModeRow && modifiers_open)) return turn(by);
    static constexpr Choice::Kind PAGES[] = {Choice::Today, Choice::GoSeed, Choice::GoTrips, Choice::GoSettings, Choice::GoAccessibility, Choice::GoSound, Choice::GoCamera, Choice::GoGhosts, Choice::GoPlan, Choice::GoGraphics, Choice::GoPlay, Choice::GoControls};
    if (by > 0 && std::ranges::contains(PAGES, here().kind)) return pick();
    if (by < 0 && page != Main) noises.push_back({Noise::Back, at}), go(up());
  };
  if (pressed({KEY_LEFT}) || (!typing && pressed({KEY_A})) || pad(GAMEPAD_BUTTON_LEFT_FACE_LEFT)) sideways(-1);
  if (pressed({KEY_RIGHT}) || (!typing && pressed({KEY_D})) || pad(GAMEPAD_BUTTON_LEFT_FACE_RIGHT)) sideways(1);
  stick_wait -= dt;
  if (afterhours::input::is_gamepad_available(0) && stick_wait <= 0) {
    const float y = afterhours::input::get_gamepad_axis_mvt(0, GAMEPAD_AXIS_LEFT_Y), x = afterhours::input::get_gamepad_axis_mvt(0, GAMEPAD_AXIS_LEFT_X);
    if (std::fabs(y) > .55f || std::fabs(x) > .55f) controls::last = afterhours::input::Device::Gamepad;
    if (std::fabs(y) > .55f || std::fabs(x) > .55f) (std::fabs(y) >= std::fabs(x) ? move(y > 0 ? 1 : -1) : sideways(x > 0 ? 1 : -1)), stick_wait = .2f;
  }
  if (const float wheel = GetMouseWheelMove(); wheel != 0 && !g.options.scripted) move(wheel < 0 ? 1 : -1);

  // The mouse only takes over when it actually moves, so a cursor left on the screen never fights the keys.
  const auto raw = afterhours::testing::platform_input::get_mouse_position();
  const float scale_x = g.options.scripted ? 1 : static_cast<float>(g.film.out.w) / static_cast<float>(std::max(1, input::get_render_width()));
  const float scale_y = g.options.scripted ? 1 : static_cast<float>(g.film.out.h) / static_cast<float>(std::max(1, input::get_render_height()));
  const float u = std::min(static_cast<float>(g.film.out.h) / 1080.f, static_cast<float>(g.film.out.w) / (look().station ? 1280.f : 1920.f));
  const float oy = look().station ? 0 : (static_cast<float>(g.film.out.h) - 1080.f * u) / 2;
  mouse = {raw.x * scale_x / u, (raw.y * scale_y - oy) / u};
  mouse_moved = std::hypot(mouse.x - mouse_was.x, mouse.y - mouse_was.y) > 2;
  mouse_was = mouse;
  const bool mouse_was_moving = mouse_moved;
  const bool clicked = afterhours::testing::platform_input::is_mouse_button_pressed(MOUSE_BUTTON_LEFT);
  // Cartographer's journal slider over Afterhours' own: grab anywhere on it, drag, the knob follows.
  if (clicked)
    for (const Slider &sl : sliders)
      if (mouse.x >= sl.x - 4 && mouse.x <= sl.x + sl.w + 4 && mouse.y >= sl.y - 6 && mouse.y <= sl.y + sl.h + 6) dragging = sl.at, at = sl.at, pos = ring = ring_to = static_cast<float>(at);
  if (!afterhours::testing::platform_input::is_mouse_button_down(MOUSE_BUTTON_LEFT)) {
    if (dragging >= 0 && g.window) Setting::save(Tape::shelf("any").parent_path().parent_path() / "settings.txt");
    dragging = -1, drag_step = -999;
  }
  if (dragging >= 0 && dragging < static_cast<int>(choices.size())) {
    for (const Slider &sl : sliders)
      if (sl.at == dragging && choices[static_cast<size_t>(dragging)].kind == Choice::SettingRow) {
        Setting &one = *Setting::all()[static_cast<size_t>(choices[static_cast<size_t>(dragging)].index)];
        const float knob = 28, usable = std::max(1.f, sl.w - knob);
        one.set(std::round((one.low + std::clamp((mouse.x - sl.x - knob / 2) / usable, 0.f, 1.f) * (one.high - one.low)) * 100) / 100);
        if (const int step = static_cast<int>(std::lround(static_cast<float>(one) * 10)); step != drag_step) drag_step = step, noises.push_back({Noise::Turn, at});
        const int keep = at;
        rebuild(g), at = keep, pos = ring = ring_to = static_cast<float>(at);
      }
    return;
  }
  if (mouse_moved || clicked)
    for (const Hit &hit : hits)
      if (mouse.x >= hit.x && mouse.x <= hit.x + hit.w && mouse.y >= hit.y && mouse.y <= hit.y + hit.h) {
        if (hit.at != at && hit.at >= 0 && hit.at < static_cast<int>(choices.size())) {
          was_at = at, at = hit.at, pos = ring = ring_to = static_cast<float>(at), vel = ring_vel = 0, moved = time;  // there at once
          noises.push_back({Noise::Move, at});  // once per row, however fast the mouse crosses them
        }
        if (hit.circle >= 0 && hit.circle != modifier_at) { modifier_at = hit.circle; if (noises.empty()) noises.push_back({Noise::Move, at}); }
        if (clicked) pick();
        break;
      }
  if (mouse_was_moving) mouse_last = time;
  if (!open) return;
  if (once({KEY_ENTER, KEY_KP_ENTER, KEY_SPACE}) || pad(GAMEPAD_BUTTON_RIGHT_FACE_DOWN)) pick();
  else if (once({KEY_ESCAPE}) || pad(GAMEPAD_BUTTON_RIGHT_FACE_RIGHT)) {
    if (page != Main) noises.push_back({Noise::Back, at}), go(up());
    else if (held) { at = 0; pick(); }
    else g.quit = true;
  }
}

}  // namespace menu

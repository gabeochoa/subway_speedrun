#pragma once
// What you can type after /. Only main.cpp includes this, once it has a Game.
#include "terminal.h"

struct Commands {
  using Args = afterhours::terminal::Arguments;
  using Result = afterhours::terminal::Result;
  Game &g;

  // "Union Sq West" is union-sq-west.
  static std::string plain(std::string_view s) {
    std::string out;
    for (char c : s)
      if (std::isalnum(static_cast<unsigned char>(c))) out += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
      else if (!out.empty() && out.back() != '-') out += '-';
    while (!out.empty() && out.back() == '-') out.pop_back();
    return out;
  }
  // Every way into the station and out of it: a kind of train going one way, w-downtown, or the stairs to a corner, 14-st-4-av.
  struct End { std::string name, says; size_t goal; int service; };
  static std::vector<End> ends(const FloorPlan &f) {
    std::vector<End> all;
    for (size_t i = 0; i < f.goals.size(); i++) {
      const Goal &goal = f.goals[i];
      if (goal.train < 0) {
        const std::string name = plain(goal.label);
        const auto same = std::ranges::count_if(all, [&](const End &e) { return e.says == goal.label; });
        all.push_back({same ? std::format("{}-{}", name, same + 1) : name, goal.label, i, 0});
        continue;
      }
      const Berth &b = f.trains[static_cast<size_t>(goal.train)];
      for (size_t k = 0; k < b.services.size(); k++) {
        const Service &s = b.services[k];
        all.push_back({plain(s.letter + (s.ring == "diamond" ? "x " : " ") + s.bound), std::format("the {} to {}", s.letter, s.toward), i, static_cast<int>(k)});
      }
    }
    return all;
  }
  static std::vector<std::string> names(const FloorPlan &f) {
    std::vector<std::string> all{"any"};
    for (const End &e : ends(f)) all.push_back(e.name);
    return all;
  }
  static bool is(const End &e, size_t goal, int service, bool street) { return e.goal == goal && (street || e.service == service); }

  std::string trip() const {
    const Trip &t = g.trip;
    std::string from, to;
    for (const End &e : ends(*g.floor)) {
      if (is(e, t.from, t.rode, t.came < 0)) from = (t.came < 0 ? "in from " : "off ") + e.says;
      if (is(e, t.to, t.want, t.boards < 0)) to = (t.boards < 0 ? "up to " : "onto ") + e.says;
    }
    return std::format("Seed {}: {}, {}", g.options.seed.name, from, to);
  }

  void start(const Seed &seed) {  // a command reads the trip it just made, so it loads the old way
    g.options.seed = seed, g.sync_loading = true, g.people(g.options.people), g.sync_loading = false;
  }

  static constexpr std::array<const char *, 3> STATIONS{"14 St-Union Sq", "Times Sq-42 St", "Fulton St"};
  static size_t station_of(const std::string &name) { return static_cast<size_t>(std::ranges::find(Seed::STATIONS, name) - Seed::STATIONS.begin()); }
  // Go to the next seed that is in this one.
  Result station(Args a) {
    if (a.empty() && !g.riding()) return {"You are in the giant hall"};
    if (a.empty()) return {std::format("You are at {}", STATIONS[station_of(g.room())])};
    if (a[0] == "any" || a[0] == "either") return g.options.room.clear(), start(Seed::any()), Result{trip()};
    const auto it = std::ranges::find_if(Seed::STATIONS, [&](const char *s) { return plain(s) == a[0]; });
    if (it == Seed::STATIONS.end()) return {std::format("There is no {} yet. Press Tab after station to see them", a[0]), false};
    unsigned n = here();
    g.options.room.clear();  // the seed says which station, even from the hall or a forced room
    if (*it == Seed::STATIONS[2]) start(Seed::hard_seed(n + 1));  // no number is ever there, so count through the FULT seeds
    else {
      while (Seed(std::to_string(++n)).station() != *it) {}
      start(Seed(std::to_string(n)));
    }
    return {std::format("{}. {}", STATIONS[station_of(*it)], trip())};
  }
  // The seed you are on, if there is somewhere to count on from: a number, or a FULT seed in their order.
  unsigned here() const { return g.options.seed.hard() ? g.options.seed.hard_count() : g.options.seed.name.size() < 7 && g.options.seed.number() < 1u << 31 ? g.options.seed.number() : 0; }

  // Every seed is a trip already, so this looks for the next one that is this trip. Then you can also give it to somebody.
  Result route(Args a) {
    if (!g.riding()) return {"Routes need a station, and this is the giant hall", false};
    if (a.size() != 2) return {"Say where from and where to: route l-brooklyn w-downtown", false};
    const FloorPlan &f = *g.floor;
    const std::vector<End> all = ends(f);
    const End *want[2]{};
    for (size_t i = 0; i < 2; i++) {
      const auto it = std::ranges::find(all, a[i], &End::name);
      if (it == all.end() && a[i] != "any") return {std::format("There is no {} here. Press Tab after route to see them all", a[i]), false};
      if (it != all.end()) want[i] = &*it;
    }
    static constexpr unsigned MANY = 30000, EACH = 64;
    const unsigned after = here();
    const auto counted = [&](unsigned n) { return g.station->name == Seed::STATIONS[2] ? Seed::hard_seed(n) : Seed(std::to_string(n)); };
    for (unsigned from = 1; from < MANY; from += EACH) {
      std::array<uint8_t, EACH> fits{};
      g.cores.each(EACH, 4, [&](int x, int y) {
        Trip t;
        for (int k = x; k < y; k++) {
          const unsigned n = after + from + static_cast<unsigned>(k);
          const Seed s = counted(n);
          if (s.station() != g.station->name) continue;
          t.plan(f, s.number());
          fits[static_cast<size_t>(k)] = (!want[0] || is(*want[0], t.from, t.rode, t.came < 0)) && (!want[1] || is(*want[1], t.to, t.want, t.boards < 0));
        }
      });
      if (const auto k = std::ranges::find(fits, 1); k != fits.end()) {
        start(counted(after + from + static_cast<unsigned>(k - fits.begin())));
        return {trip()};
      }
    }
    return {"Those two are too close together, or too far, to make a trip", false};
  }

  Result seed(Args a) {
    if (a.empty()) return {trip()};
    if (Seed::clean(a[0]).empty()) return {"A seed is letters and numbers, up to 8", false};
    start(Seed(a[0]));
    return {trip()};
  }

  static std::optional<float> number(Args a, size_t i) {  // std::from_chars for floats needs macOS 26, and the demo runs on 13.3
    if (i >= a.size()) return std::nullopt;
    char *end = nullptr; errno = 0;
    const float v = std::strtof(a[i].c_str(), &end);
    return errno || end != a[i].data() + a[i].size() || !std::isfinite(v) ? std::nullopt : std::optional<float>(v);
  }
  Result where() const {
    const size_t z = g.floor->zone[g.here()];
    const Spot s = g.floor->shift[z];
    return {std::format("{} {:.1f} {:.1f} {:.0f} {:.2f}", g.floor->zones[z], g.you.x + s.x, -g.you.z - s.z, std::fmod((PI_F - g.you.yaw) * RAD2DEG + 720, 360.f), g.you.pitch)};
  }
  Result go(Args a) {
    const auto &zones = g.floor->zones;
    if (a.empty() || std::ranges::find(zones, a[0]) == zones.end()) return {a.empty() ? "Say where: go hall, or go hall -14 34 70 0" : std::format("No part of the station is called {}", a[0]), false};
    const size_t z = static_cast<size_t>(std::ranges::find(zones, a[0]) - zones.begin());
    Standing to{{0, 0}, g.you.yaw, 0};
    if (a.size() > 2) {
      const auto x = number(a, 1), d = number(a, 2);
      if (!x || !d) return {"Those have to be numbers: go hall -14 34 70 0", false};
      to.at = {*x - g.floor->shift[z].x, -*d - g.floor->shift[z].z};
      if (const auto yaw = number(a, 3)) to.yaw = PI_F - *yaw * DEG2RAD;
      if (const auto pitch = number(a, 4)) to.pitch = *pitch;
      if (!g.floor->walkable(to.at.x, to.at.z) || g.floor->zone[static_cast<size_t>(g.floor->cell(to.at.x, to.at.z))] != z) return {"There is no floor there", false};
    } else {  // the roomiest place in it
      float room = -1;
      for (size_t c = 0; c < g.floor->cells(); c++)
        if (g.floor->zone[c] == z && g.floor->open[c] && g.floor->wall[c] > room) room = g.floor->wall[c], to.at = {g.floor->x0 + (static_cast<float>(c % static_cast<size_t>(g.floor->w)) + .5f) * FloorPlan::CELL, g.floor->z0 + (static_cast<float>(c / static_cast<size_t>(g.floor->w)) + .5f) * FloorPlan::CELL};
      if (room < 0) return {std::format("There is no floor in {}", a[0]), false};
    }
    to.take(g.you), g.you.alone = false, g.by_hand = false, g.fresh = true;
    return where();
  }

  Result people(Args a) {
    if (a.empty()) return {std::format("{} people are in the station", g.crowd.count())};
    const auto n = a.get<int>(0);
    if (!n && a[0] != "usual") return {"Say how many, or usual", false};
    g.sync_loading = true, g.people(n ? std::max(1, *n) : 0), g.sync_loading = false;
    return {std::format("{} people, and whoever the trains bring", g.options.people > 0 ? g.options.people : g.crowd.count())};
  }
  Result speed(Args a) {
    const auto n = number(a, 0);
    if (n) g.speed = std::clamp(*n, 0.f, 10.f), g.by_hand &= g.speed == 1;
    return {std::format("Time goes {} times as fast as it should{}", g.speed, g.speed == 1 ? "" : ", so this run does not count")};
  }
  Result trains() const {
    std::string all;
    for (size_t t = 0; t < g.floor->trains.size(); t++) {
      const Berth &b = g.floor->trains[t];
      for (const Train::Visit &v : g.trip.trains[t].visits) {
        if (v.leaves < g.trip.clock) continue;
        const Service &s = b.services[static_cast<size_t>(v.service)];
        all += std::format("{}{} to {}: {}\n", s.letter, s.ring == "diamond" ? " express" : "", s.toward, v.due <= g.trip.clock ? std::format("here, leaves in {:.0f} s", v.leaves - g.trip.clock) : std::format("in {:.0f} s", v.due - g.trip.clock));
        break;
      }
    }
    return {all};
  }
  static Result set(Args a) {
    if (a.empty()) {
      std::string all;
      for (const Setting *s : Setting::all()) all += std::format("{} {}   {}\n", s->name, static_cast<float>(*s), s->about);
      return {all.empty() ? "There is nothing to set yet" : all};
    }
    Setting *s = Setting::find(a[0]);
    if (!s) return {std::format("Nothing is called {}. Press Tab after set to see them all", a[0]), false};
    if (a.size() > 1) {
      const auto v = number(a, 1);
      if (!v && a[1] != "on" && a[1] != "off") return {"Say a number, on or off", false};
      s->set(v ? *v : a[1] == "on" ? std::max(1.f, s->usual) : 0.f);
      Setting::save(settings_file());
    }
    return {std::format("{} is {}", s->name, static_cast<float>(*s))};
  }

  Result today() const {
    std::vector<Some> groups;
    auto note = [&](const Some &some) {
      if (!some.group.empty() && std::ranges::find(groups, some.group, &Some::group) == groups.end()) groups.push_back(some);
    };
    for (const auto &t : g.station->some_things) note(t.some);
    for (const auto &v : g.station->some_voices) note(v.some);
    for (const auto &b : g.floor->blocks) note(b.some);
    if (groups.empty()) return {"Nothing here is only there some days yet"};
    const std::vector<std::string> chosen = g.floor->chosen(g.options.seed.name, g.options.seed.number());
    std::string all;
    for (const Some &some : groups) {
      const bool stands = std::ranges::any_of(g.floor->blocks, [&](const FloorPlan::InTheWay &b) { return b.some.group == some.group; });
      all += std::format("{}: {}\n", some.group, (stands ? std::ranges::contains(chosen, some.group) : there_today(some, g.options.seed.name, g.options.seed.number())) ? "there today" : "not today");
    }
    return {all};
  }
  Result ghost(Args a) {
    if (!modes::finished(g.mode(), g.options.seed.name)) return {"Finish it once, then ghosts can walk with you"};
    std::string said;
    for (const char *what : {"best_ghost", "friends_ghost"}) {
      Setting *s = Setting::find(what);
      if (!s) continue;
      if (!a.empty() && (a[0] == "on" || a[0] == "off")) s->set(a[0] == "on" ? 1.f : 0.f);
      said += std::format("{}{} {}", said.empty() ? "" : ", ", what == std::string("best_ghost") ? "your best run" : "everybody else", *s > 0 ? "is walking with you" : "is off");
    }
    if (!a.empty() && a[0] != "on" && a[0] != "off") return {"Say on or off, or press G", false};
    if (!a.empty()) Setting::save(settings_file());
    return {said};
  }

  Result practice(Args a) {
    Setting *s = Setting::find("practice_mode");
    if (!s) return {"Practice mode is not in this game", false};
    if (!a.empty() && a[0] != "on" && a[0] != "off") return {"Say on or off", false};
    if (!a.empty()) s->set(a[0] == "on" ? 1.f : 0.f), Setting::save(settings_file());
    return {*s > 0 ? "Practice mode is on. Runs do not count. Z leaves it" : "Practice mode is off"};
  }

  Result mode(Args a) {
    if (!a.empty()) {
      const modes::Mode *m = modes::by_id(a[0]);
      if (!m) return {std::format("There is no {}. Press Tab after mode to see them", a[0]), false};
      modes::pick(*m), Setting::save(settings_file());
    }
    return {std::format("{}: {}{}", modes::picked().label, modes::picked().detail, a.empty() ? "" : ", from the next trip")};
  }

  void add() {
    auto &c = g.terminal.console;
    const auto ways = [this](const afterhours::terminal::CompletionRequest &r) { return r.argument_index < 2 ? names(*g.floor) : std::vector<std::string>{}; };
    const auto stations = [](const afterhours::terminal::CompletionRequest &r) {
      std::vector<std::string> all;
      if (r.argument_index == 0) all = {"any"};
      if (r.argument_index == 0) for (const char *s : Seed::STATIONS) all.push_back(plain(s));
      return all;
    };
    const auto settings = [](const afterhours::terminal::CompletionRequest &r) {
      std::vector<std::string> all;
      if (r.argument_index == 1) return std::vector<std::string>{"on", "off"};
      for (const Setting *s : Setting::all()) all.push_back(s->name);
      return all;
    };
    c.add_command({.name = "route", .help = "The next trip from one place to another", .run = [this](Args a) { return route(a); }, .complete = ways, .usage = "route FROM TO, and any will do for either"});
    c.add_command({.name = "station", .help = "Which station you are in, or go to another one", .run = [this](Args a) { return station(a); }, .complete = stations, .usage = "station [union-sq | times-sq | fulton-st | any]"});
    c.add_command({.name = "seed", .help = "Which trip this is, or go to another one", .run = [this](Args a) { return seed(a); }, .usage = "seed [NAME]"});
    c.add_command({.name = "where", .help = "Where you are and which way you look", .run = [this](Args) { return where(); }});
    c.add_command({.name = "go", .help = "Be somewhere else", .run = [this](Args a) { return go(a); }, .complete = [this](const auto &r) { return r.argument_index ? std::vector<std::string>{} : g.floor->zones; }, .usage = "go ZONE [X D [YAW PITCH]], the way where says it"});
    c.add_command({.name = "people", .help = "How many people there are", .run = [this](Args a) { return people(a); }, .completions = {"usual"}, .usage = "people [N | usual]"});
    c.add_command({.name = "speed", .help = "How fast time goes", .run = [this](Args a) { return speed(a); }, .usage = "speed [0 to 10]"});
    c.add_command({.name = "today", .help = "What is only there some days, and whether it is there today", .run = [this](Args) { return today(); }});
    c.add_command({.name = "trains", .help = "When every train comes", .run = [this](Args) { return trains(); }});
    std::vector<std::string> playing;
    for (const modes::Mode *m : modes::all()) playing.push_back(m->id);
    c.add_command({.name = "mode", .help = "How you play", .run = [this](Args a) { return mode(a); }, .completions = playing, .usage = "mode [NAME]"});
    c.add_command({.name = "again", .help = "Start this trip again", .run = [this](Args) { return g.again(), Result{trip()}; }});
    c.add_command({.name = "practice", .help = "Practice mode, where runs do not count", .run = [this](Args a) { return practice(a); }, .completions = {"on", "off"}, .usage = "practice [on | off]"});
    c.add_command({.name = "set", .help = "Change a setting, or see them all", .run = [](Args a) { return set(a); }, .complete = settings, .usage = "set [NAME [NUMBER | on | off]]"});
    c.add_command({.name = "ghost", .help = "The runs walking beside you, or none of them", .run = [this](Args a) { return ghost(a); }, .completions = {"on", "off"}, .usage = "ghost [on | off]"});
    c.print({"Tab finishes a word or shows what fits. help says what there is. Esc closes this."});
  }
};

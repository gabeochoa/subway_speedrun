#pragma once
// Everybody who has a run on this seed, walking it at the same time as you, the way Trackmania does
// it: all of them ghosts, each in a color of their own with their name over their head, and none of
// them in anybody's way. Runs are the files the game already saves, in the friends folder or
// dropped on the window, and the folder starts empty. A ghost walks the way its run went, however
// people walk now; its keys are played again only to mark it proven, and only in this game. G turns
// the pack on and off with your own ghost.

namespace friends_ghost {

std::vector<ghosts::Trail> friends;
std::future<std::vector<ghosts::Trail>> soon;
std::string whose, said;
float said_until = 0;
int watching_other = -1;  // whose run the camera is with, once yours is done
bool showing_standings = false, looked = false;

std::filesystem::path folder() { return Tape::shelf("any").parent_path().parent_path() / "friends"; }

// Every run in the folder that is really this trip.
std::vector<ghosts::Trail> gather(Run opening, const std::string &seed, const std::string &mode) {
  std::vector<ghosts::Trail> out;
  for (const auto &[where, known] : {std::pair{folder(), false}, {folder() / seed, true}}) {
    std::error_code failed;
    std::vector<std::filesystem::path> files;
    for (const auto &file : std::filesystem::directory_iterator(where, failed))
      if (file.path().extension() == ".run") files.push_back(file.path());
    std::ranges::sort(files);
    for (const std::filesystem::path &file : files) {
      const Tape tape = Tape::load(file);
      const std::string name = shown_name(tape.name.empty() ? clean_name(file.stem().string()) : tape.name);
      if (tape.time <= 0 || name.empty() || (!tape.seed.empty() && tape.seed != seed) || (tape.mode.empty() ? "one_trip" : tape.mode) != mode || std::ranges::any_of(out, [&](const ghosts::Trail &t) { return t.name == name; })) continue;
      ghosts::Trail trail = tape.went.size() > 20 ? ghosts::kept(tape, name, seed) : ghosts::played(opening, tape, name, seed);
      if (trail.there() && tape.went.size() > 20) trail.proven = tape.rules == Tape::WALKING && tape.holds_up(opening) > 0;
      // A run from before the way it went was kept, and no longer playable: its time is still here.
      if (!trail.there() && (known || tape.seed == seed)) trail = {name, seed, tape.time, {}, false};
      if (trail.time > 0) out.push_back(std::move(trail));
    }
  }
  std::ranges::sort(out, {}, &ghosts::Trail::time);  // the fastest gets the first color, every time
  return out;
}

void look(Game &g) {
  looked = true;
  std::error_code failed;
  const bool any = std::ranges::any_of({folder(), folder() / g.options.seed.name}, [&](const std::filesystem::path &where) {
    return std::ranges::any_of(std::filesystem::directory_iterator(where, failed), [](const auto &file) { return file.path().extension() == ".run"; });
  });
  if (!any) return friends.clear();  // an empty folder does not need a copy of the station
  soon = std::async(std::launch::async, [run = g.opening, seed = g.options.seed.name, mode = g.mode().id, plan = *g.floor]() mutable {
    run.floor = &plan, run.crowd.plan = &plan;
    return gather(run, seed, mode);
  });
}

// Who is still under way, and how far they have to go.
std::vector<size_t> still_out(const Game &g) {
  std::vector<size_t> out;
  for (size_t i = 0; i < friends.size(); i++)
    if (const auto f = ghosts::now(friends[i], g.trip.lasted()); friends[i].time > g.trip.lasted() + .05f && f && f->zone >= 0 && static_cast<size_t>(f->zone) < g.floor->zones.size()) out.push_back(i);  // a run from a bigger station, or a damaged one, is not a camera
  return out;
}
float to_go(const Game &g, const ghosts::Trail &trail) {
  const auto f = ghosts::now(trail, std::min(g.trip.lasted(), trail.frames.back().t));
  return f ? std::max(0.f, g.floor->left_from(g.trip.to * g.floor->tastes, f->x, f->z)) : 0.f;
}
void watch(Game &g, int by) {
  const std::vector<size_t> out = still_out(g);
  if (out.empty()) return void(watching_other = -1);
  const auto here = std::ranges::find(out, static_cast<size_t>(std::max(watching_other, 0)));
  const int at = watching_other < 0 || here == out.end() ? 0 : static_cast<int>(here - out.begin()) + by;
  watching_other = static_cast<int>(out[static_cast<size_t>(((at % static_cast<int>(out.size())) + static_cast<int>(out.size())) % static_cast<int>(out.size()))]);
  g.fresh = true;
}

// While you watch: who is in, who is still out and how far, and whose run this is.
void standings(Game &g, Hud &h, float w, float tall) {
  ghosts::draw_tags(g, h, w, tall);
  struct Row { size_t who; bool in; float much; };
  std::vector<Row> rows;
  for (size_t i = 0; i < friends.size(); i++) if (friends[i].there()) rows.push_back({i, friends[i].time <= g.trip.lasted(), friends[i].time <= g.trip.lasted() ? friends[i].time : to_go(g, friends[i])});
  std::ranges::sort(rows, [](const Row &a, const Row &b) { return a.in != b.in ? a.in : a.much < b.much; });
  const float wide = 430, x = w - wide - 36, y = 36, high = 118 + static_cast<float>(rows.size()) * 44;
  h.box(x, y, wide, high, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::CHALK);
  h.write(h.bold, "Still under way", x + 22, y + 20, 32, Hud::CHALK);
  h.write(h.plain, std::format("You are in, {}", Hud::timer(g.trip.time)), x + 22, y + 66, 28, Hud::SOFT);
  for (size_t i = 0; i < rows.size(); i++) {
    const Row &row = rows[i];
    const float at = y + 112 + static_cast<float>(i) * 44;
    if (static_cast<int>(row.who) == watching_other) h.box(x, at - 6, wide, 44, {38, 62, 116, 240});
    raylib::DrawCircleV({(x + 34) * h.u, (at + 15) * h.u}, 8 * h.u, ghosts::palette(row.who).tag);
    h.write(h.bold, friends[row.who].name, x + 56, at, 30, Hud::CHALK);
    const std::string much = row.in ? Hud::timer(row.much) : std::format("{:.0f} m to go", row.much);
    h.write(h.plain, much, x + wide - 22 - h.wide(h.plain, much, 29), at + 1, 29, row.in ? Hud::SOFT : Hud::CHALK);
  }
  const std::string words = std::format("{}  the next one       {}  again", controls::prompt("others"), controls::prompt("again"));
  h.box(36, 36, h.wide(h.plain, words, 29) + 44, 58, Hud::BOARD);
  h.write(h.plain, words, 58, 51, 29, Hud::SOFT);
}

inline Idea idea{{
    .name = "friends_ghost",
    .about = "Everybody with a run on this seed walks it with you. G turns them on and off",
    .settle = [](Game &) { if (soon.valid()) soon.wait(); },
    .start =
        [](Game &g) {
          const std::string trip = std::format("{}:{}:{}:{}:{}", g.options.seed.name, g.options.people, g.mode().id, g.trip.from, g.trip.to);
          watching_other = -1;
          if (!g.riding() || g.station->name != g.options.seed.station() || trip == whose) return;
          whose = trip, friends.clear(), said.clear(), looked = false;
          if (const Setting *on = Setting::find("friends_ghost"); on && *on > 0) look(g);
        },
    .keys =
        [](Game &g) {
          if (g.trip.state == Trip::MADE_IT && ghosts::on(g, "friends_ghost")) {
            if (controls::pressed("others") || (watching_other >= 0 && afterhours::graphics::is_key_pressed(raylib::KEY_RIGHT))) watch(g, 1);
            else if (watching_other >= 0 && controls::pressed("others_back")) watch(g, -1);
          }
          if (!g.window || !raylib::IsFileDropped()) return;
          const raylib::FilePathList dropped = raylib::LoadDroppedFiles();
          int kept = 0;
          for (unsigned i = 0; i < dropped.count; i++) {
            const std::filesystem::path file = dropped.paths[i];
            if (file.extension() != ".run" || Tape::load(file).time == 0) continue;
            std::error_code failed;
            std::filesystem::create_directories(folder(), failed);
            std::filesystem::copy_file(file, folder() / file.filename(), std::filesystem::copy_options::overwrite_existing, failed);
            kept += !failed;
          }
          raylib::UnloadDroppedFiles(dropped);
          if (!kept) return;
          if (Setting *s = Setting::find("friends_ghost")) s->set(1);
          Setting::save(settings_file());
          said = kept == 1 ? "A run dropped in" : std::format("{} runs dropped in", kept);
          said_until = g.crowd.time() + 6;
          look(g);
        },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          if (watching_other < 0 || g.trip.state != Trip::MADE_IT) return;
          if (static_cast<size_t>(watching_other) >= friends.size() || !ghosts::now(friends[static_cast<size_t>(watching_other)], g.trip.lasted()) || friends[static_cast<size_t>(watching_other)].time <= g.trip.lasted() + .05f) watch(g, 0);
          if (watching_other < 0) return;  // the last one is in, and the card is yours again
          const ghosts::Frame f = *ghosts::now(friends[static_cast<size_t>(watching_other)], g.trip.lasted());
          if (f.zone < 0 || static_cast<size_t>(f.zone) >= g.floor->zones.size()) return void(watching_other = -1);
          // Through their own eyes, exactly as a replay does it. A camera behind them ends up
          // inside a board or a beam sooner or later, and this one never can.
          Player them;
          them.x = them.last_x = f.x, them.z = them.last_z = f.z, them.yaw = f.yaw, them.steps = them.last_steps = f.steps, them.stopped = f.stopped, them.time = g.you.time;
          them.vx = std::sin(f.yaw) * (1 - f.stopped) * 1.6f, them.vz = std::cos(f.yaw) * (1 - f.stopped) * 1.6f;
          v = them.eyes(v.aspect, 0, *g.floor, {f.sx, f.sz}, 0, 0, menu::steps_in_camera_setting);
          seen = g.floor->sees[static_cast<size_t>(f.zone)];
          g.view.whole = true;
          if (!showing_standings) showing_standings = true, g.hud.instead = [&g](float w, float tall) { standings(g, g.hud, w, tall); };
        },
    .things =
        [](Game &g, const View &v, const Zones &seen) {
          if (watching_other < 0 && showing_standings) showing_standings = false, g.hud.instead = nullptr;
          if (soon.valid() && soon.wait_for(std::chrono::seconds(0)) == std::future_status::ready) {
            friends = soon.get();
            if (!said.empty()) said = !modes::finished(g.mode(), g.options.seed.name) ? "Finish it once, then they can walk with you" : friends.empty() ? "None of those runs is this trip" : std::format("{} walking with you", friends.size() == 1 ? "One run is" : std::format("{} runs are", friends.size())), said_until = g.crowd.time() + 6;
          }
          if (!looked && g.riding() && g.station->name == g.options.seed.station())
            if (const Setting *on = Setting::find("friends_ghost"); on && *on > 0) look(g);  // turned on mid-trip
          if (!ghosts::on(g, "friends_ghost")) return;
          for (size_t i = 0; i < friends.size(); i++) ghosts::show(g, friends[i], friends[i].name, ghosts::palette(i), v, seen);
        },
    .hud =
        [](Game &g, Hud &h, float, float) {
          // Who is here, while the doors are still shut, and then out of the way.
          if (g.watching) return;
          if (!said.empty() && g.crowd.time() < said_until) {
            const auto at = h.board(72);
            if (at) h.write(h.plain, said, at->x + 22, at->y + 23, 27, Hud::CHALK);
            return;
          }
          if (!ghosts::on(g, "friends_ghost")) return;
          if (g.trip.state == Trip::MADE_IT) {
            const size_t out = still_out(g).size();
            if (!out || watching_other >= 0) return;
            const auto at = h.board(72);
            if (at) h.write(h.bold, std::format("{}  watch the others, {} still out", controls::prompt("others"), out), at->x + 22, at->y + 23, 28, Hud::CHALK);
            return;
          }
          if (friends.empty() || g.trip.state != Trip::RIDING) return;
          const auto at = h.board(64 + static_cast<float>(std::min<size_t>(friends.size(), 8)) * 40);
          if (!at) return;
          h.write(h.bold, std::format("{} on this seed", friends.size() == 1 ? "One run" : std::format("{} runs", friends.size())), at->x + 22, at->y + 20, 30, Hud::CHALK);
          for (size_t i = 0; i < std::min<size_t>(friends.size(), 8); i++) {
            const float y = at->y + 64 + static_cast<float>(i) * 40;
            raylib::DrawCircleV({(at->x + 34) * h.u, (y + 15) * h.u}, 8 * h.u, ghosts::palette(i).tag);
            h.write(h.bold, friends[i].name, at->x + 56, y, 29, Hud::CHALK);
            if (friends[i].proven) h.write(h.plain, "proven", at->x + 64 + h.wide(h.bold, friends[i].name, 29), y + 5, 21, Hud::FAR);
            const std::string time = Hud::timer(friends[i].time);
            h.write(h.plain, time, at->x + Hud::BOARD_WIDE - 24 - h.wide(h.plain, time, 29), y, 29, Hud::SOFT);
          }
        },
    .usual = 0,
    .always = true,
}};

}  // namespace friends_ghost

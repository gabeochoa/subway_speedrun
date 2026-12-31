#pragma once
// You wait in the train, the way you would. This file is included once, after the ideas,
// because it has to ask them what they would put in a car before that car is shown.
//
// The plan and the shortest routes come first, since those name the real trip. The car, its
// baked light, the station's light grid and the things ideas put in that car follow, and
// that's the first picture. Everything else is behind the tunnel walls: the other route
// tastes and crowd on their own thread, piece files prepared by two workers, and GPU and
// audio uploads in small slices between pictures.
//
// A loading ride never steps the real Run. Its walk is cosmetic and ends where the trip
// begins, so the clock, tapes, ghosts, seeds and films are the ones that were there before.
// Scripts, films, pictures, benchmarks, the hall, five trips in a row and the terminal keep
// the synchronous path. A chain needs the old floor to choose its first leg exactly, and a
// test needs everything there when it asks.
#include <condition_variable>
#include <deque>
#include <mutex>
#include <set>

struct Game::Loading {
  struct Pending {
    Seed seed;
    std::shared_ptr<Station> station;
    std::shared_ptr<FloorPlan> plan;
    std::unique_ptr<Clocks> clocks;
    std::vector<CrowdView::Seat> riders;
    size_t zone = 0;
    int train = -1;
    const modes::Mode *mode = nullptr;
    int people = 0, cores = 0, dead = -1;
    bool own = false, changed = false, alone = true;
    Run partial, final_run;
    std::atomic<int> stage{0};  // 1: the trip is named. 2: routes and crowd are done
    std::atomic<bool> scene_ready{false}, dropped{false};
    bool discovered = false, crowd_hidden = false, final_discovery = false;
    std::set<std::string> required;
  };

  std::map<std::string, std::shared_ptr<Station>> stations;
  std::shared_ptr<Pending> pending;
  std::vector<std::shared_ptr<Pending>> abandoned;
  std::vector<PersonKind> kinds;
  std::mutex kinds_lock;
  std::condition_variable kinds_wake;
  bool kinds_ready = false;

  // Piece files on their way to the graphics card.
  std::mutex lock;
  std::condition_variable wake;
  std::deque<std::pair<std::shared_ptr<Station>, std::string>> to_prepare;
  std::deque<std::pair<std::shared_ptr<Station>, Rooms::Prepared>> prepared;
  std::set<std::pair<Station *, std::string>> queued, done;
  std::optional<std::pair<std::shared_ptr<Station>, Rooms::Prepared>> uploading;
  std::vector<std::jthread> workers;
  std::jthread audio;
  bool stopping = false;

  // What's on the screen now.
  bool scene = false, street = false;
  float distance = 0, time = 0, portal_s = 0, last_gone = 0, settling = -1;
  Spot settle_from{};
  int train = -1, joints = 0;
  size_t zone = 0;
  Player walk;
  Spot start{};
  std::set<std::string> shown;
  std::vector<CrowdView::Seat> riders;
  std::string scene_station;
  Seed scene_seed;
  double frame_began = 0, worst_frame = 0;
  int frames = 0;

  Loading() {
    for (int i = 0; i < 2; i++)
      workers.emplace_back([this] {
        for (;;) {
          std::pair<std::shared_ptr<Station>, std::string> job;
          {
            std::unique_lock held(lock);
            wake.wait(held, [&] { return stopping || !to_prepare.empty(); });
            if (stopping) return;
            job = to_prepare.front(), to_prepare.pop_front();
          }
          Rooms::Prepared out = job.first->rooms.prepare(job.second);
          std::lock_guard held(lock);
          prepared.push_back({job.first, std::move(out)});
        }
      });
  }
  ~Loading() {
    {
      std::lock_guard held(lock);
      stopping = true;
    }
    wake.notify_all();
    workers.clear();
  }

  void queue(const std::shared_ptr<Station> &station, const std::string &name, bool first = false) {
    if (name.empty() || station->rooms.have(name)) return;
    station->rooms.piece(name);  // the placeholder, on the drawing thread
    std::lock_guard held(lock);
    if (done.contains({station.get(), name})) return;
    if (!queued.insert({station.get(), name}).second) {
      if (first) if (auto it = std::ranges::find_if(to_prepare, [&](const auto &j) { return j.first == station && j.second == name; }); it != to_prepare.end()) { auto job = *it; to_prepare.erase(it), to_prepare.push_front(job); }
      return;
    }
    if (first) to_prepare.push_front({station, name});
    else to_prepare.push_back({station, name});
    wake.notify_one();
  }
  void drain_waiting(const std::shared_ptr<Station> &station) {
    const std::vector<std::string> names = std::exchange(station->rooms.waiting, {});
    for (const std::string &name : names) queue(station, name);
  }
  bool piece_done(Station *station, const std::string &name) {
    if (station->rooms.have(name)) return true;
    std::lock_guard held(lock);
    return done.contains({station, name});
  }
  bool pieces_busy() {
    std::lock_guard held(lock);
    return uploading || !to_prepare.empty() || !prepared.empty();
  }
  // Uploads for up to this long. A piece that isn't prepared yet waits for a worker rather
  // than holding the picture up.
  void pump_pieces(double budget_ms) {
    const double began = loading_times::now();
    while (loading_times::now() - began < budget_ms) {
      if (!uploading) {
        std::lock_guard held(lock);
        if (prepared.empty()) return;
        uploading = std::move(prepared.front()), prepared.pop_front();
      }
      auto &[station, out] = *uploading;
      const std::string name = out.name;
      if (!station->rooms.put_up(out, std::max(.5, budget_ms - (loading_times::now() - began)))) return;
      if (name == station->light_piece && station->rooms.pieces[name].grid.axis[0]) station->light = station->rooms.pieces[name].grid;
      {
        std::lock_guard held(lock);
        queued.erase({station.get(), name}), done.insert({station.get(), name});
      }
      uploading.reset();
    }
  }
};

inline Game::Game(const Options &o) : loading(o.ride ? make_loading(o) : nullptr), cores(std::max(0, o.cores - 1)), film(o.width, o.height, o.scale, o.samples), options(o) {
  film.on = !o.clean;
  if (!o.keys.empty()) script = Tape::load(o.keys);
  if (loading) loading_first();
  else enter();
}
inline Game::~Game() { forget(); }
inline void Game::loading_audio() { if (loading && loading->audio.joinable()) loading->audio.join(); }

namespace loading_detail {
inline std::shared_ptr<Station> shell(Game::Loading &l, const std::string &name) {
  auto [it, fresh] = l.stations.try_emplace(name);
  if (fresh) it->second = std::make_shared<Station>(), it->second->name = name, it->second->rooms.deferred = true;
  return it->second;
}
}  // namespace loading_detail

inline void loading_start_thread(Game::Loading &, const std::shared_ptr<Game::Loading::Pending> &);
inline std::unique_ptr<Game::Loading> Game::make_loading(const Options &o) {
  if (modes::picked().starting || modes::picked().chains) return nullptr;
  auto l = std::make_unique<Loading>();
  auto p = std::make_shared<Loading::Pending>();
  p->seed = o.seed, p->people = o.people, p->cores = o.cores, p->mode = &modes::picked();
  p->station = loading_detail::shell(*l, o.room.empty() ? o.seed.station() : o.room);
  l->pending = p;
  l->audio = std::jthread([] { if (!afterhours::IsAudioDeviceReady()) afterhours::InitAudioDevice(); });
  // The thread body is in loading_people's helper below; a first trip starts it here, before
  // HUD fonts, people, footage and sprites load on the main thread.
  loading_start_thread(*l, p);
  return l;
}

inline void loading_start_thread(Game::Loading &l, const std::shared_ptr<Game::Loading::Pending> &p) {
  std::thread([&l, p] {
    loading_times::Span timed("pending plan and crowd");
    Station &station = *p->station;
    auto plan = std::make_shared<FloorPlan>(FloorPlan::read("resources/rooms/" + station.name + ".plan", false));
    if (station.plan_pieces.empty()) {
      plan->carry_heights();  // things stand where they always stood, before this seed's blocks
      station.plan = std::move(plan);
      lay_out(station);
      p->plan = std::move(station.plan);
    } else p->plan = std::move(plan);
    FloorPlan &f = *p->plan;
    p->dead = station.seed_floor(f, p->seed.name, p->seed.number(), false, p->changed);
    f.finish_floor();
    f.find_routes(true);
    {
      std::unique_lock held(l.kinds_lock);
      l.kinds_wake.wait(held, [&] { return l.kinds_ready; });
    }
    Run &r = p->partial;
    r.floor = &f, r.crowd.plan = &f, r.crowd.kinds = l.kinds, r.crowd.seed = p->seed.number();
    r.trip.plan(f, p->seed.number());
    const Spot start = r.trip.first_step(f);
    r.you.goal = static_cast<int>(r.trip.to), r.you.want = r.trip.want, r.you.x = start.x, r.you.z = start.z;
    r.you.yaw = r.trip.came >= 0 ? r.to_platform(r.trip.came) : static_cast<float>(f.way(r.trip.to * f.tastes, static_cast<size_t>(f.cell(start.x, start.z)))) / 254.f * 2 * PI_F;
    r.you.x = r.you.last_x = start.x, r.you.z = r.you.last_z = start.z, r.you.alone = p->alone;
    r.doors();
    p->stage = 1;
    loading_times::mark("trip named");
    // The car gets the machine first. Remaining routes would otherwise take every core
    // while two workers are trying to prepare the only pieces anybody can see.
    while (!p->scene_ready && !p->dropped) std::this_thread::sleep_for(std::chrono::milliseconds(2));
    f.find_routes();
    Run &done = p->final_run;
    done.you.alone = p->alone, done.you.can_hurry = p->mode->can_hurry, done.crowd.pace_rule = p->mode->pace;
    Workers cores(std::max(0, p->cores - 1));
    done.begin(f, l.kinds, p->seed.number(), p->people > 0 ? p->people : modes::crowd_for(p->seed, f), station.start, cores);
    p->stage = 2;
    loading_times::mark("routes and crowd done");
  }).detach();  // the pending trip keeps itself alive; owning the thread inside it would join itself
}

namespace loading_detail {

// The camera the loading walk sees from, with the train carrying it the way the real one does.
inline View camera(Game &g, Player &walk) {
  const Spot s = g.floor->shift[g.floor->zone[static_cast<size_t>(g.floor->cell(walk.x, walk.z))]];
  Berth::Moved m{{s.x, s.z}};
  if (const int t = g.floor->car[g.floor->zone[static_cast<size_t>(g.floor->cell(walk.x, walk.z))]]; t >= 0) {
    m = g.floor->trains[static_cast<size_t>(t)].carry({walk.x, walk.z}, g.gone[static_cast<size_t>(t)]);
    m.at.x += s.x - walk.x, m.at.z += s.z - walk.z;
  }
  View v = walk.eyes(static_cast<float>(g.film.out.w) / static_cast<float>(g.film.out.h), 0, *g.floor, m.at, m.up, m.turn, menu::steps_in_camera_setting);
  return v;
}

// Is this place in the picture? A rider who arrives late only joins when the answer is no.
inline bool in_picture(const View &v, float x, float z) {
  const float fx = v.cam.target.x - v.cam.position.x, fz = v.cam.target.z - v.cam.position.z, fl = std::hypot(fx, fz);
  const float dx = x - v.cam.position.x, dz = z - v.cam.position.z;
  const float ahead = (dx * fx + dz * fz) / fl, side = std::fabs((dx * fz - dz * fx) / fl);
  return ahead > -.5f && side <= std::max(ahead, 0.f) * std::tan(v.cam.fovy * DEG2RAD * .5f) * v.aspect * 1.15f + 1.2f;
}

}  // namespace loading_detail

// Whether this trip can ride in, and if so, starting it. False keeps today's synchronous path.
inline bool Game::loading_people(int n) {
  if (sync_loading || mode_state.next || room() == "hall" || !options.ride) return false;
  const modes::Mode &chosen = mode_state.pending ? *mode_state.pending : mode_state.own && options.seed == mode_state.base ? mode() : modes::picked();
  if (chosen.starting || chosen.chains) return false;
  // A new trip on a floor that's already here is as instant as it always was.
  if (!in_tunnel && station && station->name == room() && floor && floor->routes_ready()) {
    bool changed = false;
    const std::vector<std::string> groups = floor->chosen(options.seed.name, options.seed.number());
    std::vector<uint8_t> want;
    for (const auto &b : floor->blocks)
      if (!b.some.group.empty()) want.push_back(std::ranges::contains(groups, b.some.group));
    uint32_t h = (options.seed.number() ^ 0x5eed) * 2654435769u; h ^= h >> 16; h *= 2246822519u; h ^= h >> 13;
    bool kept = false;
    for (std::string_view k : {"48", "8", "5", "11", "1", "4", "14", "51", "UNIONSQ", "K7MPXR", "ABCDEF"}) kept |= options.seed.name == k;
    const int dead = !kept && !station->escalators.empty() && h % 8 == 0 ? static_cast<int>((h >> 8) % station->escalators.size()) : -1;
    changed = want != floor->blocks_now || dead != station->dead_bank;
    if (!changed) return false;
  }
  if (mode().chains && mode_state.leg > 0 && options.seed == mode_state.seed) options.seed = mode_state.base;
  forget();
  options.people = std::clamp(n, 0, 100000);
  const bool own = mode_state.pending || (mode_state.own && options.seed == mode_state.base);
  mode_state.begin(chosen, options.seed), mode_state.own = own;
  if (loading->pending) loading->pending->dropped = true, loading->abandoned.push_back(loading->pending);
  auto p = std::make_shared<Loading::Pending>();
  p->seed = options.seed, p->people = options.people, p->cores = options.cores, p->mode = &chosen, p->own = own, p->alone = you.alone && !watching;
  p->station = loading_detail::shell(*loading, room());
  loading->pending = p;
  in_tunnel = true, portal = false, ui_no_fade = false, ui_kind = 0, ui_pending = 0;
  watching = nullptr;
  loading_start_thread(*loading, p);
  return true;
}

namespace loading_detail {

// Asks every idea what it would put here, with pieces only written down by name. What lands
// in your car is what the first picture waits for; the rest joins the background queue.
inline void discover(Game &g, const std::shared_ptr<Game::Loading::Pending> &p) {
  auto &l = *g.loading;
  const bool elsewhere = g.station != p->station || g.floor != p->plan.get();
  auto visible_station = g.station;
  auto visible_plan = visible_station ? visible_station->plan : nullptr;
  auto visible_clocks = std::move(g.clocks);
  Run visible;
  if (elsewhere && g.floor) visible = std::move(static_cast<Run &>(g));
  g.station = p->station, g.station->plan = p->plan;
  static_cast<Run &>(g) = p->partial;
  g.options.seed = p->seed;
  p->station->apply_seed(p->seed.name, p->seed.number(), p->dead, p->changed);
  if (p->clocks) g.clocks = std::move(p->clocks);
  else g.hang_clocks();
  p->train = g.trip.came;
  p->zone = g.floor->zone[g.here()];
  Zones seen = p->train >= 0 ? Zones{} : g.floor->sees[p->zone];
  seen.set(p->zone);
  Player walk = g.you;
  const View v = camera(g, walk);
  take_seats(g, p->seed.number(), g.view, v.cam.position, seen, g.view.sitters);
  Idea::each(&More::people, g, g.view.sitters);
  std::erase_if(g.view.sitters, [&](const CrowdView::Seat &s) { return g.floor->zone[static_cast<size_t>(g.floor->cell(s.x, s.z))] != p->zone; });
  p->riders = g.view.sitters;
  g.view.you = {g.you.x, -200, g.you.z, g.you.yaw, 0, 0, 1, static_cast<float>(g.view.you_kind) + .45f, 0, 0};
  g.view.prepare(g.crowd, v, 0, 1, g.cores, g.gone, seen);
  g.place_trains(seen), g.run_escalators(), g.clocks->update(*g.floor, g.trip), hand_out_bags(g.view, g.station->rooms), let_the_rats_out(g, p->seed.number(), seen, g.station->rooms);
  g.sprites.face(v), Idea::each(&More::things, g, v, seen);
  g.sprites.clear(), g.film.make_looks(v), g.view.ghosts.clear();
  l.drain_waiting(p->station);
  if (!p->station->light_piece.empty()) p->required.insert(p->station->light_piece);
  if (p->train >= 0) {
    const Berth &b = g.floor->trains[static_cast<size_t>(p->train)];
    const int kind = b.services[static_cast<size_t>(g.crowd.doors.showing[static_cast<size_t>(p->train)])].car;
    const Car &car = g.floor->cars[static_cast<size_t>(kind >= 0 ? kind : b.car)];
    for (const char *part : {"", "_leaf", "_front", "_headlight", "_taillight"}) p->required.insert(car.name + part);
    for (const char *name : {"phone", "backpack", "messenger", "tote", "thank_you", "paper_bag"}) p->required.insert(name);
  } else {
    for (const std::string &name : p->station->plan_pieces)
      if ((p->station->rooms.pieces[name].zones & seen).any()) p->required.insert(name);  // the entrance and the first flight, which is what you can see from the top
  }
  for (const auto &[name, piece] : p->station->rooms.pieces)
    if (std::ranges::any_of(piece.placed, [&](const Placed &q) { return q.own > 0 && seen[static_cast<size_t>(q.own) - 1]; })) p->required.insert(name);
  for (const std::string &name : p->required) l.queue(p->station, name, true);
  for (const std::string &name : p->station->plan_pieces) l.queue(p->station, name);
  for (const auto &[name, piece] : p->station->rooms.pieces) if (!piece.vao) l.queue(p->station, name);
  p->clocks = std::move(g.clocks);
  p->discovered = true;
  if (elsewhere) {
    g.station = visible_station;
    if (g.station) g.station->plan = visible_plan;
    g.clocks = std::move(visible_clocks);
    if (visible.floor) static_cast<Run &>(g) = std::move(visible);
  }
}

inline void install_scene(Game &g, const std::shared_ptr<Game::Loading::Pending> &p) {
  auto &l = *g.loading;
  g.station = p->station, g.station->plan = p->plan, g.clocks = std::move(p->clocks);
  static_cast<Run &>(g) = p->partial;
  g.options.seed = p->seed;
  l.scene = true, l.scene_station = p->station->name, l.scene_seed = p->seed, l.train = p->train, l.zone = p->zone, l.street = p->train < 0;
  l.walk = g.you, l.walk.alone = false, l.start = {g.you.x, g.you.z}, l.distance = l.time = 0, l.settling = -1, l.joints = 0;
  l.riders = p->riders;
  l.shown = p->required;
  if (!p->station->light_piece.empty() && !l.street) l.shown.erase(p->station->light_piece);
  g.opening = static_cast<Run &>(g);
  g.fresh = true, g.in_tunnel = true, g.portal = false;
  g.view.hidden.clear();
  p->scene_ready = true;
  loading_times::mark(l.street ? "street scene ready" : "car scene ready");
}

}  // namespace loading_detail

inline void Game::loading_first() {
  {
    std::lock_guard held(loading->kinds_lock);
    loading->kinds = view.kinds, loading->kinds_ready = true;
  }
  loading->kinds_wake.notify_all();
  auto p = loading->pending;
  mode_state.begin(*p->mode, p->seed);
  film.warm(), film.warm_picture(view);
  if (!options.seed_asked || !options.menu.empty())
    for (bool bold : {true, false})
      for (int size : {64, 128, 256, 448}) {
        auto &font = menu.fonts[{bold, size}];
        font = raylib::LoadFontEx(bold ? "resources/fonts/LiberationSans-Bold.ttf" : "resources/fonts/LiberationSans-Regular.ttf", size, nullptr, 0);
        raylib::GenTextureMipmaps(&font.texture), raylib::SetTextureFilter(font.texture, raylib::TEXTURE_FILTER_TRILINEAR);
      }
  // Nothing has been drawn yet, so this wait is the first picture's whole cost. People and
  // shaders already overlapped the plan; the car pieces are the only uploads it waits for.
  while (p->stage < 1) std::this_thread::sleep_for(std::chrono::milliseconds(1));
  loading_detail::discover(*this, p);
  station = p->station;  // discover put it back only if there was somewhere to put back
  p->station->rooms.first_pictures();
  while (!std::ranges::all_of(p->required, [&](const std::string &name) { return loading->piece_done(p->station.get(), name); })) {
    loading->pump_pieces(50);
    std::this_thread::sleep_for(std::chrono::milliseconds(1));
  }
  loading_detail::install_scene(*this, p);
}

inline void Game::loading_admit() {
  if (view.hidden.empty() || !floor) return;
  const View v = you.eyes(static_cast<float>(film.out.w) / static_cast<float>(film.out.h), 0, *floor, where().at, where().up, where().turn, menu::steps_in_camera_setting);
  std::erase_if(view.hidden, [&](size_t i) {
    if (i >= crowd.x.size()) return true;
    const size_t cell = static_cast<size_t>(floor->cell(crowd.x[i], crowd.z[i]));
    Spot at{crowd.x[i] + floor->shift[floor->zone[cell]].x, crowd.z[i] + floor->shift[floor->zone[cell]].z};
    if (const int t = floor->car[floor->zone[cell]]; t >= 0) {
      const auto m = floor->trains[static_cast<size_t>(t)].carry({crowd.x[i], crowd.z[i]}, gone[static_cast<size_t>(t)]);
      at = {m.at.x + floor->shift[floor->zone[cell]].x, m.at.z + floor->shift[floor->zone[cell]].z};
    }
    return !loading_detail::in_picture(v, at.x, at.z);
  });
}

inline void Game::loading_tick(float dt) {
  auto &l = *loading;
  l.time += dt;
  if (!l.street && l.scene) l.distance += dt * 13.5f;
  // The menu's own time and springs, without stepping a station that isn't there yet.
  if (menu.open) {
    menu.time += dt;
    if (menu.shown_day != daily::today().seed()) {
      menu.shown_day = daily::today().seed();
      if (menu.page == menu::Menu::Main || menu.page == menu::Menu::PlayPage || menu.page == menu::Menu::Daily) menu.rebuild(*this);
    }
    const auto &look = menu.look();
    for (float left = dt; left > 0;) {
      const float h = std::min(left, 1 / 240.f);
      left -= h;
      menu.vel += (look.stiff * (static_cast<float>(menu.at) - menu.pos) - look.damp * menu.vel) * h, menu.pos += menu.vel * h;
      menu.ring_vel += (look.stiff * (menu.ring_to - menu.ring) - look.damp * menu.ring_vel) * h, menu.ring += menu.ring_vel * h;
    }
  }
  std::erase_if(l.abandoned, [](const auto &p) { return p->stage >= 2; });
  auto p = l.pending;
  if (!p) return;
  { loading_times::Span timed("tick discover"); if (p->stage >= 1 && !p->discovered) loading_detail::discover(*this, p); }
  if (p->discovered) l.drain_waiting(p->station);
  // Six milliseconds of uploads a picture, at sixty pictures a second. The car draw itself
  // is a few more, which leaves the picture comfortably inside its sixteen.
  { loading_times::Span timed("tick pump pieces"); l.pump_pieces(2.5); }
  { loading_times::Span timed("tick pump sounds"); if (live_sounds) live_sounds->pump(1.5); }
  const bool mine = l.scene && l.scene_station == p->station->name && l.scene_seed == p->seed && station == p->station && floor == p->plan.get();
  if (p->discovered && !mine && std::ranges::all_of(p->required, [&](const std::string &name) { return l.piece_done(p->station.get(), name); })) {
    p->station->rooms.first_pictures();
    loading_detail::install_scene(*this, p);
    return;
  }
  if (!mine || p->stage < 2 || l.pieces_busy() || !p->station->rooms.waiting.empty() || (live_sounds && !live_sounds->loaded())) return;
  // Everything is here. Step back to where the trip begins, because a tape has to be able
  // to play this run again and loading was never part of it.
  if (l.settling < 0 && std::hypot(l.walk.x - l.start.x, l.walk.z - l.start.z) > .08f) { l.settling = 0, l.settle_from = {l.walk.x, l.walk.z}; return; }
  if (l.settling >= 0 && l.settling < 1) {
    l.settling = std::min(1.f, l.settling + dt / .9f);
    const float k = l.settling * l.settling * (3 - 2 * l.settling);
    l.walk.x = l.walk.last_x = l.settle_from.x + (l.start.x - l.settle_from.x) * k;
    l.walk.z = l.walk.last_z = l.settle_from.z + (l.start.z - l.settle_from.z) * k;
    if (l.settling < 1) return;
  }
  const float yaw = l.walk.yaw, pitch = l.walk.pitch;
  static_cast<Run &>(*this) = std::move(p->final_run);
  station->rooms.deferred = false, station->rooms.only = nullptr;
  if (riding()) drop_litter(*floor, options.seed.number(), station->rooms);
  fresh = true, over = false, splits = {}, hud.pages.now = 0, watching = nullptr, tape = {}, by_hand = true;
  mode_state.counted = counts();
  if (riding() && mode().began) mode().began(*this);
  light_modifiers();
  opening = *this;
  // Standing riders who happen to be in front of you join when you look away. Everybody
  // seated was here from the first picture.
  {
    Player at = you;
    at.yaw = yaw, at.pitch = pitch;
    const View v = loading_detail::camera(*this, at);
    for (size_t i = 0; i < crowd.x.size(); i++) {
      const size_t cell = static_cast<size_t>(floor->cell(crowd.x[i], crowd.z[i]));
      if (floor->zone[cell] != l.zone) continue;
      Spot where{crowd.x[i] + floor->shift[l.zone].x, crowd.z[i] + floor->shift[l.zone].z};
      if (l.train >= 0) {
        const auto m = floor->trains[static_cast<size_t>(l.train)].carry({crowd.x[i], crowd.z[i]}, gone[static_cast<size_t>(l.train)]);
        where = {m.at.x + floor->shift[l.zone].x, m.at.z + floor->shift[l.zone].z};
      }
      if (loading_detail::in_picture(v, where.x, where.z)) view.hidden.insert(i);
    }
  }
  you.yaw = yaw, you.pitch = pitch;  // the tape writes this down, so a replay looks where you looked
  work_it_out();
  Idea::each(&More::start, *this);
  l.pending.reset();
  in_tunnel = false;
  if (menu.open) menu.ambient = opening, menu.held.reset();
  else if (l.train >= 0) {
    const Berth &b = floor->trains[static_cast<size_t>(l.train)];
    portal = true, l.portal_s = b.how_far({you.x, you.z}) + gone[static_cast<size_t>(l.train)] + b.drives * 18, l.last_gone = gone[static_cast<size_t>(l.train)];
  }
  if (!menu.open) ui_pending = 2;
  ui_state = trip.state;
  loading_times::mark("station ready");
}

inline void Game::loading_cancel() {
  if (loading && loading->pending) loading->pending->dropped = true, loading->abandoned.push_back(loading->pending), loading->pending.reset();
  in_tunnel = portal = false;
  if (station) station->rooms.deferred = false, station->rooms.only = nullptr;
}

inline void Game::loading_keys(float dt) {
  auto &l = *loading;
  if (l.settling >= 0) return;
  controls::edges.update(0);
  auto held = [](const char *id) { return controls::down(id) ? 1.f : 0.f; };
  float forward = held("forward") - held("back"), right = held("right") - held("left");
  raylib::Vector2 look = raylib::GetMouseDelta();
  if (afterhours::input::is_gamepad_available(0)) {
    auto stick = [](int a) { float v = afterhours::input::get_gamepad_axis_mvt(0, static_cast<raylib::GamepadAxis>(a)); return std::fabs(v) < .15f ? 0.f : v; };
    forward -= stick(raylib::GAMEPAD_AXIS_LEFT_Y), right += stick(raylib::GAMEPAD_AXIS_LEFT_X);
    look.x += stick(raylib::GAMEPAD_AXIS_RIGHT_X) * 900 * dt, look.y += stick(raylib::GAMEPAD_AXIS_RIGHT_Y) * 600 * dt;
  }
  look.x *= menu::look_speed_setting, look.y *= menu::look_speed_setting;
  Player &w = l.walk;
  w.yaw -= look.x * .0024f, w.pitch = std::clamp(w.pitch - look.y * .0020f, -1.2f, .7f);
  const float len = std::max(1.f, std::hypot(forward, right)), speed = Player::WALK * (controls::down("hurry") ? 1.35f : 1.f);
  const float vx = (std::sin(w.yaw) * forward - std::cos(w.yaw) * right) / len * speed, vz = (std::cos(w.yaw) * forward + std::sin(w.yaw) * right) / len * speed;
  w.vx += (vx - w.vx) * std::min(1.f, dt * 8), w.vz += (vz - w.vz) * std::min(1.f, dt * 8);
  w.time += dt;
  auto room = [&](float x, float z) {
    if (floor->zone[static_cast<size_t>(floor->cell(x, z))] != l.zone) return false;
    // Your own car, not the whole train: the end doors stay shut.
    if (l.train >= 0) {
      const Berth &b = floor->trains[static_cast<size_t>(l.train)];
      const Car &car = floor->cars[static_cast<size_t>(b.car)];
      const float mine = std::floor(b.how_far(l.start) / car.pitch), at = b.how_far({x, z});
      if (at < mine * car.pitch + .3f || at > (mine + 1) * car.pitch - .65f) return false;
    }
    return Player::fits(crowd, x, z, w.vx, w.vz, Player::SIDEWAYS);
  };
  const float nx = w.x + w.vx * dt, nz = w.z + w.vz * dt;
  if (room(nx, w.z)) w.x = nx; else w.vx = 0;
  if (room(w.x, nz)) w.z = nz; else w.vz = 0;
  w.last_x = w.x, w.last_z = w.z, w.last_steps = w.steps;
  w.steps += std::hypot(w.vx, w.vz) * dt / w.stride() * 2;
  w.stopped = std::clamp(w.stopped + (std::hypot(w.vx, w.vz) < .5f ? dt : -dt) / .25f, 0.f, 1.f);
}

// The tunnel itself: walls, cables, columns and lamps, all of it real tunnel furniture and
// none of it a sign. It runs past at the train's speed while the station loads, and then the
// mouth of it stands still in the world while the real train carries you through it.
inline void Game::loading_tunnel(const View &v) {
  auto &l = *loading;
  if (l.train < 0 || !floor) return;
  const Berth &b = floor->trains[static_cast<size_t>(l.train)];
  const Spot shift = floor->shift[static_cast<size_t>(b.zone)];
  const float me = b.how_far({in_tunnel ? l.walk.x : you.x, in_tunnel ? l.walk.z : you.z}) + gone[static_cast<size_t>(l.train)];
  float ahead_limit = 48;
  if (portal) {
    l.distance += (gone[static_cast<size_t>(l.train)] - l.last_gone) * b.drives, l.last_gone = gone[static_cast<size_t>(l.train)];
    ahead_limit = (l.portal_s - me) * b.drives;
    if (ahead_limit < -35) { portal = false; return; }
  }
  auto at = [&](float ahead, float out, float up) {
    const Stand on = b.track(me + ahead * b.drives);
    const Spot p = on.at.at(out, 0);
    return raylib::Vector3{p.x + shift.x, on.y + up, p.z + shift.z};
  };
  auto upright = [&](float from, float to, float out, float low, float high, const Sprites::Color &c) {
    from = std::max(from, -48.f), to = std::min(to, ahead_limit);
    for (float s = from; s < to - .01f; s += 6) {
      const float e = std::min(to, s + 6);
      sprites.quad({at(s, out, low), at(e, out, low), at(e, out, high), at(s, out, high)}, c);
    }
  };
  const float smear = in_tunnel ? .3f : .2f;
  auto passing = [&](float ahead, float half, float out, float low, float high, const Sprites::Color &c) {
    for (float k : {0.f, .5f, 1.f}) upright(ahead - half - smear * k / 2, ahead + half + smear * k / 2, out, low, high, {c.r, c.g, c.b, c.a * half * 2 / (half * 2 + smear) * .62f + .02f, c.glow});
  };
  auto every = [&](float metres, auto &&draw) {
    const int first = static_cast<int>(std::floor((l.distance - 48) / metres));
    for (int i = first; static_cast<float>(i) * metres < l.distance + 48; i++) {
      const float ahead = static_cast<float>(i) * metres - l.distance;
      if (ahead < ahead_limit) draw(ahead, Crowd::scramble(static_cast<uint32_t>(i + 5000)));
    }
  };
  for (float s : {-1.f, 1.f}) {
    upright(-48, 48, s * 2.75f, -1.2f, 3.6f, {.010f, .010f, .009f, 1, 0});
    for (float up : {.55f, 1.2f, 1.32f, 2.5f}) upright(-48, 48, s * 2.7f, up, up + .035f, {.030f, .028f, .025f, 1, 0});
    every(3.05f, [&](float ahead, uint32_t) { passing(ahead, .12f, s * 2.66f, -1.2f, 3.6f, {.034f, .031f, .027f, 1, 0}); });
  }
  // A ceiling and a track bed, so the end windows aren't looking into nothing.
  for (float s = -48; s < std::min(48.f, ahead_limit) - .01f; s += 6) {
    const float e = std::min({48.f, ahead_limit, s + 6});
    sprites.quad({at(s, -2.75f, 3.6f), at(e, -2.75f, 3.6f), at(e, 2.75f, 3.6f), at(s, 2.75f, 3.6f)}, {.008f, .008f, .008f, 1, 0});
    sprites.quad({at(s, -2.75f, -1.2f), at(e, -2.75f, -1.2f), at(e, 2.75f, -1.2f), at(s, 2.75f, -1.2f)}, {.012f, .011f, .010f, 1, 0});
  }
  for (float s : {-1.f, 1.f})
    every(s == b.side ? 9.2f : 11.6f, [&](float ahead, uint32_t dice) {
      const bool blue = Crowd::share(dice, 1) < .16f;  // where the emergency phone hangs
      if (Crowd::share(dice, 2) < .08f) return;        // that one is out
      const Sprites::Color lamp = blue ? Sprites::Color{.5f, 1.4f, 7.5f, 1, 0} : Sprites::Color{8.6f, 7.2f, 4.8f, 1, 0};
      const float half = .09f + smear / 2, up = blue ? 1.5f : 2.05f;
      upright(ahead - half, ahead + half, s * 2.6f, up, up + .11f, lamp);
      sprites.add(at(ahead, s * 2.55f, up + .05f), .9f, {lamp.r * .035f, lamp.g * .035f, lamp.b * .035f, 1, 1}, Sprites::SOFT);
    });
  (void)v;
}

inline void Game::loading_draw() {
  auto &l = *loading;
  Zones seen = l.train >= 0 ? Zones{} : floor->sees[l.zone];
  seen.set(l.zone);
  View v = loading_detail::camera(*this, l.walk);
  // The car's own lean, from the distance the tunnel has gone past rather than a clock that
  // hasn't started. The setting says how much, including none.
  if (l.train >= 0) {
    const Setting *on = Setting::find("car_sway"), *amount = Setting::find("car_sway_amount");
    const float strength = on && *on > 0 && amount ? static_cast<float>(*amount) : 0.f;
    if (strength > .01f && menu::steps_in_camera_setting > 0) {
      const float s = l.distance, lean = (std::sin(s * .52f) * .030f + std::sin(s * 1.37f + 2) * .011f) * strength;
      const float joint = std::exp(-std::pow(std::fmod(s + 1000.f, 11.2f) / .42f, 2.f)) * .020f * strength;
      const float bob = std::sin(s * 2.4f) * .008f * strength - joint;
      const raylib::Vector3 look{v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y, v.cam.target.z - v.cam.position.z};
      const float n = std::hypot(look.x, look.z);
      const raylib::Vector3 side{-look.z / n, 0, look.x / n};
      for (raylib::Vector3 *p : {&v.cam.position, &v.cam.target}) p->x += side.x * lean, p->z += side.z * lean, p->y += bob;
      v.cam.target.y += std::sin(s * .83f + 1) * .018f * strength - joint * .7f;
      const float roll = std::sin(s * .52f + .5f) * .045f * strength;
      v.cam.up = {v.cam.up.x * std::cos(roll) + side.x * std::sin(roll), v.cam.up.y * std::cos(roll), v.cam.up.z * std::cos(roll) + side.z * std::sin(roll)};
      v.aim();
    }
  }
  menu.view = v, menu.have_view = menu.open;
  const bool cut = std::exchange(fresh, false);
  if (cut) before = v.vp, gone_before = gone;
  const Berth::Moved real = where();
  view.whole = false;
  float bx = l.walk.x - std::sin(l.walk.yaw) * l.walk.back, bz = l.walk.z - std::cos(l.walk.yaw) * l.walk.back;
  view.longer = l.walk.stride() / view.kinds[static_cast<size_t>(view.you_kind)].stride - 1;
  const CrowdView::Footing on = CrowdView::footing(*floor, bx, bz, l.walk.yaw);
  view.you = {bx, (menu.open ? -200.f : on.y + real.up), bz, l.walk.yaw + real.turn, (l.walk.steps * .5f - std::floor(l.walk.steps * .5f)) * 24, std::fmod(l.walk.time, 8.f) * 3, l.walk.stopped, static_cast<float>(view.you_kind) + .45f, real.at.x, real.at.z, on.slope};
  if (cut) film.you_before = view.you, film.cut = true;
  view.sitters = l.riders;
  for (auto &s : view.sitters) if (s.rest >= CrowdView::SITTING && s.rest < CrowdView::PLAYING) s.idle = std::fmod(s.idle + l.time * .5f, 8.f);
  view.ghosts.clear();
  { loading_times::Span timed("draw prepare people"); view.prepare(crowd, v, 0, 1080.f / static_cast<float>(std::max(720, film.out.h)), cores, gone, seen); }
  { loading_times::Span timed("draw trains"); place_trains(seen); }
  { loading_times::Span timed("draw clocks"); if (clocks) clocks->update(*floor, trip); }
  hand_out_bags(view, station->rooms);
  sprites.face(v);
  { loading_times::Span timed("draw things"); Idea::each(&More::things, *this, v, seen); }
  if (l.train >= 0) loading_tunnel(v);
  // A piece an idea only just asked for joins the queue, and one in the car joins the picture
  // only if it was there from the start.
  l.drain_waiting(station);
  station->rooms.only = &l.shown;
  film.scene.begin();
  glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE), glDisable(GL_BLEND);
  glClearColor(0, 0, 0, 1), glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
  { loading_times::Span timed("draw rooms"); station->rooms.draw(v, station->light, seen); }
  { loading_times::Span timed("draw people"); view.draw(v, station->light); }
  { loading_times::Span timed("draw glass sprites"); station->rooms.draw_glass(v, station->light), sprites.draw(v); }
  station->rooms.only = nullptr;
  film.rolling.clear();
  gone_before = gone;
  { loading_times::Span timed("draw film"); film.develop(v, before, view, l.walk.time); }
  before = v.vp;
  { loading_times::Span timed("draw menu"); if (menu.open) draw_menu(); }
  write_over();
}

inline void Game::loading_sound(Sounds &s, float dt) {
  auto &l = *loading;
  Sounds::Moment m;
  m.dt = dt, m.steps = l.walk.steps, m.speed = std::hypot(l.walk.vx, l.walk.vz);
  if (l.train >= 0) m.inside_train = 1, m.train = .72f, m.crowd = .38f;
  else m.outside = 1, m.crowd = .18f;
  if (menu.open) m.crowds = m.trains = menu.look().station_sound, m.mine = 0, m.steps = 0, m.speed = 0;
  s.all = menu::volume_setting;
  if (const Setting *one = Setting::find("crowd_volume")) s.crowds = *one;
  if (const Setting *one = Setting::find("train_volume")) s.trains = *one;
  if (const Setting *one = Setting::find("your_volume")) s.mine = *one;
  Idea::each(&More::heard, *this, s, m);
  if (options.mute || options.frames) s.all = 0;
  s.play(m);
  menu.sound(*this, s, dt);
  if (menu.open) return;
  if (l.train < 0) { s.loop("traffic_pass", .40f); return; }
  s.loop("car_body", .52f, .5f, 1.08f);
  s.loop("traction_whine", .16f, .5f, 1.25f);
  if (const int n = static_cast<int>(l.distance / 11.2f); n != l.joints) {
    l.joints = n;
    s.once("joints_in_car", .30f, .94f + .04f * static_cast<float>(n % 3));
  }
}

// The way a window starts, without the window, at sixty pictures a second in real time.
// --record films it, black for however long the first picture really took, and --shot PREFIX
// keeps stills. Without a film it goes on to the other station and a restart, so the check
// in tools/loading_times.py has the whole story.
inline int loading_times_run(Game &g) {
  std::optional<Sounds> sounds;  // after the first picture: opening the audio device can take half a second on a busy machine
  Reel reel;
  if (!g.options.record.empty()) reel = Reel(g.options.record, g.film.out.w, g.film.out.h, 60);
  const double began = loading_times::now();
  int filmed = 0;
  auto keep_still = [&](const char *what) {
    if (g.options.shot.empty()) return;
    auto px = g.read();
    raylib::ExportImage({px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, std::format("{}_{}.png", g.options.shot, what).c_str());
  };
  bool first = true, tunnel_still = false, arrival_still = false, doors_still = false, menu_still = false;
  auto frames = [&](auto done, const char *what, double limit_s = 60) {
    double worst = 0, total = 0;
    int n = 0;
    auto deadline = std::chrono::steady_clock::now();
    const double start = loading_times::now();
    while ((!n || !done()) && (loading_times::now() - start) / 1000 < limit_s) {
      const double frame = loading_times::now();
      const bool was_tunnel = g.in_tunnel;
      if (reel && g.in_tunnel && g.loading->settling < 0) {
        // Look down the car and back, the way somebody waiting does.
        const float t = g.loading->time;
        g.loading->walk.yaw = g.you.yaw + std::sin(std::min(t, 4.f) / 4 * PI_F) * 1.15f;
        g.loading->walk.pitch = std::sin(std::min(t, 4.f) / 4 * PI_F) * .08f;
      }
      const double t0 = loading_times::now(); g.tick(1 / 60.f); const double t1 = loading_times::now(); g.draw(); const double t15 = loading_times::now(); glFinish(); const double t2 = loading_times::now(); if (sounds) g.sound(*sounds, 1 / 60.f);
      const double took = loading_times::now() - frame;
      if (took > 25) loading_times::keep(std::format("slow frame tick {:.1f} drawcpu {:.1f} gpufinish {:.1f} sound {:.1f} tunnel {}", t1 - t0, t15 - t1, t2 - t15, loading_times::now() - t2, was_tunnel), frame, took);
      if (first) {
        const double shown_at = loading_times::now();
        g.loading_audio(), sounds.emplace(false, true), g.live_sounds = &*sounds, raylib::SetMasterVolume(0);
        first = false, loading_times::mark("first picture shown"), keep_still(g.menu.open ? "menu_over_car" : "first_picture"), menu_still = g.menu.open;
        if (reel) {
          const int black = static_cast<int>(shown_at / 1000 * 60);
          const std::vector<uint8_t> dark(static_cast<size_t>(g.film.out.w) * g.film.out.h * 4, 0);
          for (int i = 0; i < black; i++) reel.add(dark, std::vector<float>(Sounds::RATE / 60 * 2, 0)), filmed++;
        }
      }
      if (!tunnel_still && g.in_tunnel && g.loading->time > 1.2f) tunnel_still = true, keep_still("in_the_tunnel");
      if (!arrival_still && g.portal && g.trip.clock > -4.5f) arrival_still = true, keep_still("coming_in");
      if (!doors_still && !g.in_tunnel && g.trip.clock > .7f) doors_still = true, keep_still("doors_open");
      if (reel) reel.add(g.read(), std::vector<float>(Sounds::RATE / 60 * 2, 0)), filmed++;
      worst = std::max(worst, took), total += took, n++; (void)was_tunnel;
      deadline += std::chrono::microseconds(16667);
      std::this_thread::sleep_until(deadline);
      if (deadline < std::chrono::steady_clock::now() - std::chrono::milliseconds(100)) deadline = std::chrono::steady_clock::now();
    }
    loading_times::keep(std::format("{} worst frame of {}", what, n), loading_times::now(), worst);
    loading_times::keep(std::format("{} mean frame", what), loading_times::now(), n ? total / n : 0);
    (void)began, (void)menu_still;
  };
  if (reel) {
    g.you.alone = true;  // it runs out by itself when the doors open
    const double until = g.options.seconds * 1000;
    frames([&] { return loading_times::now() >= until; }, "film", g.options.seconds + 30);
    reel.finish();
    loading_times::print();
    return 0;
  }
  auto hash = [&] {
    uint64_t h = 1469598103934665603ull;
    auto blob = [&](const void *p, size_t n) { for (size_t i = 0; i < n; i++) h = (h ^ static_cast<const uint8_t *>(p)[i]) * 1099511628211ull; };
    auto one = [&](const auto &v) { blob(&v, sizeof v); };
    auto vec = [&](const auto &v) { blob(v.data(), v.size() * sizeof v[0]); };
    const Run &r = g.opening;
    one(r.trip.from), one(r.trip.to), one(r.trip.came), one(r.trip.boards), one(r.trip.want), one(r.trip.rode), one(r.trip.clock), one(r.trip.leaves), one(r.trip.best), one(r.beat), one(r.you.x), one(r.you.z), one(r.you.yaw);
    for (const Train &t : r.trip.trains) for (const auto &v : t.visits) one(v.due), one(v.leaves), one(v.service);
    vec(r.crowd.x), vec(r.crowd.z), vec(r.crowd.vx), vec(r.crowd.vz), vec(r.crowd.yaw), vec(r.crowd.pace), vec(r.crowd.luck), vec(r.crowd.kind), vec(r.crowd.goal), vec(r.crowd.taste), vec(r.crowd.dice), vec(r.crowd.group);
    blob(r.gone.data(), sizeof r.gone);
    loading_times::mark(std::format("hash {:016x} {} people", h, r.crowd.x.size()));
  };
  frames([&] { return !g.in_tunnel; }, "loading");
  hash();
  loading_times::mark("playable");
  if (!g.options.shot.empty() && !g.menu.open) frames([&] { return g.trip.clock > .8f; }, "coming in", 30);
  { int settled = 0; frames([&] { return ++settled > 120; }, "nothing loading", 30); }  // the same picture with nothing arriving, for comparison
  if (g.menu.open) g.menu.hide(g);
  g.options.seed = Seed(g.station->name == "times_sq" ? "48" : "TIMESSQ"), g.options.room.clear();
  { loading_times::Span timed("other station asked"); g.people(g.options.people); }
  frames([&] { return !g.in_tunnel; }, "other station loading");
  hash();
  loading_times::mark("other station playable");
  { loading_times::Span timed("restart"); g.again(); }
  g.tick(1 / 60.f), g.draw(), glFinish();
  loading_times::mark("restart picture shown");
  loading_times::print();
  return 0;
}

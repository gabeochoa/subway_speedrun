// Subway Speedrun. Walk with W A S D and the mouse, hold shift to hurry.
//   R start again   1 hall   2 platform   [ ] fewer or more people   C camera effects   P let it walk by itself   Esc quit
//   --room hall|platform  --people N  --seed N  --size W H
//   --bench                      how long a frame takes as the crowd grows
//   --shot out.png --at 5        one picture
//   --record out.mp4 --seconds 12
//   --frames N                   open the window, save window.png after N frames and quit
#define AFTER_HOURS_ENTITY_HELPER
#define AFTER_HOURS_ENTITY_QUERY
#define AFTER_HOURS_SYSTEM
#include "ah.h"
#include "src/drawing_helpers.h"
#include "src/graphics.h"
#include "src/plugins/math3d.h"

#include "crowd.h"
#include "crowd_view.h"
#include "footage.h"
#include "player.h"
#include "station.h"

#include <chrono>

using namespace afterhours;
using Clock = std::chrono::steady_clock;

static double since(Clock::time_point t) { return std::chrono::duration<double, std::milli>(Clock::now() - t).count(); }

struct Options {
  std::string room = "hall", record, shot;
  int frames = 0, people = 3000, width = 1920, height = 1080, fps = 60, samples = 4;
  unsigned seed = 1;
  float seconds = 12, at = 4, scale = 1.25f, standing = .16f;
  bool bench = false, clean = false;
};

static Options read_options(int argc, char **argv) {
  Options o;
  for (int i = 1; i < argc; i++) {
    std::string a = argv[i];
    auto next = [&] { return std::string(i + 1 < argc ? argv[++i] : ""); };
    if (a == "--room") o.room = next();
    else if (a == "--people") o.people = std::stoi(next());
    else if (a == "--seed") o.seed = static_cast<unsigned>(std::stoi(next()));
    else if (a == "--size") o.width = std::stoi(next()), o.height = std::stoi(next());
    else if (a == "--fps") o.fps = std::stoi(next());
    else if (a == "--samples") o.samples = std::stoi(next());
    else if (a == "--scale") o.scale = std::stof(next());
    else if (a == "--standing") o.standing = std::stof(next());
    else if (a == "--record") o.record = next();
    else if (a == "--seconds") o.seconds = std::stof(next());
    else if (a == "--shot") o.shot = next();
    else if (a == "--frames") o.frames = std::stoi(next());
    else if (a == "--at") o.at = std::stof(next());
    else if (a == "--bench") o.bench = true;
    else if (a == "--clean") o.clean = true;
    else log_warn("unknown option {}", a);
  }
  return o;
}

struct Game {
  Workers cores{std::max(1, static_cast<int>(std::thread::hardware_concurrency()) - 3)};
  std::unique_ptr<Station> station;
  CrowdView view;
  Crowd crowd, opening;
  Player you, at_start;
  Footage film;
  Options options;
  raylib::Matrix before{};
  float behind = 0;
  unsigned beat = 0;  // steps you have taken
  bool fresh = true;
  double step_ms = 0, prepare_ms = 0;

  explicit Game(const Options &o) : film(o.width, o.height, o.scale, o.samples), options(o) {
    film.on = !o.clean;
    enter(o.room);
  }

  void enter(const std::string &room) {
    options.room = room;
    station = room == "platform" ? platform() : big_hall(16, 8);
    crowd.plan = station->plan.get();
    crowd.kinds = view.kinds;
    you = Player{};
    you.x = you.last_x = station->start.x, you.z = you.last_z = station->start.z;
    float a = static_cast<float>(station->plan->way[0][static_cast<size_t>(station->plan->cell(you.x, you.z))]) / 254.f * 2 * PI_F;
    you.goal = 1 % static_cast<int>(station->plan->exits.size());
    you.yaw = a;
    at_start = you;
    people(options.people);
    fresh = true;
  }

  // Same trip, same people in the same places, with nothing to load.
  void again() {
    bool alone = you.alone;
    crowd = opening, you = at_start, you.alone = alone;
    behind = 0, beat = 0, fresh = true;
  }

  void people(int n) {
    options.people = std::clamp(n, 1, 100000);
    crowd.rng.seed(options.seed);
    crowd.clear();
    crowd.add(options.people, options.standing);
    for (int i = 0; i < 45; i++) crowd.step(cores);
    opening = crowd;
  }

  // You move four times for every step the crowd takes, always in the same order.
  void tick(float dt) {
    behind += dt;
    while (behind >= Player::STEP) {
      behind -= Player::STEP;
      if (beat % 4 == 0) {
        auto t = Clock::now();
        crowd.player = {you.x, you.z, you.vx, you.vz, true};
        crowd.step(cores);
        step_ms = since(t);
        you.notice(crowd, 5.5f);
      }
      you.step(crowd, static_cast<float>(beat++ % 4 + 1) / 4);
    }
  }

  void draw() {
    float part = behind / Player::STEP, steps = you.last_steps + (you.steps - you.last_steps) * part;
    View v = you.eyes(static_cast<float>(film.out.w) / static_cast<float>(film.out.h), part);
    if (fresh) before = v.vp, fresh = false;
    auto t = Clock::now();
    view.you_kind = 4;
    view.you = {you.last_x + (you.x - you.last_x) * part, 0, you.last_z + (you.z - you.last_z) * part, you.yaw, (steps * .5f - std::floor(steps * .5f)) * 24, std::fmod(you.time, 8.f) * 3, you.stopped, static_cast<float>(view.you_kind) + .45f};
    view.prepare(crowd, v, (static_cast<float>((beat + 3) % 4) + part) / 4, 1080.f / static_cast<float>(std::max(720, film.out.h)), cores);
    prepare_ms = since(t);
    film.scene.begin();
    glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE), glDisable(GL_BLEND);
    glClearColor(0, 0, 0, 1), glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    station->rooms.draw(v, station->light);
    view.draw(v, station->light);
    film.develop(v, before, view, you.time);
    before = v.vp;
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
  View v = g.you.eyes(static_cast<float>(g.film.out.w) / static_cast<float>(g.film.out.h), 0);
  auto open = [&] {
    g.film.scene.begin();
    glEnable(GL_DEPTH_TEST), glDepthMask(GL_TRUE), glEnable(GL_CULL_FACE), glDisable(GL_BLEND);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
  };
  auto finish = [&] { g.film.develop(v, v.vp, g.view, g.you.time); };
  double empty = time([&] { open(), finish(); });
  double room = time([&] { open(), g.station->rooms.draw(v, g.station->light), finish(); });
  double all = time([&] { open(), g.station->rooms.draw(v, g.station->light), g.view.prepare(g.crowd, v, 0, 1, g.cores), g.view.draw(v, g.station->light), finish(); });
  std::printf("camera effects %.2f ms, station %.2f ms, people %.2f ms (%d on screen)\n", empty, room - empty, all - room, g.view.drawn);
}

static void bench(Game &g) {
  std::printf("%s, %d x %d\n%8s %9s %12s %8s %8s %8s %10s %10s\n", g.options.room.c_str(), g.film.out.w, g.film.out.h, "people", "on screen", "triangles", "ms", "worst", "fps", "crowd ms", "sort ms");
  for (int n : g.options.room == "platform" ? std::vector{100, 400, 800, 1200} : std::vector{1000, 3000, 6000, 10000, 15000, 20000}) {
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
  g.people(g.options.room == "platform" ? 800 : 20000);
  where_it_goes(g);
}

static void record(Game &g) {
  std::string cmd = std::format("ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s {}x{} -r {} -i - -vf scale=out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 17 -movflags +faststart {}", g.film.out.w, g.film.out.h, g.options.fps, g.options.record);
  FILE *out = popen(cmd.c_str(), "w");
  int frames = static_cast<int>(g.options.seconds * static_cast<float>(g.options.fps));
  for (int i = 0; i < frames; i++) {
    g.tick(1.f / static_cast<float>(g.options.fps)), g.draw();
    auto px = g.read();
    std::fwrite(px.data(), 1, px.size(), out);
  }
  pclose(out);
  std::printf("recorded %d frames to %s\n", frames, g.options.record.c_str());
}

static void keys(Game &g, float dt) {
  auto down = [](int a, int b) { return (graphics::is_key_down(a) || graphics::is_key_down(b)) ? 1.f : 0.f; };
  float forward = down(raylib::KEY_W, raylib::KEY_UP) - down(raylib::KEY_S, raylib::KEY_DOWN), right = down(raylib::KEY_D, raylib::KEY_RIGHT) - down(raylib::KEY_A, raylib::KEY_LEFT);
  raylib::Vector2 look = raylib::GetMouseDelta();
  if (raylib::IsGamepadAvailable(0)) {
    auto stick = [](int a) { float v = raylib::GetGamepadAxisMovement(0, a); return std::fabs(v) < .15f ? 0.f : v; };
    forward -= stick(raylib::GAMEPAD_AXIS_LEFT_Y), right += stick(raylib::GAMEPAD_AXIS_LEFT_X);
    look.x += stick(raylib::GAMEPAD_AXIS_RIGHT_X) * 900 * dt, look.y += stick(raylib::GAMEPAD_AXIS_RIGHT_Y) * 600 * dt;
  }
  if (forward != 0 || right != 0) g.you.alone = false;
  if (graphics::is_key_pressed(raylib::KEY_P)) g.you.alone = !g.you.alone;
  if (!g.you.alone) {
    g.you.yaw -= look.x * .0024f, g.you.pitch = std::clamp(g.you.pitch - look.y * .0020f, -.8f, .7f);
    g.you.keys = {std::clamp(forward, -1.f, 1.f), std::clamp(right, -1.f, 1.f), graphics::is_key_down(raylib::KEY_LEFT_SHIFT) || (raylib::IsGamepadAvailable(0) && raylib::IsGamepadButtonDown(0, raylib::GAMEPAD_BUTTON_RIGHT_TRIGGER_2))};
  }
  if (graphics::is_key_pressed(raylib::KEY_R)) g.again();
  if (graphics::is_key_pressed(raylib::KEY_C)) g.film.on = !g.film.on;
  if (graphics::is_key_pressed(raylib::KEY_ONE)) g.enter("hall");
  if (graphics::is_key_pressed(raylib::KEY_TWO)) g.options.people = std::min(g.options.people, 1200), g.enter("platform");
  if (graphics::is_key_pressed(raylib::KEY_RIGHT_BRACKET)) g.people(g.options.people * 3 / 2);
  if (graphics::is_key_pressed(raylib::KEY_LEFT_BRACKET)) g.people(g.options.people * 2 / 3);
}

static void play(Game &g) {
  raylib::DisableCursor();
  float smooth = 1 / 60.f;
  int shown = 0;
  while (!graphics::window_should_close()) {
    float dt = std::min(graphics::get_frame_time(), .05f);
    smooth += (graphics::get_frame_time() - smooth) * .05f;
    keys(g, dt), g.tick(dt), g.draw();
    graphics::begin_drawing();
    glBindFramebuffer(GL_READ_FRAMEBUFFER, g.film.out.read), glBindFramebuffer(GL_DRAW_FRAMEBUFFER, 0);
    glBlitFramebuffer(0, 0, g.film.out.w, g.film.out.h, 0, 0, graphics::get_render_width(), graphics::get_render_height(), GL_COLOR_BUFFER_BIT, GL_LINEAR);
    glViewport(0, 0, graphics::get_render_width(), graphics::get_render_height());
    glBindFramebuffer(GL_FRAMEBUFFER, 0), glUseProgram(0), glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    draw_text(std::format("{:.0f} fps   {} people, {} on screen", 1 / smooth, g.crowd.count(), g.view.drawn).c_str(), 14, 12, 20, Color{255, 255, 255, 220});
    graphics::end_drawing();
    if (++shown == g.options.frames) {
      graphics::take_screenshot("window.png");
      std::printf("%d frames, %.0f fps\n", shown, 1 / smooth);
      break;
    }
  }
}

int main(int argc, char **argv) {
  Options o = read_options(argc, argv);
  bool quiet = o.bench || !o.shot.empty() || !o.record.empty();
  graphics::Config cfg;
  cfg.display = quiet ? graphics::DisplayMode::Headless : graphics::DisplayMode::Windowed;
  cfg.width = quiet ? 64 : 1280, cfg.height = quiet ? 64 : 720, cfg.title = "Subway Speedrun", cfg.target_fps = 240, cfg.enable_msaa = false;
  graphics::set_trace_log_level(raylib::LOG_WARNING);
  if (!graphics::init(cfg)) return log_error("could not start graphics"), 1;
  {
    Game g(o);
    if (o.bench) bench(g);
    if (!o.shot.empty()) {
      for (float t = 0; t < o.at; t += 1 / 60.f) {
        int before = g.you.hits;
        g.tick(1 / 60.f);
        if (g.you.hits > before) std::printf("hit at %.1f s\n", t);
      }
      g.draw(), g.tick(1 / 60.f), g.draw();
      auto px = g.read();
      raylib::ExportImage({px.data(), g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, o.shot.c_str());
      std::printf("%s: %d people, %d on screen, %ld triangles, hit %d times\n", o.shot.c_str(), g.crowd.count(), g.view.drawn, g.view.triangles, g.you.hits);
    }
    if (!o.record.empty()) record(g);
    if (!quiet) play(g);
  }
  graphics::shutdown();
  return 0;
}

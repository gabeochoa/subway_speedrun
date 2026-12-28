#pragma once
// The one way a run becomes a film. The run is handed to another copy of the game, so this one never
// stops, and that copy films it upright in whatever look it was asked for: --clip share, or another
// look of its own. A look is only an idea that minds g.options.clip, draws through clip::over, and
// says how long its edit runs. The folder, the file, the tape beside it and the line that says how
// it is going are all here, so two looks never grow two exporters.
#ifdef __APPLE__
#include <mach-o/dyld.h>
#endif

namespace clip {

Tape mine;  // the run you just walked, for a trip with no best yet
float mine_time = 0;
std::future<int> making;
std::string said, file;

inline bool filming(const Game &g) { return !g.options.clip.empty(); }
inline bool filming(const Game &g, const char *look) { return g.options.clip == look; }

// Called as the game steps, by whichever look is there first.
inline void keep(Game &g) {
  if (!filming(g) && g.trip.state == Trip::MADE_IT && !g.watching && !g.tape.steps.empty()) mine = g.tape, mine_time = g.trip.time, mine.time = g.trip.time;
}

inline std::string quoted(const std::filesystem::path &p) { return "'" + p.string() + "'"; }
inline std::filesystem::path executable() {
#ifdef __APPLE__
  char path[4096];
  uint32_t size = sizeof(path);
  if (_NSGetExecutablePath(path, &size) == 0) return std::filesystem::canonical(path);
#endif
  return std::filesystem::canonical("/proc/self/exe");
}

// Film this run in that look. seconds is how long the edit runs, or 0 for the run and its card, and
// lead is how much of the ride goes by before the film starts, so a look can start where it likes.
inline bool make(Game &g, const std::string &look, float seconds = 0, float lead = 4) {
  // The run just walked, or a best whose keys still lead here. An older best has a ghost, not a film.
  const Tape &tape = mine_time > 0 ? mine : g.best;
  const float time = mine_time > 0 ? mine_time : g.best.proven ? g.best.time : 0;
  if (time == 0 || tape.steps.empty()) return said = "The clip needs a run you walked yourself", false;
  const char *home = std::getenv("HOME");
  const std::filesystem::path folder = std::filesystem::path(home ? home : ".") / "Movies" / "Subway Speedrun";
  std::error_code failed;
  std::filesystem::create_directories(folder, failed);
  const std::filesystem::path source = folder / std::format(".clip-{}-{}.run", g.options.seed.name, look);
  Tape out = tape;
  out.time = time, out.save(source);
  std::string when = Hud::timer(time);
  std::ranges::replace(when, ':', '-'), std::ranges::replace(when, '.', '-');
  const std::filesystem::path to = folder / (look == "share" ? std::format("subway-{}-{}.mp4", g.options.seed.name, when) : std::format("subway-{}-{}-{}.mp4", look, g.options.seed.name, when));
  file = to.filename().string(), said = "Filming your clip in the background";
  const std::string command = std::format("{} --seed {} --keys {} --record {} --size 1080 1920 --fps 30 --lead {:.2f} --seconds {:.2f} --clip {} --set mode={} --cores 2 >/dev/null 2>&1",
                                          quoted(executable()), g.options.seed.name, quoted(source), quoted(to), lead, seconds > 0 ? seconds : time + 4.5f, look, g.mode().set);
  making = std::async(std::launch::async, [command] { return std::system(command.c_str()); });
  return true;
}

// What there is to say about it, or nothing.
inline std::string line() {
  if (making.valid() && making.wait_for(std::chrono::seconds(0)) == std::future_status::ready) said = making.get() == 0 ? "Your clip is in Movies, as " + file : "The clip could not be filmed";
  return said;
}

// The sign in the corner, every frame there is: what the game is, whose run it is, and the seed
// somebody else can type in to try the same trip. There wherever somebody cuts the clip.
inline void sign(Game &g, Hud &h) {
  const std::string under = std::format("{}   Seed {}", your_name(), g.options.seed.name);
  const float w = std::max(h.wide(h.bold, "Subway Speedrun", 47), h.wide(h.plain, under, 33)) + 50;
  h.box(28, 28, w, 128, {10, 10, 11, 234}), h.box(28, 28, w, 4, Hud::CHALK);
  h.write(h.bold, "Subway Speedrun", 53, 44, 47, Hud::CHALK);
  h.write(h.plain, under, 54, 104, 33, Hud::SOFT);
  float cx = 52;
  for (const modes::Mode *m : modes::modifiers())
    if (g.mode().set & m->set) Hud::modifier_icon(m->id, cx * h.u, 190 * h.u, 24 * h.u, m->color), cx += 60;
}

// A look drawing on the finished picture, at the clip's own size, in a recording. A look that
// also has to show in a script puts itself in hud.instead instead, the way share does.
template <class Draw> void over(Game &g, Draw &&draw) {
  g.options.words = false;
  Hud &h = g.hud;
  h.u = static_cast<float>(std::min(g.film.out.w, g.film.out.h)) / 1080.f;
  raylib::RenderTexture2D paper{g.film.out.draw, {g.film.out.color, g.film.out.w, g.film.out.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, g.film.out.w, g.film.out.h, 1, 19}};
  raylib::BeginTextureMode(paper);
  glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
  draw(h, static_cast<float>(g.film.out.w) / h.u, static_cast<float>(g.film.out.h) / h.u);
  raylib::EndTextureMode();
}

}  // namespace clip

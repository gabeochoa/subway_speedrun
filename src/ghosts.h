#pragma once
// Runs walked again beside you. A run keeps its keys and the way it went, and a ghost walks the
// way it went, so it is there however people walk in the game you have now. The keys are only the
// proof, and only in the game they were pressed in.
// it is never put in the crowd, so nobody sees it, makes way for it or bumps into it, it walks right
// through people and they through it, and the same seed stays exactly the same game with it on.
// Trackmania and Mario Kart agree on how one reads: the body see-through with its own shape still in
// it, a color of its own, a name over the head that stays readable far away, and nothing at all when
// it is right up against the camera. crowd_view.h draws the body, this keeps the runs and the names.

namespace ghosts {

using Frame = Tape::Where;
struct Trail {
  std::string name, seed;
  float time = 0;
  std::vector<Frame> frames;
  bool proven = false;  // its keys still lead here in this game
  bool there() const { return frames.size() > 20; }
};

inline std::optional<Frame> now(const Trail &trail, float t) { return Tape::along(trail.frames, t); }

// The way a run went, as it was kept. This is the ghost, whatever has changed since.
inline Trail kept(const Tape &tape, std::string name, std::string seed) { return {std::move(name), std::move(seed), tape.time, tape.went, tape.proven}; }

// A run from before the way it went was kept, played again from its keys. Nothing, if it no longer
// gets there in that time: then its time is all there is.
inline Trail played(Run run, const Tape &tape, std::string name, std::string seed) {
  Tape again;
  Workers none(0);
  while (run.beat < tape.steps.size() && run.trip.state < Trip::MADE_IT) {
    tape.press(run.you, run.beat), run.step(none), again.note(run);
  }
  const float off = tape.time - run.trip.time;
  return run.trip.state == Trip::MADE_IT && (std::fabs(off) < .01f || (run.trip.came < 0 && std::fabs(off - Trip::GO) < .01f)) ? Trail{std::move(name), std::move(seed), tape.time, again.went, tape.rules == Tape::WALKING} : Trail{};
}

inline bool on(const Game &g, const char *what) {
  const Setting *s = Setting::find(what);
  return s && *s > 0 && !g.mode().chains && modes::finished(g.mode(), g.options.seed.name);  // the first time on a trip you are alone
}
// G, for all of them at once. The menu and the terminal have them one at a time.
inline void keys(Game &g) {
  if (!afterhours::graphics::is_key_pressed(raylib::KEY_G) || g.mode().chains || !modes::finished(g.mode(), g.options.seed.name)) return;
  std::vector<Setting *> all;
  for (const char *what : {"best_ghost", "friends_ghost"})
    if (Setting *s = Setting::find(what)) all.push_back(s);
  const bool any = std::ranges::any_of(all, [](const Setting *s) { return *s > 0; });
  for (Setting *s : all) s->set(any ? 0.f : 1.f);
  Setting::save(settings_file());
}

// Gray, with a hint of tint. The color itself goes only into the name.
struct Ink { raylib::Vector3 body; raylib::Color tag; };
inline constexpr Ink ICE{{1.f, 1.f, 1.f}, {216, 218, 220, 255}};  // you, last time
inline Ink palette(size_t i) {
  static constexpr Ink ALL[] = {
      {{.92f, 1.02f, 1.08f}, {130, 205, 220, 255}},   // cyan
      {{1.08f, 1.00f, .92f}, {232, 176, 128, 255}},   // orange
      {{1.07f, .94f, 1.03f}, {232, 158, 205, 255}},  // pink
      {{.94f, 1.07f, .95f}, {158, 220, 164, 255}},  // green
      {{1.06f, 1.03f, .90f}, {238, 214, 140, 255}},  // yellow
      {{.99f, .94f, 1.09f}, {196, 178, 238, 255}},  // violet
      {{1.09f, .93f, .93f}, {238, 150, 142, 255}},    // red
      {{.93f, .99f, 1.09f}, {150, 184, 238, 255}},  // blue
  };
  return ALL[i % 8];
}

struct Tag { std::string name; raylib::Vector3 head; raylib::Color color; float far, alpha; };
inline float strength = .40f;  // whoever looks for it finds it, whoever does not never thinks about it
inline std::vector<Tag> tags;
inline View seen_from;
inline Zones seen_zones;

inline void begin(const View &v, const Zones &seen) { tags.clear(), seen_from = v, seen_zones = seen; }

// Can you see them, or is there a wall in the way? The plan knows where the floors are, so a line that
// leaves every floor in the station for more than a step has gone through something. A column is not a wall.
inline bool clear_line(const Game &g, raylib::Vector3 a, raylib::Vector3 b) {
  const FloorPlan &f = *g.floor;
  const float far = std::hypot(b.x - a.x, b.y - a.y, b.z - a.z);
  const int n = std::max(2, static_cast<int>(far / .3f));
  float blocked = 0;
  for (int i = 1; i < n; i++) {
    const float k = static_cast<float>(i) / static_cast<float>(n);
    const raylib::Vector3 q{a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k, a.z + (b.z - a.z) * k};
    bool open = false;
    for (size_t z = 0; z < f.zones.size() && !open; z++) {
      const float x = q.x - f.shift[z].x, at_z = q.z - f.shift[z].z;
      if (!f.walkable(x, at_z)) continue;
      const size_t c = static_cast<size_t>(f.cell(x, at_z));
      open = f.zone[c] == z && q.y > f.rise[c] - .15f && q.y < f.rise[c] + 3.6f;
    }
    blocked = open ? 0.f : blocked + far / static_cast<float>(n);
    if (blocked > .75f) return false;
  }
  return true;
}

// One of them, where they are now, with their name kept for the writing on top of the picture.
inline void show(Game &g, const Trail &trail, const std::string &name, Ink ink, const View &v, const Zones &seen) {
  if (g.watching || (g.trip.state != Trip::WALKING && g.trip.state != Trip::MADE_IT)) return;  // and after you are in, for whoever is still under way
  const std::optional<Frame> f = now(trail, g.trip.lasted());
  if (!f || static_cast<size_t>(f->zone) >= g.floor->zones.size() || !seen[static_cast<size_t>(f->zone)]) return;
  const raylib::Vector3 body{f->x + f->sx, f->y, f->z + f->sz};
  const float far = std::hypot(body.x - v.cam.position.x, body.z - v.cam.position.z);
  if (far > 60) return;
  g.view.ghosts.push_back({{f->x, f->y, f->z, f->yaw, (f->steps / 2 - std::floor(f->steps / 2)) * 24, std::fmod(f->t, 8.f) * 3, f->stopped, static_cast<float>(g.view.you_kind) + .45f, f->sx, f->sz, f->slope}, ink.body, strength});
  const raylib::Vector3 head{body.x, body.y + 1.92f, body.z};
  // Through a wall the name stays, faint: knowing a rival is round the corner is half of racing one,
  // and a name with no body under it is never mistaken for somebody in the way.
  // A name only at the start, and when they are well ahead. The rest of the time the shape is enough.
  const raylib::Vector3 looking{v.cam.target.x - v.cam.position.x, 0, v.cam.target.z - v.cam.position.z};
  const float ahead = ((body.x - v.cam.position.x) * looking.x + (body.z - v.cam.position.z) * looking.z) / std::max(.01f, std::hypot(looking.x, looking.z));
  const float start = std::clamp((3.f - g.trip.lasted()) / .5f, 0.f, 1.f), away = std::clamp((ahead - 8.f) / 1.5f, 0.f, 1.f);
  const float alpha = std::max(start, away) * (clear_line(g, v.cam.position, head) ? .9f : .38f);
  if (alpha > .02f) tags.push_back({name, head, ink.tag, far, alpha});
}

// Where a place lands in the finished picture, lens and all. The lens is the one in footage.h.
inline std::optional<raylib::Vector2> project(const Game &g, raylib::Vector3 q, float w, float h) {
  const raylib::Matrix &m = seen_from.vp;
  const float across = m.m3 * q.x + m.m7 * q.y + m.m11 * q.z + m.m15;
  if (across < .12f) return {};
  float x = (m.m0 * q.x + m.m4 * q.y + m.m8 * q.z + m.m12) / across * .5f * seen_from.aspect, y = (m.m1 * q.x + m.m5 * q.y + m.m9 * q.z + m.m13) / across * .5f;
  if (g.film.on) {
    const float r = std::hypot(x, y);
    float s = r;
    for (int k = 0; k < 8; k++) s -= (s * (1 + g.film.bend1 * s * s + g.film.bend2 * s * s * s * s) * g.film.zoom - r) / ((1 + 3 * g.film.bend1 * s * s + 5 * g.film.bend2 * s * s * s * s) * g.film.zoom);
    const float k = r > 1e-5f ? s / r : 1 / g.film.zoom;
    x *= k, y *= k;
  }
  return raylib::Vector2{(x / seen_from.aspect + .5f) * w, (.5f - y) * h};
}

// Small, thin names with no box round them, and never on top of each other or a board.
inline void draw_tags(Game &g, Hud &h, float w, float tall) {
  struct Put { Tag tag; float x, y, wide, high, size, ax, ay; };
  std::vector<Put> puts;
  std::ranges::sort(tags, {}, &Tag::far);
  // The station's own signs in this picture, projected from where the plan keeps them.
  std::vector<raylib::Rectangle> signs;
  for (const FloorPlan::Sign &sign : g.floor->signs) {
    if (!g.floor->walkable(sign.x, sign.z) || !seen_zones[g.floor->zone[static_cast<size_t>(g.floor->cell(sign.x, sign.z))]]) continue;
    const Spot to = g.floor->shift_at(sign.x, sign.z);
    const raylib::Vector3 middle{sign.x + to.x, g.floor->height(sign.x, sign.z) + 2.62f, sign.z + to.z};
    if (std::hypot(middle.x - seen_from.cam.position.x, middle.z - seen_from.cam.position.z) > 38 || sign.fx * (seen_from.cam.position.x - middle.x) + sign.fz * (seen_from.cam.position.z - middle.z) <= 0 || !clear_line(g, seen_from.cam.position, middle)) continue;
    float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f;
    bool there = true;
    for (float across : {-1.45f, 1.45f})
      for (float up : {-.34f, .34f}) {
        const auto at = project(g, {middle.x + sign.fz * across, middle.y + up, middle.z - sign.fx * across}, w, tall);
        if (!at) there = false;
        else x0 = std::min(x0, at->x), y0 = std::min(y0, at->y), x1 = std::max(x1, at->x), y1 = std::max(y1, at->y);
      }
    if (there && x1 > 0 && x0 < w && y1 > 0 && y0 < tall) signs.push_back({x0, y0, x1 - x0, y1 - y0});
  }
  // Three names at the most, the nearest. The others are just their shape.
  const std::vector<Tag> near(tags.begin(), tags.begin() + std::min<size_t>(tags.size(), 3));
  for (const Tag &tag : near) {
    const auto at = project(g, tag.head, w, tall);
    if (!at || at->x < -160 || at->x > w + 160 || at->y < -320 || at->y > tall + 160) continue;
    const float size = std::clamp(38.f / std::sqrt(1 + tag.far / 6), 21.f, 30.f);
    Put put{tag, 0, 0, h.wide(h.plain, tag.name, size) + 20, size * 1.25f, size, at->x, at->y};
    put.x = std::clamp(put.ax - put.wide / 2, 8.f, std::max(8.f, w - put.wide - 8));
    const float home = put.ay - put.high - 8;
    auto overlap = [&](float y) {
      float much = 0;
      for (const Put &other : puts) much += std::max(0.f, std::min(put.x + put.wide, other.x + other.wide) - std::max(put.x, other.x) + 6) * std::max(0.f, std::min(y + put.high, other.y + other.high) - std::max(y, other.y) + 5);
      return much;
    };
    auto clear = [&](float y) {  // under every board, and never lying on one
      return std::ranges::none_of(h.taken, [&](const raylib::Rectangle &b) { return put.x < b.x + b.width + 6 && put.x + put.wide + 6 > b.x && y < b.y + b.height + 5 && y + put.high + 5 > b.y; });
    };
    put.y = std::clamp(home, 8.f, tall - put.high - 8);
    float least = 1e18f;
    bool somewhere = false;
    for (int step = 0; step <= 1; step++)  // one row either way, never a pile
      for (float way : step ? std::vector{1.f, -1.f} : std::vector{0.f}) {  // down the body first
        const float y = step ? home + way * static_cast<float>(step) * (put.high + 7) : put.y;
        if (y < 8 || y > tall - put.high - 8 || !clear(y)) continue;
        if (const float much = overlap(y) + static_cast<float>(step); much < least) least = much, put.y = y, somewhere = true;
      }
    // Over a sign of the station it fades out until it is off it. Reading that sign is the game.
    const bool over_sign = std::ranges::any_of(signs, [&](const raylib::Rectangle &b) { return put.x < b.x + b.width && put.x + put.wide > b.x && put.y < b.y + b.height && put.y + put.high > b.y; });
    if (somewhere && !over_sign) puts.push_back(put);  // nowhere clear this moment, so no name this moment
  }
  h.taken.clear();  // the boards are about to be drawn again, and say where they are
  auto faded = [](raylib::Color c, float a) { c.a = static_cast<unsigned char>(std::clamp(static_cast<float>(c.a) * a, 0.f, 255.f)); return c; };
  for (size_t i = puts.size(); i-- > 0;) {
    const Put &put = puts[i];
    const float a = put.tag.alpha, middle = put.x + put.wide / 2;
    if (std::fabs(put.y + put.high - put.ay) > 20 || std::fabs(middle - put.ax) > 30)
      raylib::DrawLineEx({middle * h.u, (put.y + (put.y < put.ay ? put.high : 0)) * h.u}, {put.ax * h.u, (put.ay - 8) * h.u}, std::max(1.2f * h.u, 1.f), faded(put.tag.color, a * .45f));
    raylib::DrawCircleV({(put.x + 6) * h.u, (put.y + put.high / 2) * h.u}, 4.5f * h.u, faded(put.tag.color, a));
    h.write(h.plain, put.tag.name, put.x + 17, put.y + put.high / 2 - put.size * .54f + 1.5f, put.size, faded({8, 8, 10, 255}, a * .55f));
    h.write(h.plain, put.tag.name, put.x + 16, put.y + put.high / 2 - put.size * .54f, put.size, faded(put.tag.color, a));
  }
}

}  // namespace ghosts

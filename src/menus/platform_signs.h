#pragma once
// The menu is the platform itself. Every choice is a different real sign somewhere along it, a hanging board,
// the clock, a map case on the wall of the rooms, a plate on a column, the red exit sign, and picking one takes
// you there: the camera travels the platform to the next sign, round the columns and past the trains, and it
// answers at once if you press again on the way. The long pages are the row of notice cases that stands along
// the platform, one case for every time and every setting. Nothing here cuts, and nothing slides.
namespace platform_signs_look {
using namespace menu;

// A place on the platform: s metres along it, t across it with the middle at 0, and up from the floor.
struct P {
  float s = 0, t = 0, up = 0;
  P operator+(P o) const { return {s + o.s, t + o.t, up + o.up}; }
  P operator-(P o) const { return {s - o.s, t - o.t, up - o.up}; }
  P operator*(float k) const { return {s * k, t * k, up * k}; }
};
inline P lerp(P a, P b, float u) { return a + (b - a) * u; }
inline float flat(P a, P b) { return std::hypot(a.s - b.s, a.t - b.t); }

enum Kind { Kiosk, Hanging, Map, Clock, Column, Enamel, Notice, Exit, Case };
// One sign, and where you stand to read it. faces is which way its front looks on the platform: 0 along it
// toward the far end, 90 across it to the east track, 180 back, 270 to the west track.
struct Spot { Kind kind; float s, t, faces, cam_s, cam_t; };
// How big the real thing is, and how far its foot is off the floor. A black board is long and low, the clock
// hangs at the same height as the ones the station already has, and a case stands knee high to eye high.
inline std::array<float, 3> size_of(Kind k) {
  switch (k) {
    case Kiosk: return {.76f, 1.55f, .58f};
    case Hanging: return {2.8f, .45f, 2.14f};
    case Map: return {1.2f, 1.7f, .1f};
    case Clock: return {2.0f, .46f, 2.16f};
    case Column: return {.34f, .9f, 1.24f};
    case Enamel: return {1.84f, .55f, 1.24f};
    case Notice: return {1.2f, 1.62f, .16f};
    case Exit: return {2.2f, .45f, 2.14f};
    default: return {.72f, 1.78f, .08f};
  }
}
inline float eye_of(Kind k) { return k == Hanging || k == Clock || k == Exit ? 1.88f : k == Column ? 1.74f : 1.7f; }
inline float read_of(Kind k) { return k == Map || k == Notice || k == Case ? 1.22f : k == Kiosk ? 1.38f : size_of(k)[2] + size_of(k)[1] / 2; }

struct Platform {
  const char *zone;
  float x, d, yaw, floor, slope;  // where s and t 0 is in the station, which way the platform runs, and its floor
  const char *letters[4];
  Spot main[8];          // continue, play, station, today, seed, best, settings, quit
  float via[9][4];       // the way from each sign to the next, and lastly from quit to play when no trip waits
  Spot seed_back;
  float row_s, row_step, row_t, row_cam, row_faces;
  float blocks[4][4];    // the rooms and stair blocks, so no sign is ever drawn through one
  float col_t[2], col_s, col_step;
  float best_gates[2][2], settings_gates[2][2], row_gate[2];

  raylib::Vector3 world(P p) const {
    const float a = yaw * DEG2RAD;
    return {x + std::sin(a) * p.s + std::cos(a) * p.t, floor + slope * p.s + p.up, -(d + std::cos(a) * p.s - std::sin(a) * p.t)};
  }
};

// The uptown Broadway platform at Union Sq, round the rooms that stand in the middle of it. The columns stand
// in two rows and the floor climbs toward 16 St, so the way round crosses between columns, never through one.
inline const Platform UNION{"bway_up", -23.61f, 93.81f, 340.3f, 7.805f, .0252f, {"N", "Q", "R", "W"},
  {{Kiosk, -24, -.8f, 270, -25.2f, -2.7f}, {Hanging, -17.5f, .6f, 180, -21.2f, .9f}, {Map, -2, -.95f, 270, -3.0f, -2.52f},
   {Clock, 8, -.4f, 180, 5.0f, -.7f}, {Column, 11.5f, -.4f, 180, 8.6f, -.6f}, {Enamel, -2, 1.66f, 90, -0.4f, 2.88f},
   {Notice, 2.16f, .35f, 0, 5.0f, 1.0f}, {Exit, -28, .4f, 0, -24.6f, .6f}},
  {{-20.5f, -2.7f, -19, -.9f}, {-13, -2.4f, -7, -2.6f}, {1.5f, -2.6f, 3.5f, -2.2f}, {8, -2.2f, 9, -1.2f},
   {6, -2.4f, 2, -2.4f}, {2, 2.9f, 4, 2.6f}, {-6.8f, 2.75f, -8, 1.1f}, {-16, .6f, -20, -2.95f}, {-15.8f, 1.3f, -16.2f, -.6f}},
  {Column, 13.6f, 2.11f, 90, 13.6f, 2.95f}, 7, .78f, 1.25f, -.85f, 270,
  {{-6.3f, -.91f, 2.1f, 1.59f}, {-52.1f, -2, -43.7f, 1.8f}, {-33.6f, -.7f, -29, 1.4f}, {58, -.6f, 62.6f, 1.5f}},
  {-2.11f, 2.11f}, 0, 4.53f, {{3.8f, -.4f}, {999, 0}}, {{6.8f, 2.8f}, {3.8f, -.4f}}, {4.5f, -.85f}};
// The uptown 1 2 3 at Times Sq, round the block between the stairs. One row of columns down the middle, and
// the row of cases runs the other way, back toward 40 St.
inline const Platform TIMES{"irt_up", -43.3f, -17.5f, 28.6f, 6.10f, 0, {"1", "2", "3", ""},
  {{Kiosk, 6, -.8f, 270, 5.0f, -2.7f}, {Hanging, 19.5f, -.6f, 180, 16.7f, -.9f}, {Map, 35.5f, -1.54f, 270, 34.0f, -2.65f},
   {Clock, 46, -1.0f, 180, 42.8f, -1.4f}, {Column, 50, -1.0f, 180, 47.2f, -1.2f}, {Enamel, 34.5f, 1.57f, 90, 36.0f, 2.72f},
   {Notice, 39.1f, 0, 0, 42.3f, 1.1f}, {Exit, 14.5f, 1.2f, 0, 17.5f, 1.8f}},
  {{10, -2.6f, 13, -1}, {21, -2.2f, 26, -2.65f}, {38, -2.65f, 40.5f, -.8f}, {44, 1.9f, 46, 2.5f},
   {50, 2.5f, 45.5f, 2.5f}, {41, 2.8f, 37, 2.45f}, {28.5f, 2.85f, 24, 2.3f}, {16, 2, 13.5f, -1.8f}, {19, 2.4f, 14.2f, .6f}},
  {Column, 43.95f, 0, 90, 43.95f, 1.6f}, 19, -.78f, 1.3f, 2.6f, 90,
  {{23, -1.5f, 27, 1.5f}, {30.5f, -1.5f, 39, 1.5f}, {54, -1.5f, 61.5f, 1.5f}, {-70, -1.5f, -64.5f, 1.5f}},
  {0, 0}, -70.3f, 4.57f, {{40, 2.5f}, {999, 0}}, {{999, 0}, {999, 0}}, {999, 0}};

inline const Platform &platform_of(Game &g) { return g.station && g.station->name == "times_sq" ? TIMES : UNION; }
inline int sign_index(const std::string &id, const std::vector<Choice> &choices) {
  static constexpr const char *IDS[] = {"continue", "play", "station", "today", "seed", "trips", "settings", "quit"};
  if (id == "mode") return 1;  // the modifiers live on the Play board, among its circles
  if (id == "round" || id == "accessibility" || id == "everything") return 6;
  if (id == "back") return 7;
  for (int i = 0; i < 8; i++)
    if (id == IDS[i] || (i == 5 && id == "best")) return i;
  // A row this look has never heard of gets a real place of its own: the map case when Station is not using
  // it, and otherwise the screen by the track when no trip is waiting there.
  auto has = [&](const char *want) { return std::ranges::any_of(choices, [&](const Choice &c) { return c.id == want; }); };
  return !has("station") || has("continue") ? 2 : 0;
}
struct Pose { P at, gaze; };
inline Pose stand_at(const Spot &s) { return {{s.cam_s, s.cam_t, eye_of(s.kind)}, {s.s, s.t, read_of(s.kind)}}; }
// The way between two signs: a curve through the open part of the platform, with your eyes turning to where
// you are going and settling on the sign as you arrive. It is a plain function of where the picking has got
// to, so pressing again on the way retargets it in the same frame and it never has to finish first.
inline Pose between_signs(Pose a, P c, P d, Pose b, float u, float ahead = .6f) {
  const float v = 1 - u;
  P at = a.at * (v * v * v) + c * (3 * v * v * u) + d * (3 * v * u * u) + b.at * (u * u * u);
  const float long_ = std::max(flat(a.at, b.at), .01f);
  P gaze = lerp(a.gaze, b.gaze, smooth(u)) + P{(b.at.s - a.at.s) / long_, (b.at.t - a.at.t) / long_, 0} * (std::sin(u * 3.14159f) * ahead);
  return {at, gaze};
}
// A longer way, through places of its own. It follows the open platform from place to place and rounds each
// corner a little, so it can never bulge out over the tracks the way a free curve through the same places can.
inline std::vector<P> route_points(const std::vector<P> &p) {
  if (p.size() < 3) return p;
  std::vector<P> out{p[0]};
  for (size_t i = 1; i + 1 < p.size(); i++) {
    const float a = flat(p[i - 1], p[i]), b = flat(p[i], p[i + 1]), trim = std::min({1.4f, a * .35f, b * .35f});
    const P in = lerp(p[i], p[i - 1], a > 0 ? trim / a : 0), on = lerp(p[i], p[i + 1], b > 0 ? trim / b : 0);
    out.push_back(in);
    for (int k = 1; k < 12; k++) {
      const float u = k / 12.f, v = 1 - u;
      out.push_back(in * (v * v) + p[i] * (2 * v * u) + on * (u * u));
    }
    out.push_back(on);
  }
  out.push_back(p.back());
  return out;
}
inline P along_route(const std::vector<P> &given, float u) {
  const std::vector<P> p = route_points(given);
  if (p.size() < 2) return p.empty() ? P{} : p[0];
  std::vector<float> knot(p.size());
  for (size_t i = 1; i < p.size(); i++) knot[i] = knot[i - 1] + flat(p[i - 1], p[i]);
  const float want = std::clamp(u, 0.f, 1.f) * knot.back();
  size_t i = 1;
  while (i + 1 < p.size() && knot[i] < want) i++;
  return lerp(p[i - 1], p[i], knot[i] > knot[i - 1] ? (want - knot[i - 1]) / (knot[i] - knot[i - 1]) : 0);
}
inline float route_long(const std::vector<P> &p) {
  float n = 0;
  for (size_t i = 1; i < p.size(); i++) n += flat(p[i - 1], p[i]);
  return n;
}

// One leg of the loop. When a row is missing, Station say, the camera still travels the loop past the place
// where its sign would have been, on exactly the curves that were checked for the full loop.
inline Pose loop_leg(const Platform &st, int a, int b, float u) {
  if (a == b) return stand_at(st.main[a]);
  const int fwd = (b - a + 8) % 8;
  if (!(a == 7 && b == 1) && fwd > 4) return loop_leg(st, b, a, 1 - u);
  if (!(a == 7 && b == 1) && fwd > 1) {
    const float f = 1.f / fwd;
    return u < f ? loop_leg(st, a, (a + 1) % 8, u / f) : loop_leg(st, (a + 1) % 8, b, (u - f) / (1 - f));
  }
  if (a == 6 && b == 7 && st.slope > 0) {  // round the rooms on the east lane, which one curve cannot do
    Pose from = stand_at(st.main[a]), to = stand_at(st.main[b]);
    return {along_route({from.at, {6.8f, 2.8f, 1.9f}, {-9, 2.7f, 1.9f}, to.at}, u), lerp(from.gaze, to.gaze, smooth(u))};
  }
  const float *v = st.via[a == 7 && b == 1 ? 8 : a];
  return between_signs(stand_at(st.main[a]), {v[0], v[1], 1.95f}, {v[2], v[3], 1.95f}, stand_at(st.main[b]), u);
}
inline float row_step_of(const Platform &st, size_t n) { return (st.row_step > 0 ? 1 : -1) * std::clamp(36.f / std::max(8.f, static_cast<float>(n) - 1), std::fabs(st.row_step), 1.3f); }
inline Pose page_pose(const Platform &st, Menu &m) {
  if (m.page == Menu::Main || m.page == Menu::PlayPage) {
    const int n = static_cast<int>(m.choices.size());
    const float at = m.page == Menu::Main ? m.ring : std::clamp(m.pos, 0.f, n - 1.f);
    const int i = std::min(((static_cast<int>(std::floor(at)) % n) + n) % n, n - 1), j = m.page == Menu::Main ? (i + 1) % n : std::min(i + 1, n - 1);
    const int a = sign_index(m.choices[static_cast<size_t>(i)].id, m.choices), b = sign_index(m.choices[static_cast<size_t>(j)].id, m.choices);
    return loop_leg(st, a, b, at - std::floor(at));
  }
  if (m.page == Menu::SeedPage) {
    Pose a = stand_at(st.main[4]);
    a.gaze.up = 1.66f;  // the whole plate in the picture, foot and all, while you type on it
    return between_signs(a, lerp(a.at, stand_at(st.seed_back).at, .33f), lerp(a.at, stand_at(st.seed_back).at, .67f), stand_at(st.seed_back), std::clamp(m.pos, -.25f, 1.25f), .8f);
  }
  // From sheet to sheet inside the one notice case, close enough to read the one you are on.
  const Spot &cs = st.main[6];
  auto sheet = [&](float i) {
    const int cols = 3, k = static_cast<int>(std::round(i));
    return P{0, (k % cols - 1) * .5f, 1.52f - (k / cols) * .42f};
  };
  const float i0 = std::floor(std::clamp(m.pos, 0.f, static_cast<float>(m.choices.size()) - 1));
  const P c = lerp(sheet(i0), sheet(std::min(i0 + 1, static_cast<float>(m.choices.size()) - 1)), smooth(std::clamp(m.pos, 0.f, static_cast<float>(m.choices.size()) - 1) - i0));
  return {{cs.s + 1.3f, cs.t - c.t, c.up + .08f}, {cs.s, cs.t - c.t, c.up}};
}

// Where the camera has got to, and the way it is travelling between pages. The signs of the main page stay
// where they are while you are on another page, because they are part of the station now.
struct State {
  int page = -1;
  Pose was{};
  std::vector<P> route;
  P gaze_from{}, at_from{};
  float started = 0, lasts = 0, seen = -1, opened = -1;
  const char *where = nullptr;
  std::vector<Choice> main, row, play;
  int row_page = -1;
};
inline State &state() {
  static State s;
  return s;
}
inline std::vector<P> gates_for(const Platform &st, int from, int to) {
  const bool leaving = to == Menu::Main;
  const int page = leaving ? from : to;
  if (page == Menu::Main || page == Menu::SeedPage) return {};
  std::vector<P> out;
  const auto &gates = page == Menu::YourTrips ? st.best_gates : st.settings_gates;
  if (page != Menu::YourTrips && page != Menu::Settings) return {};
  if (from != Menu::Main && to != Menu::Main) return {};
  if (leaving && st.row_gate[0] < 900) out.push_back({st.row_gate[0], st.row_gate[1], 1.8f});
  std::vector<P> g;
  for (auto &q : gates)
    if (q[0] < 900) g.push_back({q[0], q[1], 1.9f});
  if (leaving) std::ranges::reverse(g);
  out.insert(out.end(), g.begin(), g.end());
  return out;
}
inline Pose camera_pose(const Platform &st, Menu &m) {
  State &s = state();
  if (m.time < s.seen || m.opened != s.opened || st.zone != s.where) s = {}, s.opened = m.opened, s.where = st.zone;
  s.seen = m.time;
  if (m.page == Menu::Main || m.page == Menu::PlayPage) {
    s.main = m.choices;
    const float n = static_cast<float>(m.choices.size());  // going round many times leaves you where you are
    while (m.ring >= n) m.ring -= n, m.ring_to -= n;
    while (m.ring < 0) m.ring += n, m.ring_to += n;
  }
  if (m.page == Menu::PlayPage) s.play = m.choices;
  if (m.page != Menu::Main && m.page != Menu::SeedPage && m.page != Menu::PlayPage && m.page != Menu::YourTrips) s.row = m.choices, s.row_page = m.page;
  const Pose want = page_pose(st, m);
  if (s.page < 0) s.page = m.page, s.was = want;
  if (s.page != m.page) {
    s.route = {s.was.at};
    s.route.push_back({s.was.at.s, -2.3f, 1.9f});  // every page change walks out to the open lane first
    s.route.push_back({want.at.s, -2.3f, 1.9f});
    s.route.push_back(want.at);
    s.gaze_from = s.was.gaze, s.at_from = s.was.at, s.started = m.time;
    s.lasts = std::clamp(.6f + route_long(s.route) * .03f, .7f, .9f), s.page = m.page;
  }
  Pose now = want;
  if (const float u = s.lasts > 0 ? (m.time - s.started) / s.lasts : 1; u < 1) {
    s.route.back() = want.at;  // the far end keeps moving if you press again on the way there
    const float e = smooth(u), long_ = std::max(flat(s.at_from, want.at), .01f);
    now.at = along_route(s.route, e);
    now.gaze = lerp(s.gaze_from, want.gaze, e) + P{(want.at.s - s.at_from.s) / long_, (want.at.t - s.at_from.t) / long_, 0} * (std::sin(u * 3.14159f) * .6f);
  }
  return s.was = now;
}

inline Ink shade(Ink c, float k) { return {static_cast<unsigned char>(c.r * k), static_cast<unsigned char>(c.g * k), static_cast<unsigned char>(c.b * k), c.a}; }

// Painting one sign in the station. x is metres from its left edge and y metres up from its foot, so what is
// written here is the size it would be on the real thing, and the lens bends it the way it bends the platform.
struct Face {
  Canvas &c;
  const Platform &st;
  Spot sp;
  float wide, tall, bottom, see = 1;
  Face(Canvas &c_, const Platform &st_, Spot sp_) : c(c_), st(st_), sp(sp_), wide(size_of(sp_.kind)[0]), tall(size_of(sp_.kind)[1]), bottom(size_of(sp_.kind)[2]) {}
  P local(float x, float y, float out = 0) const {
    const float a = sp.faces * DEG2RAD, f[2] = {std::cos(a), std::sin(a)}, r[2] = {std::sin(a), -std::cos(a)};
    return {sp.s + r[0] * (x - wide / 2) + f[0] * out, sp.t + r[1] * (x - wide / 2) + f[1] * out, bottom + y};
  }
  Dot at(float x, float y, float out = 0) const { return c.project(st.world(local(x, y, out))).value_or(Dot{-9999, -9999}); }
  bool here() const { return c.project(st.world(local(0, 0))) && c.project(st.world(local(wide, tall))) && c.project(st.world(local(wide, 0))) && c.project(st.world(local(0, tall))); }
  void quad(float x0, float y0, float x1, float y1, Ink ink, float out = 0) const {
    ink = alpha(shade(ink, .35f + .65f * see), see > .02f ? 1 : see * 50);
    const int n = 6, k = 4;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < k; j++) {
        const float a = x0 + (x1 - x0) * i / n, b = x0 + (x1 - x0) * (i + 1) / n, e = y0 + (y1 - y0) * j / k, f = y0 + (y1 - y0) * (j + 1) / k;
        // The lamps are above the platform, so the top of a sign catches them and the foot falls away.
        auto lit = [&](float y) { return shade(ink, .78f + .34f * std::clamp((bottom + y - .4f) / 2.4f, 0.f, 1.f)); };
        c.quad({{at(a, f, out), at(b, f, out), at(b, e, out), at(a, e, out)}}, {lit(f), lit(f), lit(e), lit(e)});
      }
  }
  void quad4(P a, P b, P d, P e, Ink ink) const {
    ink = shade(ink, .35f + .65f * see);
    auto put = [&](P p) { return c.project(st.world(p)).value_or(Dot{-9999, -9999}); };
    c.quad({{put(a), put(b), put(d), put(e)}}, ink);
  }
  void line(float x0, float y0, float x1, float y1, float thick, Ink ink, float out = .01f) const { c.line(at(x0, y0, out), at(x1, y1, out), thick, shade(ink, .35f + .65f * see)); }
  void box(float deep, Ink side, Ink top) const {  // the thickness of it, seen from wherever you stand
    quad4(local(0, tall, 0), local(wide, tall, 0), local(wide, tall, -deep), local(0, tall, -deep), top);
    quad4(local(0, 0, 0), local(0, 0, -deep), local(0, tall, -deep), local(0, tall, 0), side);
    quad4(local(wide, 0, 0), local(wide, tall, 0), local(wide, tall, -deep), local(wide, 0, -deep), shade(side, .8f));
    quad4(local(0, 0, 0), local(wide, 0, 0), local(wide, 0, -deep), local(0, 0, -deep), shade(side, .6f));
  }
  float words(const std::string &s, float x, float y, float h, Ink ink, bool bold = true, float room = 0, int align = 0, float out = .012f) const {
    if (s.empty()) return 0;
    if (room > 0) h = std::min(h, room / std::max(.1f, c.capitals(s, bold)));
    const float w = c.capitals(s, bold) * h;
    x -= align == 1 ? w / 2 : align == 2 ? w : 0;
    c.warp(s, shade(ink, .35f + .65f * see), bold, [&](float letters, float up) { return at(x + letters * h, y + up * h, out); }, 0, 4);
    return w;
  }
  void wrapped(const std::string &s, float x, float y, float h, Ink ink, float room, bool bold = false, int lines = 4) const {
    std::string line_;
    int done = 0;
    auto put = [&] {
      if (!line_.empty() && done < lines) words(line_, x, y - done * h * 1.45f, h, ink, bold, room), done++;
      line_.clear();
    };
    for (size_t i = 0; i <= s.size(); i++) {
      const size_t j = s.find(' ', i);
      const std::string word = s.substr(i, j == std::string::npos ? j : j - i);
      if (!line_.empty() && c.capitals(line_ + " " + word, bold) * h > room) put();
      line_ += (line_.empty() ? "" : " ") + word;
      if (j == std::string::npos) break;
      i = j;
    }
    put();
  }
  void screws(Ink ink = {150, 155, 160, 255}) const {
    for (float x : {.035f, wide - .035f}) for (float y : {.035f, tall - .035f}) {
      const Dot p = at(x, y, .014f), q = at(x + .012f, y, .014f);
      c.circle(p, std::max(1.2f, std::hypot(q.x - p.x, q.y - p.y)), shade(ink, .35f + .65f * see));
    }
  }
  void glass(float x0, float y0, float x1, float y1, unsigned char strong = 34) const {
    // A lamp reflected in the glass. Where it sits depends on where you stand, so it slides the way a real
    // one does while the camera travels, instead of riding on the sign like a sticker.
    const P eye = state().was.at;
    const float a = sp.faces * DEG2RAD, side = (eye.s - sp.s) * std::sin(a) - (eye.t - sp.t) * std::cos(a), away = std::max(flat(eye, {sp.s, sp.t, 0}), .3f);
    const float at_ = std::clamp(.5f - side / away * .55f, -.2f, 1.2f);
    for (auto [off, w, k] : {std::tuple{0.f, .3f, 1.f}, {-.34f, .1f, .55f}}) {
      const float x = x0 + (x1 - x0) * (at_ + off);
      c.shape({at(x, y1, .02f), at(x + (x1 - x0) * w, y1, .02f), at(x + (x1 - x0) * (w - .18f), y0, .02f), at(x - (x1 - x0) * .18f, y0, .02f)},
              Ink{214, 232, 240, static_cast<unsigned char>(strong * k * see)});
    }
  }
  // Chips and wear along the edges, the same ones every time you look at this sign.
  void worn(int seed, Ink under) const {
    for (int i = 0; i < 14; i++) {
      const float u = share(seed * 17 + i * 5), v = share(seed * 29 + i * 11), r = .006f + share(seed + i * 7) * .02f;
      const bool top = i % 3 == 0, foot = i % 3 == 1;
      const float x = top || foot ? u * wide : (i % 2 ? .004f : wide - .004f), y = top ? tall - .004f : foot ? .004f : v * tall;
      c.shape({at(x - r, y, .018f), at(x, y + r * .8f, .018f), at(x + r, y - r * .3f, .018f), at(x + r * .2f, y - r, .018f)}, shade(under, .35f + .65f * see));
    }
    for (int i = 0; i < 5; i++) {  // grime that ran down from the top edge
      const float x = share(seed * 41 + i * 13) * wide;
      quad(x, tall * (.45f + share(seed + i) * .3f), x + .012f, tall, {0, 0, 0, 36}, .016f);
    }
  }
  void rods(float up = .5f) const {
    for (float x : {wide * .18f, wide * .82f}) {
      c.line(at(x, tall, -.03f), at(x, tall + up, -.03f), 4, shade(Ink{52, 55, 60, 255}, .35f + .65f * see));
      quad(x - .05f, tall + up - .015f, x + .05f, tall + up, {40, 43, 48, 255}, -.03f);
      quad(x - .035f, tall - .01f, x + .035f, tall + .05f, {70, 74, 80, 255}, -.02f);
    }
  }
  void grain(int seed) const {
    if (see < .55f) return;
    for (int i = 0; i < 150; i++) {
      const float x = share(seed * 61 + i * 7) * wide, y = share(seed * 83 + i * 13) * tall, r = .004f + share(seed + i * 3) * .012f;
      quad(x, y, x + r, y + r * .7f, i % 2 ? Ink{0, 0, 0, 26} : Ink{255, 252, 240, 20}, .024f);
    }
  }
  // The one you are on is lit, and carries the yellow line the station uses where you have to stand.
  void lit(bool on, float y = 0) const {
    if (on) quad(.02f, y + .006f, wide - .02f, y + .022f, {232, 190, 30, 230}, .016f);
  }
};

inline const Ink SIGN_BLACK{24, 25, 29, 255}, SIGN_WHITE{233, 233, 226, 255}, SIGN_SOFT{178, 182, 184, 255}, SIGN_YELLOW{252, 204, 10, 255}, SIGN_STEEL{92, 98, 105, 255}, SIGN_CREAM{219, 214, 198, 255}, SIGN_RED{190, 10, 18, 255};

inline void draw_map_art(const Face &f, float x0, float y0, float x1, float y1, int seed) {
  f.quad(x0, y0, x1, y1, {226, 223, 208, 255}, .006f);
  for (int i = 0; i < 16; i++) f.quad(x0 + (x1 - x0) * i / 16, y0, x0 + (x1 - x0) * i / 16 + .004f, y1, {255, 254, 248, 170}, .007f);
  for (int i = 0; i < 22; i++) f.quad(x0, y0 + (y1 - y0) * i / 22, x1, y0 + (y1 - y0) * i / 22 + .004f, {255, 254, 248, 170}, .007f);
  f.quad(x0, y0, x0 + (x1 - x0) * .16f, y1, {178, 198, 205, 255}, .008f);  // the river
  static constexpr Ink LINES[] = {{0, 147, 60, 255}, {200, 16, 22, 255}, {0, 57, 166, 255}, {252, 180, 10, 255}, {128, 129, 131, 255}, {185, 51, 173, 255}};
  for (int i = 0; i < 6; i++) {
    float x = x0 + (x1 - x0) * (.08f + .15f * i), y = y0;
    for (int k = 0; k < 5; k++) {
      const float nx = std::clamp(x + (share(seed * 31 + i * 7 + k) - .42f) * (x1 - x0) * .3f, x0 + .03f, x1 - .03f), ny = y0 + (y1 - y0) * (k + 1) / 5;
      f.line(x, y, nx, ny, 3.5f, shade(LINES[i], .82f), .01f);
      const Dot p = f.at(nx, ny, .012f), q = f.at(nx + .014f, ny, .012f);
      f.c.circle(p, std::max(1.5f, std::hypot(q.x - p.x, q.y - p.y)), SIGN_WHITE);
      x = nx, y = ny;
    }
  }
  for (int i = 0; i < 9; i++) f.quad(x0 + .05f, y0 + (y1 - y0) * i / 9, x0 + .05f + (x1 - x0) * (.2f + share(seed + i * 3) * .3f), y0 + (y1 - y0) * i / 9 + .008f, {170, 172, 168, 160}, .008f);
}

inline void draw_main_sign(Canvas &c, const Platform &st, int i, const Choice &ch, bool on, float see) {
  Spot sp = st.main[i];
  if (sp.kind == Hanging || sp.kind == Exit || sp.kind == Clock) sp.s += std::sin(state().seen * .8f + i * 2.1f) * .008f;
  Face f(c, st, sp);
  f.see = see;
  if (!f.here()) return;
  const float W = f.wide, H = f.tall;
  if (f.sp.kind == Hanging || f.sp.kind == Exit) {
    f.quad4(f.local(-.1f, -f.bottom, .5f), f.local(W + .1f, -f.bottom, .5f), f.local(W + .1f, -f.bottom, -.2f), f.local(-.1f, -f.bottom, -.2f), {0, 0, 0, 60});
    f.rods(), f.box(.07f, {34, 36, 40, 255}, {70, 75, 82, 255});
    f.quad(0, 0, W, H, SIGN_BLACK), f.quad(0, H - .02f, W, H, {74, 79, 86, 255}, .004f), f.quad(0, 0, W, .014f, {10, 10, 12, 255}, .004f);
    for (int k = 1; k < 4; k++) f.quad(k * W / 4, .01f, k * W / 4 + .005f, H - .01f, {0, 0, 0, 90}, .006f);
    if (f.sp.kind == Exit) {
      f.quad(.07f, .24f, .6f, .41f, SIGN_RED, .008f), f.words("Exit", .335f, .28f, .095f, SIGN_WHITE, true, .42f, 1);
      f.words(ch.label, .7f, .21f, .17f, SIGN_WHITE, true, 1.1f);
      f.words(ch.detail, .08f, .07f, .075f, SIGN_SOFT, false, W - .16f);
      f.words("^", W - .12f, .2f, .2f, SIGN_WHITE, true, .2f, 2);
    } else {
      f.quad(.08f, H - .07f, W - .08f, H - .055f, SIGN_WHITE, .008f);
      f.words(ch.label, .1f, .15f, .2f, SIGN_WHITE, true, 1.4f);
      f.words(ch.detail, .10f, .055f, .08f, SIGN_SOFT, false, 1.9f);
      for (int k = 0; k < 4 && st.letters[k][0]; k++) {
        const Dot p = f.at(W - .86f + k * .24f, .30f, .014f), q = f.at(W - .86f + k * .24f, .375f, .014f);
        c.bullet(st.letters[k], p, std::max(3.f, std::fabs(q.y - p.y)), see);
      }
    }
    f.glass(0, 0, W, H, 16), f.worn(i * 3 + 1, {120, 122, 118, 255}), f.grain(i * 3 + 1), f.screws(), f.lit(on);
  } else if (f.sp.kind == Clock) {
    f.rods(.24f), f.box(.15f, {26, 28, 31, 255}, {52, 56, 62, 255});
    f.quad(0, 0, W, H, {18, 19, 21, 255}), f.quad(.06f, .05f, W - .06f, H - .05f, {5, 10, 7, 255}, .008f);
    const Ink led{138, 220, 88, 255}, soon{240, 170, 40, 255};
    f.words(ch.label, .12f, .27f, .14f, led, true, .8f);
    f.words(ch.value, W - .12f, .26f, .13f, soon, true, .9f, 2);
    f.words(ch.detail, .12f, .09f, .07f, led, true, 1.18f);
    if (!ch.station.empty()) f.words(ch.station, W - .12f, .09f, .07f, soon, true, .5f, 2);
    for (int k = 0; k < 12; k++) f.quad(.06f, .05f + k * .032f, W - .06f, .058f + k * .032f, {0, 0, 0, 70}, .018f);
    f.worn(i * 3 + 1, {90, 92, 96, 255}), f.grain(i * 3 + 1), f.lit(on);
  } else if (f.sp.kind == Map || f.sp.kind == Notice) {
    f.box(.09f, {38, 41, 46, 255}, {66, 71, 78, 255});
    f.quad(0, 0, W, H, {30, 33, 38, 255});
    f.quad(.045f, .045f, W - .045f, H - .045f, SIGN_CREAM, .006f);
    f.quad(.045f, H - .42f, W - .045f, H - .045f, SIGN_BLACK, .01f);
    f.quad(.09f, H - .10f, W - .09f, H - .088f, SIGN_WHITE, .014f);
    f.words(ch.label, .09f, H - .30f, .145f, SIGN_WHITE, true, W - .18f);
    if (f.sp.kind == Map) {
      draw_map_art(f, .08f, .30f, W - .08f, H - .48f, 7);
      f.quad(.08f, .08f, W - .08f, .26f, SIGN_BLACK, .01f);
      f.words(ch.value, W / 2, .125f, .105f, on ? SIGN_YELLOW : SIGN_WHITE, true, W - .25f, 1);
      if (on) for (float x : {.14f, W - .14f}) f.words(x < W / 2 ? "<" : ">", x, .11f, .13f, SIGN_SOFT, true, .1f, 1);
    } else {
      f.wrapped(ch.detail, .10f, H - .58f, .085f, {40, 42, 46, 255}, W - .2f, false, 3);
      for (int k = 0; k < 7; k++) {
        const float y = .18f + k * .11f;
        f.quad(.10f, y, .10f + (W - .3f) * (.45f + share(k * 7 + 3) * .5f), y + .018f, {150, 152, 148, 255}, .008f);
        f.quad(W - .18f, y - .01f, W - .10f, y + .035f, k % 3 ? Ink{40, 44, 50, 255} : Ink{190, 60, 40, 255}, .008f);
      }
    }
    f.glass(.045f, .045f, W - .045f, H - .045f), f.worn(i * 3, {60, 62, 66, 255}), f.grain(i * 3), f.screws(), f.lit(on);
  } else if (f.sp.kind == Enamel) {
    f.quad(-.05f, -.05f, W + .05f, H + .05f, {214, 208, 192, 255}, -.01f);
    f.box(.035f, {24, 34, 44, 255}, {40, 54, 66, 255});
    f.quad(0, 0, W, H, {18, 38, 62, 255});
    for (int k = 0; k <= 24; k++) f.quad(k * W / 24, 0, k * W / 24 + .004f, H, {255, 255, 255, 26}, .006f);
    for (int k = 0; k <= 8; k++) f.quad(0, k * H / 8, W, k * H / 8 + .004f, {255, 255, 255, 26}, .006f);
    f.quad(.05f, .05f, W - .05f, .075f, {196, 164, 92, 255}, .01f), f.quad(.05f, H - .075f, W - .05f, H - .05f, {196, 164, 92, 255}, .01f);
    for (float x : {.05f, W - .075f}) f.quad(x, .05f, x + .025f, H - .05f, {196, 164, 92, 255}, .01f);
    f.words(ch.label, W / 2, .26f, .155f, {240, 236, 220, 255}, true, W - .3f, 1);
    f.words(ch.detail, W / 2, .11f, .07f, {190, 200, 210, 255}, false, W - .3f, 1);
    c.shape({f.at(.1f, H, .02f), f.at(W * .45f, H, .02f), f.at(W * .25f, 0, .02f), f.at(0, 0, .02f)}, Ink{210, 235, 245, static_cast<unsigned char>(30 * see)});
    f.worn(i * 3 + 2, {226, 220, 200, 255}), f.grain(i * 3 + 2), f.lit(on, -.05f);
  } else if (f.sp.kind == Column) {
    for (float y : {.06f, H - .10f}) f.quad(-.07f, y, W + .07f, y + .045f, {44, 48, 54, 255}, -.015f);  // the straps round the column
    f.box(.03f, {30, 32, 36, 255}, {58, 62, 68, 255});
    f.quad(0, 0, W, H, SIGN_BLACK);
    f.quad(.025f, .025f, W - .025f, .045f, SIGN_WHITE, .008f), f.quad(.025f, H - .045f, W - .025f, H - .025f, SIGN_WHITE, .008f);
    for (float x : {.025f, W - .045f}) f.quad(x, .025f, x + .02f, H - .025f, SIGN_WHITE, .008f);
    f.words(ch.label, W / 2, .72f, .11f, SIGN_WHITE, true, W - .09f, 1);
    f.wrapped(ch.detail, .055f, .56f, .055f, SIGN_SOFT, W - .11f, false, 5);
    f.screws(), f.lit(on);
  } else {  // the slim screen on two stainless legs
    f.quad4(f.local(-.05f, -.52f, .2f), f.local(W + .05f, -.52f, .2f), f.local(W + .05f, -.52f, -.14f), f.local(-.05f, -.52f, -.14f), {0, 0, 0, 90});
    for (float x : {.07f, W - .07f}) {
      f.quad(x - .025f, -.52f, x + .025f, .1f, SIGN_STEEL, -.02f);
      f.quad(x - .07f, -.52f, x + .07f, -.49f, {50, 54, 60, 255}, -.02f);
    }
    f.box(.09f, {70, 76, 84, 255}, {120, 126, 134, 255});
    f.quad(0, 0, W, H, {86, 92, 100, 255});
    f.quad(.045f, .07f, W - .045f, H - .07f, {10, 14, 20, 255}, .008f);
    f.quad(.045f, H - .30f, W - .045f, H - .07f, {0, 57, 140, 255}, .012f);
    f.wrapped(ch.label, .09f, H - .24f, .115f, SIGN_WHITE, W - .18f, true, 2);
    f.words(ch.value, W / 2, .86f, .17f, on ? SIGN_YELLOW : SIGN_WHITE, true, W - .16f, 1);
    f.wrapped(ch.detail, .09f, .68f, .07f, SIGN_SOFT, W - .18f, false, 4);
    for (int k = 0; k < 4; k++) f.quad(.09f, .14f + k * .07f, .09f + (W - .25f) * (.4f + share(k + 9) * .55f), .155f + k * .07f, {70, 90, 110, 255}, .01f);
    f.glass(.045f, .07f, W - .045f, H - .07f), f.lit(on);
  }
}

// One case in the row the long pages write themselves on.
inline void draw_case(Canvas &c, const Platform &st, int i, const Choice *ch, bool on, float see, int page, float step) {
  Face f(c, st, {Case, st.row_s + step * i, st.row_t, st.row_faces, 0, 0});
  f.see = see;
  if (!f.here()) return;
  const float W = f.wide, H = f.tall;
  f.quad4(f.local(-.06f, -.08f, .22f), f.local(W + .06f, -.08f, .22f), f.local(W + .06f, -.08f, -.16f), f.local(-.06f, -.08f, -.16f), {0, 0, 0, 90});
  for (float x : {.06f, W - .06f}) f.quad(x - .03f, -.08f, x + .03f, .02f, {30, 32, 36, 255}, -.02f);
  f.box(.1f, {36, 39, 44, 255}, {64, 69, 76, 255});
  f.quad(0, 0, W, H, {28, 31, 36, 255});
  const bool back = ch && ch->kind == Choice::Back, best = (page == Menu::YourTrips || page == Menu::Daily) && ch && !back;
  f.quad(.04f, .04f, W - .04f, H - .04f, best ? Ink{20, 34, 52, 255} : SIGN_CREAM, .006f);
  if (back) {
    f.quad(.04f, H - .46f, W - .04f, H - .04f, SIGN_RED, .01f);
    f.words("Exit", W / 2, H - .34f, .16f, SIGN_WHITE, true, W - .2f, 1);
    f.words(ch->label, W / 2, .95f, .17f, {30, 32, 36, 255}, true, W - .16f, 1);
    f.words("^", W / 2, .45f, .3f, {30, 32, 36, 255}, true, .3f, 1);
  } else if (best) {
    for (int k = 0; k <= 10; k++) f.quad(.04f + k * (W - .08f) / 10, .04f, .044f + k * (W - .08f) / 10, H - .04f, {255, 255, 255, 22}, .008f);
    f.quad(.08f, H - .10f, W - .08f, H - .082f, {196, 164, 92, 255}, .01f), f.quad(.08f, .082f, W - .08f, .10f, {196, 164, 92, 255}, .01f);
    if (!ch->seed.empty()) {
      const Ink medal = ch->medal == "Gold" || ch->medal == "Top time" ? Ink{246, 190, 40, 255} : ch->medal == "Silver" ? Ink{190, 200, 208, 255} : ch->medal == "Bronze" ? Ink{198, 118, 62, 255} : Ink{100, 108, 118, 255};
      const Dot p = f.at(W / 2, H - .28f, .014f), q = f.at(W / 2, H - .19f, .014f);
      c.circle(p, std::max(3.f, std::fabs(q.y - p.y)), shade(medal, .35f + .65f * see));
      f.words(ch->seed, W / 2, 1.12f, .13f, {240, 236, 220, 255}, true, W - .16f, 1);
      f.words(ch->value, W / 2, .82f, .19f, on ? SIGN_YELLOW : SIGN_WHITE, true, W - .16f, 1);
      f.words(ch->medal, W / 2, .64f, .085f, medal, true, W - .16f, 1);
      f.words(ch->station, W / 2, .48f, .08f, SIGN_SOFT, false, W - .16f, 1);
      f.wrapped(ch->detail, .09f, .36f, .07f, SIGN_SOFT, W - .18f, false, 3);
    } else {
      f.wrapped(ch->label, .09f, 1.25f, .12f, SIGN_WHITE, W - .18f, true, 3);
      f.wrapped(ch->detail, .09f, .8f, .08f, SIGN_SOFT, W - .18f, false, 4);
    }
  } else {
    f.quad(.04f, H - .48f, W - .04f, H - .04f, SIGN_BLACK, .01f);
    f.quad(.09f, H - .10f, W - .09f, H - .088f, SIGN_WHITE, .014f);
    f.wrapped(ch->label, .09f, H - .21f, .085f, SIGN_WHITE, W - .18f, true, 3);
    f.quad(.08f, .96f, W - .08f, 1.22f, {22, 24, 28, 255}, .01f);
    f.words(ch->value, W / 2, 1.025f, .13f, on ? SIGN_YELLOW : SIGN_WHITE, true, W - .28f, 1);
    if (on && ch->turns()) for (float x : {.13f, W - .13f}) f.words(x < W / 2 ? "<" : ">", x, 1.01f, .15f, SIGN_SOFT, true, .1f, 1);
    f.wrapped(ch->detail, .09f, .84f, .072f, {42, 44, 48, 255}, W - .18f, false, 7);
    if (!ch->station.empty()) f.words(ch->station, .09f, .10f, .07f, {90, 92, 96, 255}, false, W - .2f);
    f.words(std::format("{}", i + 1), W - .09f, .10f, .06f, {130, 132, 128, 255}, false, .2f, 2);
  }
  f.glass(.04f, .04f, W - .04f, H - .04f), f.worn(i + 40, best ? Ink{226, 220, 200, 255} : Ink{70, 72, 76, 255}), f.grain(i + 40), f.screws(), f.lit(on);
}

inline bool visible(const Platform &st, P eye, const Spot &sp, float &see);
inline void add_hit(const Face &f, int i, std::vector<std::pair<float, Menu::Hit>> &hits, float away) {
  const Dot a = f.at(0, f.tall), b = f.at(f.wide, f.tall), d = f.at(f.wide, 0), e = f.at(0, 0);
  const float x0 = std::min({a.x, b.x, d.x, e.x}), x1 = std::max({a.x, b.x, d.x, e.x}), y0 = std::min({a.y, b.y, d.y, e.y}), y1 = std::max({a.y, b.y, d.y, e.y});
  if (x1 - x0 > 24 && y1 - y0 > 24) hits.push_back({away, {i, x0, y0, x1 - x0, y1 - y0}});
}

// Whether a sign can be seen from here, and how strongly. The overlay has no depth of its own, so a sign
// behind the rooms or behind a column is simply not drawn, the way the platform would not show it to you.
inline bool visible(const Platform &st, P eye, const Spot &sp, float &see) {
  const P at{sp.s, sp.t, read_of(sp.kind)};
  const float away = flat(eye, at);
  if (away > 42) return false;
  const float a = sp.faces * DEG2RAD;
  if ((eye.s - sp.s) * std::cos(a) + (eye.t - sp.t) * std::sin(a) < .25f) return false;  // you are behind it
  const float half = size_of(sp.kind)[0] / 2 * .92f;
  for (float o : {-half, 0.f, half}) {
    const P edge{sp.s + std::sin(a) * o, sp.t - std::cos(a) * o, at.up};
    for (auto &b : st.blocks)
      for (int k = 2; k < 30; k++) {
        const P p = lerp(eye, edge, k / 32.f);
        if (p.s > b[0] + .04f && p.s < b[2] - .04f && p.t > b[1] + .04f && p.t < b[3] - .04f) return false;
      }
  }
  see = std::clamp(1.15f - away / 46, .25f, 1.f);
  for (float t : st.col_t)
    for (int k = -20; k < 40; k++) {
      const P col{st.col_s + k * st.col_step, t, 0};
      if (flat(col, at) < .55f || flat(col, eye) < .4f) continue;
      const float u = std::clamp(((col.s - eye.s) * (at.s - eye.s) + (col.t - eye.t) * (at.t - eye.t)) / std::max(away * away, .01f), 0.f, 1.f);
      if (u > .04f && u < .96f && flat(col, lerp(eye, at, u)) < .17f) return false;
    }
  return true;
}

inline void draw_seed(Canvas &c, const Platform &st, Menu &m, std::vector<std::pair<float, Menu::Hit>> &hits, P eye) {
  for (int i = 0; i < 2; i++) {
    const Spot &sp = i ? st.seed_back : st.main[4];
    float see;
    if (!visible(st, eye, sp, see)) continue;
    Face f(c, st, sp);
    f.see = see;
    if (!f.here()) continue;
    const float W = f.wide, H = f.tall;
    for (float y : {.06f, H - .10f}) f.quad(-.07f, y, W + .07f, y + .045f, {44, 48, 54, 255}, -.015f);
    f.box(.03f, {30, 32, 36, 255}, {58, 62, 68, 255});
    f.quad(0, 0, W, H, SIGN_BLACK);
    if (i) {
      f.quad(.04f, H - .24f, W - .04f, H - .04f, SIGN_RED, .008f), f.words("Exit", W / 2, H - .19f, .09f, SIGN_WHITE, true, W - .12f, 1);
      f.words("Back", W / 2, .55f, .13f, SIGN_WHITE, true, W - .09f, 1);
    } else {
      f.words("Type a seed", W / 2, .82f, .07f, SIGN_SOFT, false, W - .07f, 1);
      f.quad(.03f, .46f, W - .03f, .72f, {6, 12, 9, 255}, .008f);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      f.words(shown, W / 2, .53f, .11f, m.typed.empty() ? Ink{70, 100, 80, 255} : Ink{138, 220, 88, 255}, true, W - .07f, 1);
      f.words(m.choices[0].label, W / 2, .32f, .062f, SIGN_WHITE, true, W - .08f, 1);
      f.wrapped(m.choices[0].detail, .055f, .24f, .04f, SIGN_SOFT, W - .11f, false, 4);
    }
    f.screws(), f.lit(m.at == i);
    add_hit(f, i, hits, flat(eye, {sp.s, sp.t, 0}));
  }
}

// Play is a real board in the station, not a picture over it. The piece is the hanging board the game
// already builds, rods and all, lit by the light grid the way people are, so the footage pass, the focus
// and anybody walking in front of it all treat it like everything else. Only its face is new, and the
// words go into a texture when they change, the way the arrival clocks do it.
struct Board {
  raylib::RenderTexture2D face{};
  raylib::Font bold{}, plain{};
  std::string shown;
  void paint(const Platform &st, const Choice &ch, bool exit = false) {
    const std::string key = std::string(st.zone) + ch.label + ch.detail;
    if (key == shown) return;
    shown = key;
    if (!face.id) face = raylib::LoadRenderTexture(1024, 208), bold = Hud::read("LiberationSans-Bold.ttf"), plain = Hud::read("LiberationSans-Regular.ttf");
    raylib::BeginTextureMode(face);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    raylib::ClearBackground({11, 12, 14, 255});
    // Folded sheet steel: a seam at each panel join, a lit top channel, grime and chips along the edges.
    for (int i = 0; i < 2600; i++) {
      const float x = share(i * 7 + 3) * 1024, y = share(i * 13 + 5) * 208;
      raylib::DrawRectangleV({x, y}, {2 + share(i) * 7, 1.5f}, i % 2 ? raylib::Color{0, 0, 0, 26} : raylib::Color{210, 214, 220, 8});
    }
    raylib::DrawRectangleLinesEx({2, 2, 1020, 204}, 5, {150, 156, 164, 255});
    raylib::DrawRectangle(36, 18, 952, 5, {238, 238, 232, 255});
    for (int k = 1; k < 4; k++) raylib::DrawRectangle(k * 256, 6, 2, 196, {0, 0, 0, 130}), raylib::DrawRectangle(k * 256 + 2, 6, 1, 196, {190, 196, 204, 42});
    for (int i = 0; i < 26; i++) {  // chips where the paint has gone, mostly at the foot
      const float x = share(i * 17 + 9) * 1024, y = i % 3 ? 196 + share(i * 5) * 10 : share(i * 11) * 12;
      raylib::DrawCircleV({x, y}, 1.5f + share(i * 3) * 4, {96, 98, 94, 170});
    }
    for (float x : {18.f, 1006.f}) for (float y : {16.f, 192.f}) raylib::DrawCircleV({x, y}, 5, {96, 102, 110, 255}), raylib::DrawLineEx({x - 4, y}, {x + 4, y}, 2, {40, 43, 48, 255});
    // The way a real board says it: the white rule, the word with room round it, and the trains at the right.
    raylib::DrawTextEx(bold, ch.label.c_str(), {exit ? 300.f : 36.f, 30}, 122, -2, {244, 244, 240, 255});
    int n = 0;
    for (const char *l : st.letters) n += l[0] != 0;
    for (int k = 0; k < (exit ? 0 : n); k++) {
      const float x = 1024 - 62 - (n - 1 - k) * 104;
      const bool yellow = std::string(st.letters[k]) == "N" || std::string(st.letters[k]) == "Q" || std::string(st.letters[k]) == "R" || std::string(st.letters[k]) == "W";
      raylib::DrawCircleV({x, 92}, 44, yellow ? raylib::Color{252, 204, 10, 255} : raylib::Color{200, 16, 22, 255});
      const float w = raylib::MeasureTextEx(bold, st.letters[k], 62, 0).x;
      raylib::DrawTextEx(bold, st.letters[k], {x - w / 2, 60}, 62, 0, yellow ? raylib::Color{12, 12, 14, 255} : raylib::Color{255, 255, 255, 255});
    }
    if (exit) {
      raylib::DrawRectangle(36, 34, 230, 92, {190, 10, 18, 255});
      raylib::DrawTextEx(bold, "Exit", {72, 52}, 62, 0, {255, 255, 255, 255});
      
    }
    raylib::EndTextureMode();
    raylib::GenTextureMipmaps(&face.texture), raylib::SetTextureFilter(face.texture, raylib::TEXTURE_FILTER_TRILINEAR);
  }
};
inline Board &board() { static Board b; return b; }
inline Board &exit_board() { static Board b; return b; }
// A copy of a piece with buffers of its own. A plain copy shares the instance buffer, so whichever copy
// drew last would decide where all of them stand, which is how Play went missing.
inline Piece clone_piece(const Piece &from) {
  Piece p = from;
  GLint points = 0, order = 0;
  glBindVertexArray(from.vao);
  glGetVertexAttribiv(0, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &points);
  glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &order);
  glGenVertexArrays(1, &p.vao), glGenBuffers(1, &p.copies);
  glBindVertexArray(p.vao);
  glBindBuffer(GL_ARRAY_BUFFER, static_cast<GLuint>(points));
  glEnableVertexAttribArray(0), glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 28, nullptr);
  glEnableVertexAttribArray(1), glVertexAttribPointer(1, 4, GL_BYTE, GL_TRUE, 28, reinterpret_cast<void *>(12));
  glEnableVertexAttribArray(2), glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 28, reinterpret_cast<void *>(16));
  glEnableVertexAttribArray(3), glVertexAttribPointer(3, 2, GL_UNSIGNED_SHORT, GL_TRUE, 28, reinterpret_cast<void *>(24));
  glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, static_cast<GLuint>(order));
  glBindBuffer(GL_ARRAY_BUFFER, p.copies);
  for (GLuint a : {4u, 5u, 6u, 7u}) glEnableVertexAttribArray(a), glVertexAttribPointer(a, a == 7 ? 2 : 4, GL_FLOAT, GL_FALSE, sizeof(Placed), reinterpret_cast<void *>(static_cast<size_t>(a - 4) * 16)), glVertexAttribDivisor(a, 1);
  glBindVertexArray(0);
  p.placed.clear(), p.shown.clear(), p.sent.clear();
  return p;
}
inline void hang_play(Game &g, Menu &m, const Platform &st) {
  if (!g.station || g.station->name == "hall") return;
  const std::vector<Choice> &main = state().main.empty() ? m.choices : state().main;
  const auto play = std::ranges::find_if(main, [](const Choice &c) { return c.id == "play"; });
  if (play == main.end()) return;
  board().paint(st, *play);
  Piece &p = g.station->rooms.pieces.contains("boards") ? g.station->rooms.piece("boards") : g.station->rooms.make_boards();
  p.parts[0].color = board().face.texture.id, p.parts[0].rows = -1.f / 16, p.parts[0].next = 1;  // a render texture is the other way up
  const Spot &sp = st.main[1];
  const float a = st.yaw * DEG2RAD, x = st.x + std::sin(a) * sp.s + std::cos(a) * sp.t, d = st.d + std::cos(a) * sp.s - std::sin(a) * sp.t;
  Placed q = Game::stands(g.place(st.zone, x, d), st.yaw + sp.faces, 2.12f);
  q.y = st.floor + st.slope * sp.s + 2.12f;  // the platform's own floor here, not whatever cell the rods are over
  const bool on = m.page == Menu::Main && m.here().id == "play";
  q.r = q.g = q.b = on ? 1.1f : .92f, q.pick = 1;  // the picked one is lit, and that is all
  p.placed = {q};
  const auto quit = std::ranges::find_if(main, [](const Choice &c) { return c.id == "quit"; });
  if (quit != main.end()) {
    exit_board().paint(st, *quit, true);
    if (!g.station->rooms.pieces.contains("menu_exit")) g.station->rooms.pieces["menu_exit"] = clone_piece(p);
    Piece &e = g.station->rooms.piece("menu_exit");
    e.parts[0].color = exit_board().face.texture.id;
    const Spot &qsp = st.main[7];
    const float qx = st.x + std::sin(a) * qsp.s + std::cos(a) * qsp.t, qd = st.d + std::cos(a) * qsp.s - std::sin(a) * qsp.t;
    Placed qq = Game::stands(g.place(st.zone, qx, qd), st.yaw + qsp.faces, 2.12f);
    qq.y = st.floor + st.slope * qsp.s + 2.12f;
    qq.r = qq.g = qq.b = m.page == Menu::Main && m.here().id == "quit" ? 1.1f : .92f, qq.pick = 1;
    e.placed = {qq};
  }
}

struct Tex {
  raylib::RenderTexture2D face{};
  std::string shown;
  int w, h;
  Tex(int w_, int h_) : w(w_), h(h_) {}
  bool begin(const std::string &key) {
    if (key == shown) return false;
    shown = key;
    if (!face.id) face = raylib::LoadRenderTexture(w, h);
    if (!board().bold.texture.id) board().bold = Hud::read("LiberationSans-Bold.ttf"), board().plain = Hud::read("LiberationSans-Regular.ttf");
    raylib::BeginTextureMode(face);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    return true;
  }
  void end() {
    raylib::EndTextureMode();
    raylib::GenTextureMipmaps(&face.texture), raylib::SetTextureFilter(face.texture, raylib::TEXTURE_FILTER_TRILINEAR);
  }
};
inline void speckle(int seed, int w, int h, int n = 1600) {
  for (int i = 0; i < n; i++)
    raylib::DrawRectangleV({share(seed * 31 + i * 7) * w, share(seed * 47 + i * 13) * h}, {2 + share(i) * 7, 1.5f}, i % 2 ? raylib::Color{0, 0, 0, 24} : raylib::Color{230, 228, 218, 14});
}
inline void words_at(const std::string &t, float x, float y, float size, raylib::Color c, bool bold = true, float room = 0, int align = 0) {
  raylib::Font &f = bold ? board().bold : board().plain;
  while (room > 0 && size > 12 && raylib::MeasureTextEx(f, t.c_str(), size, 0).x > room) size -= 2;
  if (align) x -= raylib::MeasureTextEx(f, t.c_str(), size, 0).x / (align == 1 ? 2 : 1);
  raylib::DrawTextEx(f, t.c_str(), {x, y}, size, 0, c);
}
inline void wrapped_at(const std::string &t, float x, float y, float size, raylib::Color c, float room, int lines = 3) {
  std::string line;
  int done = 0;
  auto put = [&] { if (!line.empty() && done < lines) words_at(line, x, y + done++ * size * 1.18f, size, c, true, room); line.clear(); };
  for (size_t i = 0; i < t.size();) {
    const size_t j = t.find(' ', i);
    const std::string w = t.substr(i, j == std::string::npos ? j : j - i);
    if (!line.empty() && raylib::MeasureTextEx(board().bold, (line + " " + w).c_str(), size, 0).x > room) put();
    line += (line.empty() ? "" : " ") + w;
    if (j == std::string::npos) break;
    i = j + 1;
  }
  put();
}
// A copy of a piece the station already has, with one part's picture replaced by a live face. A render
// texture is the other way up, which the sheet offset in the shader puts right.
inline void put_piece(Game &g, const Platform &st, const std::string &name, const std::string &from, const std::string &part_name, GLuint tex, const Spot &sp, float up, bool on, float rows = -1, float next = 1) {
  if (!g.station->rooms.pieces.contains(name)) g.station->rooms.pieces[name] = clone_piece(g.station->rooms.piece(from));
  Piece &p = g.station->rooms.piece(name);
  for (auto &q : p.parts)
    if (q.name == part_name) q.color = tex, q.rows = rows, q.next = next;
  const float a = st.yaw * DEG2RAD, x = st.x + std::sin(a) * sp.s + std::cos(a) * sp.t, d = st.d + std::cos(a) * sp.s - std::sin(a) * sp.t;
  Placed q = Game::stands(g.place(st.zone, x, d), st.yaw + sp.faces, up);
  q.y = st.floor + st.slope * sp.s + up, q.r = q.g = q.b = on ? 1.12f : .94f, q.pick = 1;
  p.placed = {q};
}
inline const Choice *find_choice(const std::vector<Choice> &v, const std::string &id) {
  for (const Choice &c : v)
    if (c.id == id) return &c;
  return nullptr;
}

inline void hang_all(Game &g, Menu &m, const Platform &st) {
  if (!g.station || g.station->name == "hall") return;
  static Tex enamel{1024, 256}, notice{1024, 1200}, map{768, 1080}, clock{1024, 208}, screen{1024, 1024}, plaque{1024, 208};
  const std::vector<Choice> &main = state().main, &play = state().play;
  auto on = [&](int i) { return (m.page == Menu::Main || m.page == Menu::PlayPage) && sign_index(m.here().id, m.choices) == i; };
  auto get = [&](const char *id, const char *label) {
    if (const Choice *c = find_choice(play, id)) return *c;
    if (const Choice *c = find_choice(main, id)) return *c;
    return Choice{Choice::None, id, label, "", ""};
  };
  {  // Your trips, chipped enamel on the wall of the rooms
    const Choice ch = get("trips", "Your trips");
    if (enamel.begin(std::string(st.zone) + ch.label)) {
      raylib::ClearBackground({8, 18, 40, 255}), speckle(3, 1024, 256, 250);
      raylib::DrawRectangleLinesEx({12, 12, 1000, 232}, 7, {222, 220, 205, 255});
      raylib::DrawRectangleLinesEx({30, 30, 964, 196}, 2, {180, 178, 162, 255});
      words_at(upper(ch.label), 512, 82, 92, {232, 230, 214, 255}, true, 900, 1);
      for (auto [x, y, r] : {std::tuple{46.f, 238.f, 13.f}, {980.f, 22.f, 10.f}, {150.f, 18.f, 8.f}, {1008.f, 190.f, 12.f}, {24.f, 120.f, 9.f}}) {
        raylib::DrawCircleV({x, y}, r, {30, 28, 26, 255});
        raylib::DrawCircleV({x, y}, r * .68f, {96, 72, 54, 255});
        raylib::DrawCircleV({x - r * .2f, y - r * .15f}, r * .34f, {52, 48, 46, 255});
      }
      enamel.end();
    }
    put_piece(g, st, "menu_enamel", "enamel_sign", "shiny_enamel_sign", enamel.face.texture.id, st.main[5], 0, on(5));
  }
  {  // The notice case: Settings on it, or the sheets of the page you are on, one sheet for each row
    const bool sheets = m.page != Menu::Main && m.page != Menu::PlayPage && m.page != Menu::SeedPage && m.page != Menu::YourTrips;
    const std::vector<Choice> &rows = sheets ? m.choices : state().row;
    const bool show = sheets || (state().lasts > 0 && m.time - state().started < state().lasts && !rows.empty());
    std::string key = show ? std::format("sheets{} {} {}", sheets ? static_cast<int>(m.page) : state().row_page, m.title(), sheets ? m.at : -1) : "settings";
    if (show) for (const Choice &c : rows) key += c.label + "=" + c.value + ";";
    if (notice.begin(key)) {
      raylib::ClearBackground({58, 62, 68, 255}), speckle(5, 1024, 1200, 1200);
      if (!show) {
        raylib::DrawRectangle(70, 90, 884, 1020, {250, 249, 244, 255});
        raylib::DrawRectangle(70, 90, 884, 190, {16, 17, 20, 255});
        words_at("Settings", 120, 135, 96, {244, 244, 240, 255});
        static constexpr const char *NAMES[] = {"Sound", "Look speed", "Camera effects", "Camera bob", "Accessibility", "Back"};
        for (int i = 0; i < 6; i++) { const char *name = NAMES[i];
          const float x = 28 + (i % 3) * 332, y = 86 + (i / 3) * 272;
          raylib::DrawRectangleV({x, y}, {306, 248}, {245, 244, 238, 255});
          words_at(name, x + 24, y + 34, 40, {24, 26, 30, 255}, true, 260);
          for (int k = 0; k < 3; k++) raylib::DrawRectangleV({x + 24, y + 132 + k * 14.f}, {200.f, 3}, {150, 152, 150, 200});
        }
      } else {
        words_at(m.title(), 512, 18, 44, {238, 238, 232, 255}, true, 900, 1);
        for (size_t i = 0; i < rows.size(); i++) {
          const float x = 28 + (i % 3) * 332, y = 86 + (i / 3) * 272;
          if (y > 1150) break;
          const bool back = rows[i].kind == Choice::Back;
          raylib::DrawRectangleV({x + 5, y + 7}, {306, 248}, {0, 0, 0, 90});
          raylib::DrawRectangleV({x, y}, {306, 248}, back ? raylib::Color{190, 10, 18, 255} : sheets && static_cast<int>(i) == m.at ? raylib::Color{255, 255, 252, 255} : raylib::Color{222, 222, 216, 255});
          raylib::DrawCircleV({x + 153, y + 14}, 7, {70, 72, 76, 255});
          if (back) words_at("Back", x + 153, y + 92, 58, {255, 255, 255, 255}, true, 270, 1);
          else {
            wrapped_at(rows[i].label, x + 24, y + 34, 40, {24, 26, 30, 255}, 260, 3);
            if (!rows[i].value.empty()) {
              raylib::DrawRectangleV({x + 24, y + 176}, {258, 54}, {20, 22, 26, 255});
              words_at(rows[i].value, x + 153, y + 186, 38, {244, 244, 240, 255}, true, 240, 1);
            }
            if (!rows[i].station.empty()) words_at(rows[i].station, x + 24, y + 140, 28, {100, 102, 108, 255}, false, 260);
            for (int k = 0; k < 3; k++) raylib::DrawRectangleV({x + 24, y + 132 + k * 14.f}, {180 + share(i * 9 + k) * 70, 3}, {150, 152, 150, 200});
          }
        }
      }
      speckle(6, 1024, 1200, 700), notice.end();
    }
    put_piece(g, st, "menu_notice", "notice_case", "notice", notice.face.texture.id, st.main[6], 0, on(6) || sheets);
  }
  {  // The station, on the wall map in its glass case
    const Choice ch = get("station", "Station");
    if (map.begin(std::string(st.zone) + ch.label + ch.value)) {
      raylib::ClearBackground({226, 223, 208, 255});
      for (int i = 0; i < 20; i++) raylib::DrawRectangle(i * 40, 0, 5, 1080, {250, 249, 242, 200});
      for (int i = 0; i < 28; i++) raylib::DrawRectangle(0, i * 40, 768, 5, {250, 249, 242, 200});
      raylib::DrawRectangle(0, 0, 110, 1080, {172, 196, 204, 255}), raylib::DrawRectangle(650, 0, 118, 1080, {172, 196, 204, 255});
      static constexpr raylib::Color LINES[] = {{0, 130, 55, 255}, {205, 48, 42, 255}, {0, 60, 140, 255}, {220, 170, 20, 255}, {120, 121, 123, 255}, {160, 50, 145, 255}, {230, 110, 30, 255}};
      for (int i = 0; i < 7; i++) {
        float x = 130 + i * 78, y = 1080;
        for (int k = 0; k < 7; k++) {
          const float nx = std::clamp(x + (share(i * 31 + k * 7) - .45f) * 150, 120.f, 650.f), ny = 1080 - (k + 1) * 155.f;
          raylib::DrawLineEx({x, y}, {nx, ny}, 9, LINES[i]);
          raylib::DrawCircleV({nx, ny}, 8, {255, 255, 255, 255}), raylib::DrawCircleLinesV({nx, ny}, 8, {40, 40, 42, 255});
          x = nx, y = ny;
        }
      }
      raylib::DrawRectangle(0, 0, 768, 150, {14, 15, 18, 255});
      words_at(ch.label, 42, 34, 82, {244, 244, 240, 255});
      raylib::DrawRectangle(0, 950, 768, 130, {14, 15, 18, 255});
      words_at(ch.value.empty() ? "Either" : ch.value, 384, 978, 68, {252, 204, 10, 255}, true, 620, 1);
      for (int i = 0; i < 46; i++) raylib::DrawCircleV({120 + share(i * 17) * 530, 180 + share(i * 29 + 3) * 730}, 5, {70, 72, 76, 200});
      const bool times = ch.value.find("Times") != std::string::npos || ch.value.empty();
      for (auto [name, x, y, chosen] : {std::tuple{"14 St-Union Sq", 360.f, 690.f, !times}, {"Times Sq-42 St", 300.f, 360.f, times}}) {
        if (chosen) { raylib::DrawCircleV({x, y}, 34, {252, 204, 10, 255}); raylib::DrawCircleLinesV({x, y}, 34, {20, 20, 22, 255}); }
        raylib::DrawCircleV({x, y}, 11, {255, 255, 255, 255}), raylib::DrawCircleLinesV({x, y}, 11, {20, 20, 22, 255});
        raylib::DrawRectangleV({x + 18, y - 18}, {250, 40}, {255, 255, 252, 230});
        words_at(name, x + 28, y - 12, 30, {18, 19, 22, 255}, true, 240);
      }
      speckle(8, 768, 1080, 400), map.end();
    }
    put_piece(g, st, "menu_map", "map_case", "map", map.face.texture.id, st.main[2], 0, on(2));
  }
  {  // Today on the arrival clock, its own piece and a live screen in it
    const Choice ch = get("today", "Today");
    if (clock.begin(ch.label + ch.station)) {
      raylib::ClearBackground({10, 11, 13, 255}); raylib::DrawRectangleLinesEx({2, 2, 1020, 204}, 5, {150, 156, 164, 255}); raylib::DrawRectangle(36, 18, 952, 5, {238, 238, 232, 255});
      words_at(ch.label, 36, 34, 84, {138, 220, 88, 255});
      words_at(ch.station, 988, 122, 58, {240, 170, 40, 255}, true, 500, 2);
      for (int i = 0; i < 22; i++) raylib::DrawRectangle(0, i * 8, 1024, 3, {0, 0, 0, 90});
      clock.end();
    }
    put_piece(g, st, "menu_clock", "boards", "signs", clock.face.texture.id, st.main[3], 2.12f, on(3), -1.f/16, 1);
  }
  {  // The slim screen: a waiting trip, or the mode
    const Choice ch = find_choice(main, "continue") ? *find_choice(main, "continue") : get("mode", "Mode");
    if (screen.begin(std::string(st.zone) + ch.label + ch.value + g.options.seed.name)) {
      raylib::ClearBackground({8, 10, 14, 255});
      // The kiosk's face is one panel of its sheet, at the right of it
      raylib::DrawRectangle(768, 0, 256, 512, {10, 16, 24, 255});
      raylib::DrawRectangle(768, 0, 256, 92, {0, 57, 140, 255});
      wrapped_at(ch.label, 792, 24, 40, {255, 255, 255, 255}, 210, 2);
      if (m.held && ch.id == "continue") {
        const Trip &t = m.held->trip;
        const std::string where = t.boards >= 0 ? g.floor->trains[static_cast<size_t>(t.boards)].services[static_cast<size_t>(t.want)].letter + " to " + g.floor->trains[static_cast<size_t>(t.boards)].services[static_cast<size_t>(t.want)].toward : g.floor->goals[t.to].label;
        wrapped_at(where, 792, 130, 34, {244, 244, 240, 255}, 210, 3);
        words_at("Seed " + g.options.seed.name, 792, 300, 30, {176, 192, 210, 255}, false, 210);
        words_at(ch.value, 792, 380, 54, {252, 204, 10, 255}, true, 220);
      } else words_at(ch.value, 896, 200, 48, {252, 204, 10, 255}, true, 220, 1);
      screen.end();
    }
    put_piece(g, st, "menu_kiosk", "kiosk", "prop_screens", screen.face.texture.id, st.main[0], 0, on(0));
  }
  {  // The seed, on a hanging board by the columns. Typing writes on the board itself.
    const bool typing = m.page == Menu::SeedPage;
    const Choice ch = get("seed", "Seed");
    if (plaque.begin(typing ? "type" + m.typed : ch.label)) {
      raylib::ClearBackground({10, 11, 13, 255}), speckle(9, 1024, 208, 500); raylib::DrawRectangleLinesEx({2, 2, 1020, 204}, 5, {150, 156, 164, 255}); raylib::DrawRectangle(36, 18, 952, 5, {238, 238, 232, 255});
      if (typing) {
        words_at("Type a seed", 36, 28, 58, {190, 194, 198, 255}, false);
        raylib::DrawRectangle(36, 104, 520, 76, {5, 12, 8, 255});
        words_at(m.typed.empty() ? "--------" : m.typed, 60, 118, 56, {138, 220, 88, 255});
      } else words_at(ch.label, 36, 42, 122, {244, 244, 240, 255});
      plaque.end();
    }
    Spot sp = st.main[4];
    sp.t = st.main[3].t, sp.faces = 180;
    put_piece(g, st, "menu_plaque", "boards", "signs", plaque.face.texture.id, sp, 2.12f, on(4) || typing, -1.f / 16, 1);
  }
}


// People leave the wedge between the camera and its sign free while the menu is open. This only moves
// where they are drawn for this picture: the later pass puts every one of them back before the crowd
// steps again, so a held trip and an ordinary seed never know it happened.
inline std::vector<std::tuple<size_t, float, float, float, float>> &moved_people() { static std::vector<std::tuple<size_t, float, float, float, float>> v; return v; }
inline void clear_wedge(Game &g, const Platform &st, P eye, P gaze) {
  moved_people().clear();
  const float a = st.yaw * DEG2RAD, dx = gaze.s - eye.s, dt = gaze.t - eye.t, L = std::hypot(dx, dt);
  if (L < .5f) return;
  for (size_t i = 0; i < g.crowd.x.size(); i++) {
    const float px = g.crowd.x[i] - st.x, pz = g.crowd.z[i] - st.d;
    const float s = px * std::sin(a) + pz * std::cos(a), t = px * std::cos(a) - pz * std::sin(a);
    const float u = ((s - eye.s) * dx + (t - eye.t) * dt) / (L * L);
    if (u < 0 || u > 1) continue;
    const float side = (s - eye.s - dx * u) * -dt / L + (t - eye.t - dt * u) * dx / L;
    const float want = std::max(2.f, 1.4f + u) * (u < .2f ? 1 : .75f);
    if (std::fabs(side) > want) continue;
    const float push = (want - std::fabs(side) + .3f) * (side < 0 ? -1 : 1);
    const float ns = s - dt / L * push, nt = t + dx / L * push;
    moved_people().push_back({i, g.crowd.x[i], g.crowd.z[i], g.crowd.last_x[i], g.crowd.last_z[i]});
    g.crowd.x[i] = g.crowd.last_x[i] = st.x + std::sin(a) * ns + std::cos(a) * nt;
    g.crowd.z[i] = g.crowd.last_z[i] = st.d + std::cos(a) * ns - std::sin(a) * nt;
  }
}
static const Worn platform_signs{Look{.name = "platform_signs", .title = "Platform signs", .number = 5, .station = true, .station_sound = 1, .stiff = 22, .damp = 9.0f,
  .camera = [](Game &g, Menu &m, View &v, Zones &seen) {
      g.film.shutter = 0;  // no motion blur while the menu camera travels
    const Platform &st = platform_of(g);
    const auto at = g.place(st.zone, st.x, st.d);
    seen = at.zone < g.floor->sees.size() ? g.floor->sees[at.zone] : Zones{};
    const Pose p = camera_pose(st, m);
    hang_play(g, m, st), hang_all(g, m, st), clear_wedge(g, st, p.at, p.gaze);
    // The sway of somebody standing there, which dies away while you are travelling.
    const float still = std::clamp(1 - std::fabs(m.page == Menu::Main ? m.ring_vel : m.vel) * 1.4f, 0.f, 1.f);
    v.cam.position = st.world(p.at + P{0, 0, std::sin(m.time * .5f) * .012f * still});
    v.cam.target = st.world(p.gaze + P{std::sin(m.time * .21f) * .05f * still, std::cos(m.time * .17f) * .04f * still, std::sin(m.time * .29f) * .02f * still});
    v.cam.up = {0, 1, 0}, v.cam.fovy = 71;
    v.aim();
  },
  .draw = [](Game &g, Menu &m, Canvas &c) {
    const Platform &st = platform_of(g);
    const P eye = state().was.at;
    std::vector<std::pair<float, Menu::Hit>> hits;
    struct Item { float away, see; int what, i; };  // 0 a main sign, 1 a case, 2 the seed plates
    std::vector<Item> items;
    const std::vector<Choice> &main = state().main.empty() ? m.choices : state().main;
    for (size_t k = 0; k < main.size(); k++) {
      const int i = sign_index(main[k].id, main);
      if (m.page == Menu::SeedPage && i == 4) continue;
      float see;
      if (visible(st, eye, st.main[i], see)) items.push_back({flat(eye, {st.main[i].s, st.main[i].t, 0}), see, 0, static_cast<int>(k)});
    }
    const bool row_page = m.page != Menu::Main && m.page != Menu::SeedPage;
    const bool travelling = state().lasts > 0 && m.time - state().started < state().lasts;
    const std::vector<Choice> &row = row_page ? m.choices : state().row;
    const int cases = row_page || travelling ? static_cast<int>(row.size()) : 0;
    for (int i = 0; i < cases; i++) {
      const Spot sp{Case, st.row_s + row_step_of(st, row.size()) * i, st.row_t, st.row_faces, 0, 0};
      float see;
      if (visible(st, eye, sp, see)) items.push_back({flat(eye, {sp.s, sp.t, 0}), see, 1, i});
    }
    if (m.page == Menu::SeedPage) items.push_back({flat(eye, {st.main[4].s, st.main[4].t, 0}), 1, 2, 0});
    std::ranges::sort(items, std::greater{}, &Item::away);  // far ones first, the way the platform stacks them
    for (const Item &it : items) {
      if (it.what == 0) {
        const int i = sign_index(main[static_cast<size_t>(it.i)].id, main);
        if (m.page == Menu::Main || m.page == Menu::PlayPage) { Face f(c, st, st.main[i]); if (f.here()) add_hit(f, it.i, hits, it.away); }
      }
    }
    std::ranges::sort(hits, {}, &std::pair<float, Menu::Hit>::first);  // the mouse gets the nearest sign first
    for (auto &[away, h] : hits) c.hit(h.at, h.x, h.y, h.w, h.h);

    // Almost no writing over the picture: the signs are the menu. What stands either way, and the keys,
    // in small type along the foot of it.
    const int n = static_cast<int>(m.choices.size());
    auto name = [&](int i) { return i < 0 || i >= n ? std::string{} : m.page == Menu::Main || m.page == Menu::SeedPage ? m.choices[static_cast<size_t>(i)].label : std::format("{} of {}", i + 1, n); };
    const int before = m.page == Menu::Main ? (m.at - 1 + n) % n : m.at - 1, after = m.page == Menu::Main ? (m.at + 1) % n : m.at + 1;
    c.shade(0, c.h - 96, c.w, 96, {0, 0, 0, 0}, {0, 0, 0, 150});
    if (!name(before).empty()) c.text("<  " + name(before), 52, c.h - 48, 32, {255, 255, 255, 255}, false);
    if (!name(after).empty()) c.text(name(after) + "  >", c.w - 52, c.h - 48, 32, {255, 255, 255, 255}, false, 0, 2);
    const char *hint = m.page == Menu::SeedPage ? "Enter starts it      Esc goes back"
                       : m.page == Menu::Main ? "Subway Speedrun"
                       : m.here().turns() ? "Up and down walk the row      Left and right change it"
                                          : "Up and down walk the row      Enter picks";
    c.text(m.page == Menu::Main ? std::format("{}  -  {}", hint, g.floor->trains.empty() ? m.title() : g.floor->trains[0].stop) : std::format("{}      Esc goes back", m.page == Menu::SeedPage ? std::string(hint).substr(0, 15) : hint), c.w / 2, c.h - 46, 28, {240, 240, 238, 240}, false, 2, 1);
    c.vignette(52, 200);
  },
  .sound = [](Game &g, Menu &m, Sounds &s, float) {
    if (!m.open && g.station && g.station->rooms.pieces.contains("boards") && g.station->name != "hall") for (const char *n : {"boards", "menu_exit", "menu_enamel", "menu_notice", "menu_map", "menu_clock", "menu_kiosk", "menu_plaque"}) if (g.station->rooms.pieces.contains(n)) g.station->rooms.piece(n).placed.clear();
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("menu_move", .5f);
      else if (n.kind == Noise::Pick) s.once("menu_pick", .42f);
      else if (n.kind == Noise::Start) s.once("menu_start", .85f);
      else if (n.kind == Noise::Back) s.once("menu_back", .65f);
      else if (n.kind == Noise::Denied) s.once("menu_denied", .5f);
      else if (n.kind == Noise::Turn) s.once("menu_move", .7f);
      else s.once("menu_move", .3f);
  }}};

}  // namespace platform_signs_look

static Idea platform_signs_shutter{{
    .name = "platform_signs_shutter", .about = "No motion blur while the platform signs menu is open",
    .things = [](Game &g, const View &, const Zones &) { if (g.menu.open && g.menu.look().name == "platform_signs") g.film.shutter = 0;
      for (auto [i, x, z, lx, lz] : platform_signs_look::moved_people()) g.crowd.x[i] = x, g.crowd.z[i] = z, g.crowd.last_x[i] = lx, g.crowd.last_z[i] = lz;
      platform_signs_look::moved_people().clear(); },
}};

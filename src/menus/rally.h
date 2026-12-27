#pragma once
// Nothing but a track made of words. The choices lie along it in big heavy letters, the ties under it are the
// names of stations and the things a station is made of, and a little white train drives along to whatever you
// pick while the camera follows it round the curve.
namespace rally_look {
using namespace menu;

struct P { float x, y, z; };
static P plus(P a, P b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static P times(P a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static P minus(P a, P b) { return plus(a, times(b, -1)); }
static float dot(P a, P b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static P cross(P a, P b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static P unit(P a) { const float n = std::max(1e-6f, std::sqrt(dot(a, a))); return times(a, 1 / n); }

// The track, and the side track the other pages run on. z comes toward you.
static const std::vector<P> &track(bool side) {
  static const std::vector<P> main{{-21,0,7},{-16,0,12},{-7,0,13},{1,0,10},{7,0,5},{7,0,-1},{1,0,-4},{-6,0,-4},{-12,0,-7},{-11,0,-13},{-3,0,-16},{6,0,-15},{14,0,-12},{20,0,-7}};
  static const std::vector<P> other{{-23,0,10},{-14,0,7},{-6,0,10},{2,0,8},{8,0,2},{5,0,-4},{-2,0,-6},{-9,0,-5},{-13,0,-10},{-7,0,-15},{2,0,-16},{11,0,-14},{18,0,-10},{23,0,-6}};
  return side ? other : main;
}
static P curve(bool side, float t, float morph) {
  auto one = [&](const std::vector<P> &p) {
    const float all = std::clamp(t, 0.f, 1.f) * static_cast<float>(p.size() - 1);
    const size_t i = std::min(static_cast<size_t>(all), p.size() - 2);
    const float u = all - static_cast<float>(i);
    auto at = [&](long k) { return p[static_cast<size_t>(std::clamp(k, 0L, static_cast<long>(p.size()) - 1))]; };
    const P a = at(static_cast<long>(i) - 1), b = at(static_cast<long>(i)), c = at(static_cast<long>(i) + 1), d = at(static_cast<long>(i) + 2);
    return times(plus(plus(times(b, 2), times(minus(c, a), u)), plus(times(plus(plus(times(a, 2), times(b, -5)), plus(times(c, 4), times(d, -1))), u * u), times(plus(plus(times(a, -1), times(b, 3)), plus(times(c, -3), d)), u * u * u))), .5f);
  };
  return plus(times(one(track(!side)), 1 - morph), times(one(track(side)), morph));
}

struct Eye {
  P at, right, up, forward;
  float f;
  float w, h;
  Dot put(P p, float *far = nullptr) const {
    const P d = minus(p, at);
    const float z = std::max(.5f, dot(d, forward));
    if (far) *far = z;
    return {w / 2 + dot(d, right) / z * f, h / 2 - dot(d, up) / z * f};
  }
};

static const Worn rally{Look{.name = "rally", .title = "A track made of words", .number = 1, .station_sound = 0, .stiff = 58, .damp = 12.5f,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink paper{232, 231, 226, 255}, ink{24, 31, 40, 255}, faded{133, 142, 150, 255}, pale{178, 184, 188, 255}, red{204, 52, 38, 255};
    const bool side = m.page != Menu::Main;
    const float morph = ease_in_out(m.since_page() / .85f);
    const int n = static_cast<int>(m.choices.size());
    // On the main track the stations stand still and the train goes to them. A side track carries as many
    // settings as there ever are, so it runs under the train instead.
    auto station = [&](float i) { return side ? .30f + (i - m.pos) * .108f : n <= 1 ? .5f : .055f + i / static_cast<float>(n - 1) * .89f; };
    const float train_t = side ? .30f : .055f + std::clamp(m.ring, 0.f, static_cast<float>(std::max(1, n - 1))) / static_cast<float>(std::max(1, n - 1)) * .89f;
    // Going round the end of the main page, the train comes back along the track rather than teleporting.
    const P focus = curve(side, train_t, morph);
    const float breathe = std::sin(m.time * .16f) * .7f;
    const float going = std::clamp(std::fabs(side ? m.vel : m.ring_vel), 0.f, 1.4f);
    const P eye_at{focus.x * (.22f + going * .13f) + breathe, 21 - morph * 2 - going * 4.5f + std::sin(m.time * .11f) * .5f, 27 - going * 3 + focus.z * .18f};
    const P look{focus.x * (.32f + going * .16f), 0, -1.5f + focus.z * (.34f + going * .1f)};
    Eye eye;
    eye.at = eye_at, eye.forward = unit(minus(look, eye_at)), eye.right = unit(cross(eye.forward, {0, 1, 0})), eye.up = cross(eye.right, eye.forward);
    eye.f = 1360, eye.w = c.w, eye.h = 800;

    c.rect(0, 0, c.w, c.h, paper);
    c.layer("rally_paper", [&] {
      for (int i = 0; i < 5200; i++) c.rect(share(i) * c.w, share(i + 9000) * c.h, 1.6f, 1.6f, share(i + 3) > .5f ? Ink{90, 100, 110, 16} : Ink{255, 255, 255, 22});
    });
    auto along = [&](float t) {
      const P p = curve(side, t, morph), q = curve(side, t + .004f, morph);
      P tan = unit(minus(q, p));
      return std::pair{p, tan};
    };
    auto place = [&](float t, float lateral, float up = 0) {
      const auto [p, tan] = along(t);
      return P{p.x - tan.z * lateral, p.y + up, p.z + tan.x * lateral};
    };
    auto word = [&](const std::string &s, float t, float lateral, float tall, Ink colour, bool bold = true, float tracking = 0) {
      const auto [p, tan] = along(t);
      const float wide = c.capitals(s, bold, tracking) * tall;
      // A word always reads from left to right for the one who is looking, on either side of the bend.
      const Dot screen_from = eye.put(p), screen_to = eye.put({p.x + tan.x, 0, p.z + tan.z});
      const float dir = screen_to.x < screen_from.x ? -1.f : 1.f;
      // The word lies straight along the tangent rather than bending with the track, because on a tight bend
      // letters that follow the rails fold over each other.
      c.warp(s, colour, bold, [&](float a, float up) {
        const float along_ = dir * (a * tall - wide / 2), across = lateral - dir * (up - .36f) * tall;
        return eye.put({p.x + tan.x * along_ - tan.z * across, .02f, p.z + tan.z * along_ + tan.x * across});
      }, tracking, 4);
    };

    // Everything on the ground, far things first.
    struct Thing { float t, far; int kind, i; };
    std::vector<Thing> things;
    static constexpr const char *TIES[] = {"union square", "broadway", "lexington", "canarsie", "14 street", "platform", "turnstile", "mosaic", "the 7:05", "third rail", "signal", "tunnel", "mezzanine", "downtown", "uptown", "express", "local", "staircase", "yellow line", "steel", "tile", "the doors", "a good walk", "seed", "best time"};
    for (int i = 0; i <= 150; i++) { float far; eye.put(curve(side, static_cast<float>(i) / 150, morph), &far); things.push_back({static_cast<float>(i) / 150, far, 0, i}); }
    for (int i = 0; i < n; i++) { float far; eye.put(curve(side, std::clamp(station(static_cast<float>(i)), -.1f, 1.1f), morph), &far); things.push_back({station(static_cast<float>(i)), far - .4f, 1, i}); }
    std::ranges::sort(things, std::greater{}, &Thing::far);
    // The shadow of the whole track first, soft and one colour, so it lies on the paper.
    for (int i = 0; i < 160; i++) {
      const float a = static_cast<float>(i) / 160, b = static_cast<float>(i + 1) / 160;
      c.quad({{eye.put(place(a, -1.05f)), eye.put(place(b, -1.05f)), eye.put(place(b, 1.25f)), eye.put(place(a, 1.25f))}}, Ink{80, 92, 104, 26});
    }
    for (const Thing &th : things) {
      const float fog = std::clamp((th.far - 34) / 42, 0.f, .62f);
      if (th.kind == 0) {
        if (th.i % 2 == 0) {
          // A tie is a word lying across the track.
          const std::string s = TIES[th.i % 24];
          const float tall = .34f, wide = c.capitals(s, true, .02f) * tall;
          c.warp(s, mix(Ink{116, 128, 140, 255}, paper, fog), true, [&](float a, float up) {
            return eye.put(place(th.t + (up - .36f) * tall / 78, a * tall - wide / 2, .01f));
          }, .02f, 2);
        }
        if (th.i < 150)
          for (float rail : {-.62f, .62f})
            c.quad({{eye.put(place(th.t, rail - .055f, .05f)), eye.put(place(th.t + 1.f / 150, rail - .055f, .05f)), eye.put(place(th.t + 1.f / 150, rail + .055f, .05f)), eye.put(place(th.t, rail + .055f, .05f))}},
                   mix(Ink{44, 54, 66, 255}, paper, fog * .8f));
      } else {
        const Choice &ch = m.choices[static_cast<size_t>(th.i)];
        if (th.t < -.04f || th.t > 1.04f) continue;
        const bool on = th.i == m.at;
        const float near = clamp01(1 - std::fabs((side ? m.pos : m.ring) - static_cast<float>(th.i)));
        std::string label = lower(ch.label);
        if (ch.kind == Choice::BestRow) label = lower(ch.seed);
        const float tall = std::min((side ? 1.45f : 1.95f) * (1 + near * .16f), (side ? 7.4f : 11.5f) / std::max(1.f, c.capitals(label)));
        // The letters throw a shadow on the paper before they are read.
        const auto [p, tan] = along(th.t);
        const float side_of = tan.x > 0 ? 1.f : 1.f;
        word(label, th.t, 2.05f * side_of + .10f, tall, Ink{70, 82, 96, 70});
        word(label, th.t, 2.05f * side_of, tall, mix(on ? red : ink, paper, on ? fog * .25f : fog * .75f + (side ? clamp01(std::fabs(m.pos - static_cast<float>(th.i)) - 2.4f) * .3f : 0.f)));
        // A platform edge and a dot for the station.
        c.quad({{eye.put(place(th.t - .012f, .92f, .06f)), eye.put(place(th.t + .012f, .92f, .06f)), eye.put(place(th.t + .012f, 1.22f, .06f)), eye.put(place(th.t - .012f, 1.22f, .06f))}}, on ? red : mix(faded, paper, fog));
        const Dot at = eye.put(place(th.t, 2.05f, .1f));
        c.hit(th.i, at.x - 190, at.y - 62, 380, 124);
      }
    }

    // The train: three white cars that bend round the curve one after another, leaning as it goes.
    const float speed = side ? m.vel : m.ring_vel;
    for (int car = 2; car >= 0; car--) {
      const float t = train_t - static_cast<float>(car) * .030f - (side ? 0.f : 0.f);
      const auto [p, tan] = along(std::clamp(t, .002f, .998f));
      const float lean = std::clamp(speed * .05f, -.12f, .12f) * (curve(side, t + .02f, morph).x - curve(side, t - .02f, morph).x > 0 ? 1.f : -1.f);
      auto corner = [&](float along_, float across, float up) {
        const P q = place(std::clamp(t + along_ / 82, 0.f, 1.f), across + up * lean, up);
        return eye.put(q);
      };
      // Shadow, then the sides, the roof and the end nearest you.
      c.quad({{corner(-1.25f, -.62f, .03f), corner(1.35f, -.62f, .03f), corner(1.55f, .95f, .03f), corner(-1.05f, .95f, .03f)}}, Ink{55, 68, 82, 92});
      const Ink body{250, 250, 248, 255}, shade_{196, 202, 208, 255}, glass{28, 38, 50, 255};
      float far_a, far_b;
      eye.put(place(t, .52f), &far_a), eye.put(place(t, -.52f), &far_b);
      const float near = far_a < far_b ? .52f : -.52f;
      (void)shade_;
      c.quad({{corner(-1.18f, -.52f, 1.02f), corner(1.18f, -.52f, 1.02f), corner(1.18f, .52f, 1.02f), corner(-1.18f, .52f, 1.02f)}}, Ink{232, 234, 236, 255});
      for (float a : {-.75f, .15f}) c.quad({{corner(a, -.30f, 1.04f), corner(a + .58f, -.30f, 1.04f), corner(a + .58f, .30f, 1.04f), corner(a, .30f, 1.04f)}}, Ink{205, 211, 217, 255});
      c.quad({{corner(1.18f, -.52f, .18f), corner(1.18f, .52f, .18f), corner(1.18f, .52f, 1.02f), corner(1.18f, -.52f, 1.02f)}}, Ink{222, 226, 230, 255});
      c.quad({{corner(-1.18f, near, .18f), corner(1.18f, near, .18f), corner(1.18f, near, 1.02f), corner(-1.18f, near, 1.02f)}}, body);
      for (float face : {near * 1.03f}) {
        c.quad({{corner(-1.18f, face, .34f), corner(1.18f, face, .34f), corner(1.18f, face, .46f), corner(-1.18f, face, .46f)}}, red);
        for (int i = 0; i < 5; i++) {
          const float a = -.92f + static_cast<float>(i) * .46f;
          c.quad({{corner(a, face, .58f), corner(a + .30f, face, .58f), corner(a + .30f, face, .90f), corner(a, face, .90f)}}, glass);
        }
      }
      if (car == 0) {
        c.quad({{corner(1.19f, -.36f, .58f), corner(1.19f, .36f, .58f), corner(1.19f, .36f, .92f), corner(1.19f, -.36f, .92f)}}, glass);
        for (float a : {-.34f, .34f}) c.circle(corner(1.20f, a, .30f), 7, Ink{255, 224, 150, 255});
        c.circle(corner(1.20f, 0, .78f), 6, red);
      }
      (void)p; (void)tan;
    }

    // The name of the game small at the top, and the train it is all about.
    c.text("subway speedrun", 76, 58, 42, ink, true, -1);
    c.text(side ? lower(Menu::page_name(m.page)) : "main menu", 78, 112, 27, faded, false, 2.5f);
    c.text("7:05", c.w - 76, 48, 58, ink, true, -1, 2);
    c.text("the next train", c.w - 78, 118, 24, faded, false, 2.5f, 2);

    // Along the bottom the choices go past in one long line, the way a train goes past a platform.
    const float base = 918;
    c.rect(0, base - 34, c.w, 2, pale);
    if (!side) {
      std::vector<float> widths;
      float all = 0;
      for (const Choice &ch : m.choices) widths.push_back(c.wide(lower(ch.label), 104, true, -2) + 96), all += widths.back();
      auto at_ring = [&](float r) {
        const float whole = std::floor(r / static_cast<float>(n));
        float x = whole * all;
        const float in = r - whole * static_cast<float>(n);
        for (int i = 0; i < static_cast<int>(in); i++) x += widths[static_cast<size_t>(i)];
        return x + (in - std::floor(in)) * widths[static_cast<size_t>(std::clamp(static_cast<int>(in), 0, n - 1))];
      };
      const float shift = 300 - at_ring(m.ring);
      for (int k = -n; k < 2 * n; k++) {
        const int i = ((k % n) + n) % n;
        const float x = shift + at_ring(static_cast<float>(k));
        if (x > c.w + 60 || x + widths[static_cast<size_t>(i)] < -60) continue;
        const bool on = i == m.at && std::fabs(static_cast<float>(k) - m.ring) < n / 2.f + .5f;
        c.text(lower(m.choices[static_cast<size_t>(i)].label), x, base - 8, 104, on ? red : pale, true, -2);
        c.rect(x + widths[static_cast<size_t>(i)] - 50, base + 2, 3, 88, pale);
        if (x > 0 && x < c.w) c.hit(i, x - 10, base - 20, widths[static_cast<size_t>(i)] - 70, 140);
      }
      c.text(m.here().detail + (m.here().value.empty() ? "" : "   " + m.here().value), 300, 1036, 29, faded, false);
    } else if (m.page == Menu::SeedPage) {
      c.text(m.typed.empty() ? "type a seed" : m.typed, 300, base - 18, 118, m.typed.empty() ? pale : ink, true, 2);
      if (!m.typed.empty()) c.rect(312 + c.wide(m.typed, 118, true, 2), base + 2, 7, 86, alpha(red, .3f + .7f * std::fabs(std::sin(m.time * 2.4f))));
      c.text("enter starts it      esc goes back", 300, 1036, 28, faded, false);
    } else {
      const Choice &ch = m.here();
      c.text(lower(ch.kind == Choice::BestRow ? ch.seed : ch.label), 300, base - 8, 96, ink, true, -2);
      const std::string shown = ch.kind == Choice::BestRow ? ch.value + "   " + lower(ch.medal) : lower(ch.value);
      if (!shown.empty()) c.text(shown, c.w - 120, base + 2, c.fits(shown, 72, 760), red, true, -1, 2);
      c.text(ch.detail.empty() ? (m.page == Menu::Best ? "enter plays that seed again      esc goes back" : "esc goes back") : ch.detail, 300, 1036, 29, faded, false);
    }
    c.vignette(38, 260);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("rally_rail", .75f, .94f + .04f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick) s.once("rally_pick", .9f);
      else if (n.kind == Noise::Back) s.once("rally_rail", .7f, .8f);
      else if (n.kind == Noise::Denied) s.once("menu_denied", .45f);
      else s.once("menu_move", .5f, 1.25f);
    // The train rolling, as loud as it is going fast.
    const float going = std::min(1.f, std::fabs(m.page == Menu::Main ? m.ring_vel : m.vel) * .8f);
    if (m.open) s.loop("rally_rolling", going * .5f, .5f, .8f + going * .45f);
  }}};

}  // namespace rally_look

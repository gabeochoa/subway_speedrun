#pragma once
// What you get at the end: a HurryCard, with your time on it where a fare card has its name.
#include "splits.h"

class Card {
  using Dot = raylib::Vector2;
  using Ink = raylib::Color;
  static constexpr Ink BASE{232, 156, 18, 255}, PALE{255, 231, 180, 255}, STRIPE{31, 29, 30, 255}, FOOT{206, 134, 14, 255};
  raylib::RenderTexture2D sheet{};
  float k = 1;  // dots to a unit

  // Letters that start tall and get smaller while they climb. a is how far along the words, up is how high, both in capitals.
  struct Sweep {
    float x, y, across, ends, slope, lean = .10f, n = 1;
    float shrink() const { return -std::log(ends) / n; }
    float tall(float a = 0) const { return across * shrink() / (1 - ends) * std::exp(-shrink() * a); }
    Dot at(float a, float up) const {
      const float px = x + (tall() - tall(a)) / shrink();
      return {px + up * tall(a) * lean, y - slope * (px - x) - up * tall(a)};
    }
    Dot shadow(float a, float up) const {  // what they throw on the ground in front of them
      const Dot foot = at(a, 0);
      return {foot.x + up * tall(a) * .95f, foot.y + up * tall(a) * .42f};
    }
  };

  static float capitals(const raylib::Font &f, const std::string &s) {
    float n = 0;
    for (char c : s) n += static_cast<float>(f.glyphs[raylib::GetGlyphIndex(f, c)].advanceX);
    return n / f.recs[raylib::GetGlyphIndex(f, 'H')].height;
  }
  template <class Put> void letters(const raylib::Font &f, const std::string &s, Ink c, Put put) const {
    const int h = raylib::GetGlyphIndex(f, 'H');
    const float tall = f.recs[h].height, base = static_cast<float>(f.glyphs[h].offsetY) + tall, pad = static_cast<float>(f.glyphPadding), tw = static_cast<float>(f.texture.width), th = static_cast<float>(f.texture.height);
    float x = 0;
    raylib::rlSetTexture(f.texture.id), raylib::rlBegin(RL_QUADS), raylib::rlColor4ub(c.r, c.g, c.b, c.a);
    for (char ch : s) {
      const int g = raylib::GetGlyphIndex(f, ch);
      const raylib::Rectangle r = f.recs[g];
      const float l = x + static_cast<float>(f.glyphs[g].offsetX) - pad, top = static_cast<float>(f.glyphs[g].offsetY) - pad, gw = r.width + 2 * pad, gh = r.height + 2 * pad;
      for (int i = 0; i < 4; i++)
        for (auto [a, b] : {std::pair{0, 0}, {0, 1}, {1, 1}, {1, 0}}) {
          const float s_ = static_cast<float>(i + a) / 4, t = static_cast<float>(b);
          const Dot p = put((l + gw * s_) / tall, (base - top - gh * t) / tall);
          raylib::rlTexCoord2f((r.x - pad + gw * s_) / tw, (r.y - pad + gh * t) / th), raylib::rlVertex2f(p.x * k, p.y * k);
        }
      x += static_cast<float>(f.glyphs[g].advanceX);
    }
    raylib::rlEnd(), raylib::rlSetTexture(0);
  }
  Sweep sweep(const raylib::Font &f, const std::string &s, Sweep q, Ink c, bool shadow = false) const {
    q.n = capitals(f, s);
    if (shadow) letters(f, s, {255, 246, 222, 140}, [&](float a, float up) { return q.shadow(a, up); });
    letters(f, s, c, [&](float a, float up) { return q.at(a, up); });
    return q;
  }

  // Any shape without dents in it, one color at each corner.
  template <class Color> void shape(const std::vector<Dot> &p, Color color) const {
    raylib::rlBegin(RL_TRIANGLES);
    for (size_t i = 1; i + 1 < p.size(); i++)
      for (const Dot &q : {p[0], p[i], p[i + 1]}) {
        const Ink c = color(q);
        raylib::rlColor4ub(c.r, c.g, c.b, c.a), raylib::rlVertex2f(q.x * k, q.y * k);
      }
    raylib::rlEnd();
  }
  void shape(const std::vector<Dot> &p, Ink c) const { shape(p, [c](Dot) { return c; }); }
  void disc(Dot at, float r, Ink c) const {
    std::vector<Dot> p;
    for (int i = 0; i < 64; i++) p.push_back({at.x + std::cos(static_cast<float>(i) * PI_F / 32) * r, at.y + std::sin(static_cast<float>(i) * PI_F / 32) * r});
    shape(p, c);
  }
  static void corner(std::vector<Dot> &p, float x, float y, float from) {
    for (int i = 0; i <= 10; i++) p.push_back({x + std::cos(from + static_cast<float>(i) * PI_F / 20) * ROUND, y + std::sin(from + static_cast<float>(i) * PI_F / 20) * ROUND});
  }

  // The mark: an H in a hurry. The bar across it is an arrow on its way out.
  void mark(Dot at, float r) const {
    static constexpr Ink NAVY{0, 86, 164, 255};
    auto put = [&](std::vector<Dot> p) {
      for (Dot &q : p) q = {at.x + (q.x - q.y * .16f) * r, at.y + q.y * r};
      return p;
    };
    auto arrow = [&](float grow, Ink c) {
      const float t = .10f + grow, tip = .80f + grow * 1.4f, back = .36f - grow * .5f, wing = .32f + grow * 1.5f;
      shape(put({{-.30f, -t}, {back + .02f, -t}, {back + .02f, t}, {-.30f, t}}), c), shape(put({{back, -wing}, {tip, 0}, {back, wing}}), c);
    };
    disc(at, r, NAVY);
    for (float x : {-.56f, .06f}) shape(put({{x, -.54f}, {x + .27f, -.54f}, {x + .27f, .54f}, {x, .54f}}), {255, 255, 255, 255});
    arrow(.09f, NAVY), arrow(0, {255, 255, 255, 255});
  }

public:
  static constexpr float W = 900, H = 567, ROUND = 26, CUT = 89, TOP = 389, END = 520;  // the cut corner, and where the stripe is
  struct Words {
    std::string big;            // your time, or what went wrong
    std::string kind;           // the medal
    Ink medal{0, 0, 0, 0};      // its color, if there is one
    bool good = true;
  };

  // print writes on the stripe and along the bottom, with 1 unit this many dots.
  template <class Print> const raylib::Texture2D &draw(const raylib::Font &bold, const Words &say, float dots, Print print) {
    k = dots;
    if (const int w = static_cast<int>(W * k), h = static_cast<int>(H * k); sheet.texture.width != w || sheet.texture.height != h) {
      if (sheet.id) raylib::UnloadRenderTexture(sheet);
      sheet = raylib::LoadRenderTexture(w, h);
      raylib::SetTextureWrap(sheet.texture, raylib::TEXTURE_WRAP_CLAMP);
    }
    raylib::BeginTextureMode(sheet);
    raylib::ClearBackground({BASE.r, BASE.g, BASE.b, 0});
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    std::vector<Dot> edge{{W - CUT, 0}, {W, CUT}};
    corner(edge, W - ROUND, H - ROUND, 0), corner(edge, ROUND, H - ROUND, PI_F / 2), corner(edge, ROUND, ROUND, PI_F);
    shape(edge, [](Dot p) {
      const float t = (p.x / W + 1 - p.y / H) / 2;
      auto mix = [t](unsigned char a, unsigned char b) { return static_cast<unsigned char>(static_cast<float>(a) + static_cast<float>(b - a) * t); };
      return Ink{mix(BASE.r, PALE.r), mix(BASE.g, PALE.g), mix(BASE.b, PALE.b), 255};
    });
    static constexpr Ink NAVY{0, 88, 168, 255}, WRONG{200, 34, 26, 255};
    sweep(bold, say.big, {100, 372, 744, .64f, .213f}, say.good ? NAVY : WRONG, true);
    mark({84, 82}, 54);
    sweep(bold, "HurryCard", {156, 112, 262, .84f, .10f}, NAVY);
    if (!say.kind.empty()) {
      Sweep q{0, 0, 1, .95f, .213f};
      q.n = capitals(bold, say.kind), q.across = std::min(380.f, 38 * q.n), q.x = 846 - q.across, q.y = 296 + q.slope * q.across;
      if (say.medal.a) {
        const Dot at{q.x - 38, q.y + q.slope * 38 - 17};
        disc(at, 25, {static_cast<unsigned char>(say.medal.r * .62f), static_cast<unsigned char>(say.medal.g * .62f), static_cast<unsigned char>(say.medal.b * .62f), 255}), disc(at, 21, say.medal), disc(at, 13, {255, 255, 255, 70});
      }
      sweep(bold, say.kind, q, NAVY);
    }
    shape({{0, TOP}, {W, TOP}, {W, END}, {0, END}}, STRIPE);
    std::vector<Dot> foot{{0, END}, {W, END}};
    corner(foot, W - ROUND, H - ROUND, 0), corner(foot, ROUND, H - ROUND, PI_F / 2);
    shape(foot, FOOT);
    const float y = (END + H) / 2;
    for (float x : {34.f, 82.f, 130.f}) shape({{x, y}, {x + 33, y - 14}, {x + 25, y}}, {255, 255, 255, 255}), shape({{x, y}, {x + 25, y}, {x + 33, y + 14}}, {255, 255, 255, 255});
    shape({{150, y - 4}, {184, y - 4}, {184, y + 4}, {150, y + 4}}, {255, 255, 255, 255});
    print();
    raylib::rlDrawRenderBatchActive();
    glDisable(GL_BLEND), disc({56, 350}, 14, {BASE.r, BASE.g, BASE.b, 0}), raylib::rlDrawRenderBatchActive();  // a real hole
    raylib::EndTextureMode();
    raylib::GenTextureMipmaps(&sheet.texture), raylib::SetTextureFilter(sheet.texture, raylib::TEXTURE_FILTER_TRILINEAR);
    return sheet.texture;
  }
};

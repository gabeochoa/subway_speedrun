#pragma once
// What is written on the screen: the sign that tells you where to be, the clock, and the ticket at the end.
#include "trip.h"

class Hud {
  raylib::Font bold, plain;
  float u = 1;  // one dot at 1080 high

  static raylib::Font read(const char *name) {
    raylib::Font f = raylib::LoadFontEx((std::string("resources/fonts/") + name).c_str(), 160, nullptr, 0);
    raylib::GenTextureMipmaps(&f.texture);
    raylib::SetTextureFilter(f.texture, raylib::TEXTURE_FILTER_TRILINEAR);
    return f;
  }
  static raylib::Color paint(const std::string &hex) {
    unsigned v = static_cast<unsigned>(std::stoul(hex.substr(1), nullptr, 16));
    return {static_cast<unsigned char>(v >> 16), static_cast<unsigned char>(v >> 8), static_cast<unsigned char>(v), 255};
  }
  static std::string timer(float t) { return std::format("{}:{:04.1f}", static_cast<int>(t) / 60, std::fmod(std::floor(t * 10) / 10, 60.f)); }
  static std::string left(float t) { return std::format("{}:{:02}", static_cast<int>(std::ceil(t)) / 60, static_cast<int>(std::ceil(t)) % 60); }

  float wide(const raylib::Font &f, const std::string &s, float size) const { return raylib::MeasureTextEx(f, s.c_str(), size * u, 0).x / u; }
  void write(const raylib::Font &f, const std::string &s, float x, float y, float size, raylib::Color c) const { raylib::DrawTextEx(f, s.c_str(), {x * u, y * u}, size * u, 0, c); }
  void box(float x, float y, float w, float h, raylib::Color c) const { raylib::DrawRectangleV({x * u, y * u}, {w * u, h * u}, c); }

  // The letter in its ring. The shape and the letter say which train it is, even without the color.
  void bullet(const Service &s, float x, float y, float r) const {
    raylib::Color c = paint(s.color);
    if (s.ring == "diamond") raylib::DrawPoly({x * u, y * u}, 4, r * 1.24f * u, 0, c);
    else if (s.ring == "square") raylib::DrawRectangleRounded({(x - r) * u, (y - r) * u, 2 * r * u, 2 * r * u}, .16f, 6, c);
    else raylib::DrawCircleV({x * u, y * u}, r * u, c);
    if (s.ring == "ring") raylib::DrawRing({x * u, y * u}, r * .80f * u, r * .89f * u, 0, 360, 48, CHALK);
    float size = r * 1.5f;
    write(bold, s.letter, x - wide(bold, s.letter, size) / 2, y - size * .5f, size, CHALK);
  }

  static constexpr raylib::Color CHALK{255, 255, 255, 255}, SOFT{206, 206, 202, 255}, BOARD{13, 13, 14, 236}, INK{34, 32, 30, 255}, FADED{120, 112, 100, 255}, PAPER{243, 236, 218, 250}, ALERT{226, 62, 48, 255};

public:
  Hud() : bold(read("LiberationSans-Bold.ttf")), plain(read("LiberationSans-Regular.ttf")) {}

  void draw(const gpu::Target &t, const Trip &trip, unsigned seed, float best_time, bool at_gate) {
    u = static_cast<float>(std::min(t.w, t.h)) / 1080.f;
    const float w = static_cast<float>(t.w) / u, h = static_cast<float>(t.h) / u;
    const Service &to = trip.services[static_cast<size_t>(trip.to)];
    raylib::RenderTexture2D paper{t.draw, {t.color, t.w, t.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, t.w, t.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    if (trip.state == Trip::RIDING) {
      float size = 92, room = w - 120;
      while (wide(bold, to.toward, size) + 190 > room) size -= 2;
      float bw = std::max(wide(bold, to.toward, size) + 190, 640.f), x = (w - bw) / 2, y = h * .30f;
      box(x - 30, y - 34, bw + 60, 296, BOARD), box(x - 30, y - 24, bw + 60, 4, CHALK);
      write(plain, "Make it to the 7:05", x, y, 50, SOFT);
      bullet(to, x + 74, y + 152, 66);
      write(bold, to.toward, x + 172, y + 152 - size * .54f, size, CHALK);
      write(plain, "at " + to.stop, x + 174, y + 152 + size * .46f, 38, SOFT);
    } else if (trip.state == Trip::WALKING) {
      float size = 46, bw = wide(bold, to.toward, size) + 118;
      box(36, 36, bw + 24, 112, BOARD), box(36, 42, bw + 24, 3, CHALK);
      bullet(to, 86, 96, 33);
      write(bold, to.toward, 136, 56, size, CHALK);
      float until = trip.next_leaves() - trip.clock;
      write(plain, trip.missed ? "You missed it. Next one in " + left(until) : "7:05, leaves in " + left(until), 137, 104, 30, trip.missed || until < 15 ? ALERT : SOFT);
      std::string now = timer(std::max(0.f, trip.clock));
      float tw = wide(bold, "0:00.0", 64);
      box(w - 72 - tw, 36, tw + 36, 84, BOARD), box(w - 72 - tw, 42, tw + 36, 3, CHALK), write(bold, now, w - 54 - tw, 48, 64, CHALK);
      if (at_gate) {
        const char *tap = "Space to tap";
        float pw = wide(bold, tap, 40);
        box((w - pw) / 2 - 24, h - 150, pw + 48, 68, BOARD), write(bold, tap, (w - pw) / 2, h - 136, 40, CHALK);
      }
    } else {
      static constexpr const char *NAME[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
      static constexpr raylib::Color COLOR[] = {{120, 112, 100, 255}, {176, 104, 52, 255}, {132, 142, 150, 255}, {206, 150, 26, 255}, {28, 142, 92, 255}};
      bool made = trip.state == Trip::MADE_IT;
      Trip::Medal m = trip.medal();
      float bw = 720, bh = made ? 560 : 400, x = (w - bw) / 2, y = (h - bh) / 2;
      box(x + 8, y + 10, bw, bh, {0, 0, 0, 90}), box(x, y, bw, bh, PAPER);
      for (int i = 0; i < 18; i++) raylib::DrawCircleV({(x + 20 + static_cast<float>(i) * 40) * u, (y + bh) * u}, 9 * u, {0, 0, 0, 120});
      bullet(to, x + 82, y + 84, 40);
      write(bold, to.toward, x + 142, y + 48, 46, INK);
      write(plain, trip.services[static_cast<size_t>(trip.from)].stop + " to " + to.stop, x + 144, y + 100, 30, FADED);
      if (made) {
        std::string t_ = timer(trip.time);
        write(bold, t_, x + (bw - wide(bold, t_, 150)) / 2, y + 158, 150, INK);
        float mw = wide(bold, NAME[m], 52);
        write(bold, NAME[m], x + (bw - mw) / 2, y + 316, 52, COLOR[m]);
        std::string next = m == Trip::Top ? "Nothing left to beat but yourself" : std::format("{} is {}", NAME[m + 1], timer(trip.needed(static_cast<Trip::Medal>(m + 1))));
        if (trip.missed) next = "You missed the 7:05. " + next;
        write(plain, next, x + (bw - wide(plain, next, 32)) / 2, y + 380, 32, FADED);
        if (best_time > 0) {
          std::string b = trip.time <= best_time ? "Your best so far" : std::format("+{:.1f} on your best", trip.time - best_time);
          write(bold, b, x + (bw - wide(bold, b, 32)) / 2, y + 424, 32, INK);
        }
      } else {
        const char *no = trip.on == trip.from ? "You never got off" : "Wrong train";
        write(bold, no, x + (bw - wide(bold, no, 76)) / 2, y + 160, 76, ALERT);
        std::string went = "That one goes " + trip.services[static_cast<size_t>(std::max(0, trip.on))].toward;
        write(plain, went, x + (bw - wide(plain, went, 34)) / 2, y + 250, 34, FADED);
      }
      std::string foot = std::format("Trip {}      R  again      N  new trip", seed);
      write(plain, foot, x + (bw - wide(plain, foot, 30)) / 2, y + bh - 70, 30, FADED);
    }
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }
};

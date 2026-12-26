#pragma once
// What is written on the screen: the sign that tells you where to be, the clock, and the ticket at the end.
#include "trip.h"

class Hud {
  raylib::Font bold, plain;
  float u = 1;  // one dot at 1080 high
  static constexpr raylib::Color CHALK{255, 255, 255, 255}, SOFT{206, 206, 202, 255}, BOARD{13, 13, 14, 236}, INK{34, 32, 30, 255}, FADED{120, 112, 100, 255}, PAPER{243, 236, 218, 250}, ALERT{226, 62, 48, 255};

  static std::string timer(float t) { return std::format("{}:{:04.1f}", static_cast<int>(t) / 60, std::fmod(std::floor(t * 10) / 10, 60.f)); }
  static std::string left(float t) { return std::format("{}:{:02}", static_cast<int>(std::ceil(t)) / 60, static_cast<int>(std::ceil(t)) % 60); }

  float wide(const raylib::Font &f, const std::string &s, float size) const { return raylib::MeasureTextEx(f, s.c_str(), size * u, 0).x / u; }
  void write(const raylib::Font &f, const std::string &s, float x, float y, float size, raylib::Color c) const { raylib::DrawTextEx(f, s.c_str(), {x * u, y * u}, size * u, 0, c); }
  void box(float x, float y, float w, float h, raylib::Color c) const { raylib::DrawRectangleV({x * u, y * u}, {w * u, h * u}, c); }

  void bullet(const Service &s, float x, float y, float r) const { badge(bold, s, x * u, y * u, r * u); }
  // 3, 2 and 1 look like the trains with those numbers. Each one lands a little big.
  void count(const std::string &what, const char *color, float w, float h, float since) const { bullet({what, color, "", "#FFFFFF", "", ""}, w / 2, h * .33f + 422, 116 + 26 * std::max(0.f, 1 - since * 6)); }


public:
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

  // The letter of a train. Its shape says what the color does, for anyone who cannot see the color.
  static void badge(const raylib::Font &f, const Service &s, float x, float y, float r, bool lit = false) {
    if (s.letter.empty()) {  // a way out
      raylib::DrawRectangleV({x - r * 1.05f, y - r * .62f}, {r * 2.1f, r * 1.24f}, {196, 30, 24, 255});
      const float size = r * .92f;
      return raylib::DrawTextEx(f, "Exit", {x - raylib::MeasureTextEx(f, "Exit", size, 0).x / 2, y - size * .5f}, size, 0, CHALK);
    }
    raylib::Color c = paint(s.color);
    if (lit) {  // for a screen inside the station, which the camera has yet to brighten
      auto dim = [](unsigned char v) { return static_cast<unsigned char>(std::pow(static_cast<float>(v) / 255, 2.2f) * 235); };
      c = {dim(c.r), dim(c.g), dim(c.b), 255};
    }
    if (s.ring == "diamond") raylib::DrawPoly({x, y}, 4, r * 1.24f, 0, c);
    else raylib::DrawCircleV({x, y}, r, c);
    const float size = r * (s.letter.size() > 1 ? .95f : 1.5f);
    raylib::DrawTextEx(f, s.letter.c_str(), {x - raylib::MeasureTextEx(f, s.letter.c_str(), size, 0).x / 2, y - size * .5f}, size, 0, paint(s.ink));
  }

  Hud() : bold(read("LiberationSans-Bold.ttf")), plain(read("LiberationSans-Regular.ttf")) {}

  void draw(const gpu::Target &t, const Trip &trip, const FloorPlan &plan, unsigned seed, float before, float best, bool at_gate, const char *watching) {
    u = static_cast<float>(std::min(t.w, t.h)) / 1080.f;
    const float w = static_cast<float>(t.w) / u, h = static_cast<float>(t.h) / u;
    const bool out_to = trip.boards < 0;
    const Service street{"", "#FFFFFF", "", "#000000", plan.goals[trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(trip.boards)].services[static_cast<size_t>(trip.want)];
    const Service none{}, &from = trip.came < 0 ? none : plan.trains[static_cast<size_t>(trip.came)].services[static_cast<size_t>(trip.rode)];
    raylib::RenderTexture2D paper{t.draw, {t.color, t.w, t.h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, {0, t.w, t.h, 1, 19}};
    raylib::BeginTextureMode(paper);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    if (trip.state < Trip::MADE_IT) {
      const std::string which = std::format("Seed {}", seed);
      const float sw = wide(plain, which, 28);
      box(w - 72 - sw, 126, sw + 36, 48, BOARD), write(plain, which, w - 54 - sw, 136, 28, SOFT);
    }
    if (const int n = trip.countdown()) count(std::to_string(n), "#EE352E", w, h, static_cast<float>(n) - (Trip::GO - trip.clock));
    if (trip.state == Trip::WALKING && trip.came < 0 && trip.lasted() < .8f) count("Go", "#00933C", w, h, trip.lasted());
    if (trip.state == Trip::RIDING) {
      float size = 92, room = w - 120;
      while (wide(bold, to.toward, size) + 190 > room) size -= 2;
      const float bw = std::max({wide(bold, to.toward, size) + 190, wide(plain, "You are on the", 44) + wide(bold, "to " + from.toward, 44) + 110, 700.f}), x = (w - bw) / 2, y = h * .33f;
      // where you are, then where you have to be
      box(x - 30, y - 140, bw + 60, 84, BOARD);
      if (trip.came < 0) write(plain, "You just walked in at " + plan.goals[trip.from].label, x, y - 121, 44, SOFT);
      else {
        const float after = x + wide(plain, "You are on the", 44) + 46;
        write(plain, "You are on the", x, y - 121, 44, SOFT), bullet(from, after, y - 98, 28), write(bold, "to " + from.toward, after + 44, y - 121, 44, CHALK);
      }
      box(x - 30, y - 34, bw + 60, 296, BOARD), box(x - 30, y - 24, bw + 60, 4, CHALK);
      write(plain, out_to ? "Be out by 7:05" : "Make it to the 7:05", x, y, 50, SOFT);
      bullet(to, x + 74, y + 152, 66);
      write(bold, to.toward, x + 172, y + 152 - size * .54f, size, CHALK);
      write(plain, to.bound, x + 174, y + 152 + size * .46f, 38, SOFT);
    } else if (trip.state == Trip::WALKING) {
      float size = 46, bw = wide(bold, to.toward, size) + 118;
      box(36, 36, bw + 24, 112, BOARD), box(36, 42, bw + 24, 3, CHALK);
      bullet(to, 86, 96, 33);
      write(bold, to.toward, 136, 56, size, CHALK);
      float until = trip.next_leaves() - trip.clock;
      const std::string late = out_to ? "You are late" : "You missed it. Next one in " + left(until), soon = (out_to ? "Be out in " : "7:05, leaves in ") + left(until);
      write(plain, trip.missed ? late : soon, 137, 104, 30, trip.missed || until < 15 ? ALERT : SOFT);
      box(36, 154, trip.came < 0 ? wide(plain, "In from " + plan.goals[trip.from].label, 28) + 36 : 184, 48, BOARD);  // and where you came from
      if (trip.came < 0) write(plain, "In from " + plan.goals[trip.from].label, 54, 164, 28, SOFT);
      else write(plain, "Off the", 54, 164, 28, SOFT), bullet(from, 180, 178, 18);
      std::string now = timer(std::max(0.f, trip.lasted()));
      float tw = wide(bold, "0:00.0", 64);
      box(w - 72 - tw, 36, tw + 36, 84, BOARD), box(w - 72 - tw, 42, tw + 36, 3, CHALK), write(bold, now, w - 54 - tw, 48, 64, CHALK);
      if (watching) {
        const float pw = wide(bold, watching, 40);
        box((w - pw) / 2 - 24, 36, pw + 48, 68, BOARD), box((w - pw) / 2 - 24, 42, pw + 48, 3, CHALK), write(bold, watching, (w - pw) / 2, 52, 40, CHALK);
      }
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
      float bw = 760, bh = made ? 664 : 444, x = (w - bw) / 2, y = (h - bh) / 2;
      box(x + 8, y + 10, bw, bh, {0, 0, 0, 90}), box(x, y, bw, bh, PAPER);
      for (int i = 0; i < 19; i++) raylib::DrawCircleV({(x + 20 + static_cast<float>(i) * 40) * u, (y + bh) * u}, 9 * u, {0, 0, 0, 120});
      bullet(to, x + 82, y + 84, 40);
      write(bold, to.toward, x + 142, y + 48, 46, INK);
      write(plain, to.bound + (trip.came < 0 ? ", from the street" : ", off the " + from.letter), x + 144, y + 100, 30, FADED);
      if (made) {
        std::string t_ = timer(trip.time);
        write(bold, t_, x + (bw - wide(bold, t_, 150)) / 2, y + 158, 150, INK);
        const bool known = trip.perfect > 0;
        const std::string medal = watching ? watching : known ? NAME[m] : "";
        write(bold, medal, x + (bw - wide(bold, medal, 52)) / 2, y + 316, 52, watching ? COLOR[Trip::Top] : COLOR[m]);
        std::string next = m == Trip::Top ? "As good as the computer" : std::format("{} is {}", NAME[m + 1], timer(trip.needed(static_cast<Trip::Medal>(m + 1))));
        if (trip.missed) next = (out_to ? "You were late. " : "You missed the 7:05. ") + next;
        if (watching) next = "Your turn";
        else if (!known) next = "Still working out how fast this can be done";
        write(plain, next, x + (bw - wide(plain, next, 32)) / 2, y + 380, 32, FADED);
        if (before > 0 && !watching) {
          std::string b = trip.time < before ? std::format("{:.1f} faster than the best human run", before - trip.time) : std::format("{:.1f} behind the best human run", trip.time - before);
          write(bold, b, x + (bw - wide(bold, b, 32)) / 2, y + 424, 32, INK);
        }
      } else {
        const bool out = trip.state == Trip::OUTSIDE, asleep = trip.on >= 0 && trip.on == trip.came;
        const char *no = out ? out_to ? "Wrong exit" : "You left the station" : asleep ? "You never got off" : "Wrong train";
        write(bold, no, x + (bw - wide(bold, no, 76)) / 2, y + 160, 76, ALERT);
        std::string went = "You are out on the street";
        if (!out) {
          const Service &wrong = plan.trains[static_cast<size_t>(std::max(0, trip.on))].services[static_cast<size_t>(trip.on_service)];
          went = std::format("That was the {} to {}", wrong.letter, wrong.toward);
        }
        write(plain, went, x + (bw - wide(plain, went, 34)) / 2, y + 250, 34, FADED);
      }
      auto offer = [&](const std::string &see, float up) { write(plain, see, x + (bw - wide(plain, see, 30)) / 2, y + bh - up, 30, INK); };
      if (trip.perfect > 0) offer("V  watch the tool-assisted perfect run, " + timer(trip.perfect), best > 0 ? 160 : 116);
      if (best > 0) offer("B  watch the best human run, " + timer(best), 116);
      const std::string foot = std::format("Seed {}      R  again      N  new trip", seed);
      write(plain, foot, x + (bw - wide(plain, foot, 30)) / 2, y + bh - 70, 30, FADED);
    }
    raylib::EndTextureMode();
    glDisable(GL_BLEND);
  }
};

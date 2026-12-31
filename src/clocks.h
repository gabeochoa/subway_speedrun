#pragma once
// The screens that say which trains come next. The fixed clocks take a row for each platform and each line,
// and a countdown case the station tools placed takes a row for the lines that case knows, at however many
// trains it has room to show. The minutes are always this trip's own trains.
#include "hud.h"
#include "rooms.h"
#include <set>

class Clocks {
  static constexpr int WIDE = 1024, TALL = 240;
  raylib::RenderTexture2D sheet;
  raylib::Font font;
  std::vector<std::string> platforms, lines;  // a line has a platform each way
  struct Display { std::string shows; int lines; };
  std::vector<Display> displays;
  int shown = -1;
  bool own_font = false;

public:
  Clocks(const FloorPlan &f, const std::vector<Rooms::Countdown> &cases, raylib::Font bold)
      : sheet(raylib::LoadRenderTexture(WIDE, TALL * Rooms::SCREENS)), font(bold) { lay_out(f, cases); }  // the HUD's bold face, not another copy of it
  explicit Clocks(const FloorPlan &f, const std::vector<Rooms::Countdown> &cases = {}) : Clocks(f, cases, Hud::read("LiberationSans-Bold.ttf")) { own_font = true; }
  void lay_out(const FloorPlan &f, const std::vector<Rooms::Countdown> &cases) {
    for (const Berth &b : f.trains)
      if (std::string p = Trip::platform(b); std::ranges::find(platforms, p) == platforms.end()) {
        platforms.push_back(p);
        if (const std::string line = p.substr(0, p.find('_')); line != p && std::ranges::find(lines, line) == lines.end()) lines.push_back(line);
      }
    for (const std::string &p : platforms) displays.push_back({p, 2});
    for (const std::string &p : lines) displays.push_back({p, 2});
    for (const Rooms::Countdown &q : cases) (void)row_for(q);
  }
  Clocks(const Clocks &) = delete;
  ~Clocks() { raylib::UnloadRenderTexture(sheet); if (own_font) raylib::UnloadFont(font); }

  GLuint picture() const { return sheet.texture.id; }
  // One face of the sheet, drawn flat, so the menu can hang the station's own clock instead of a copy of it.
  void draw(int row, float x, float y, float w, float h) const { raylib::DrawTexturePro(sheet.texture, {0, static_cast<float>((Rooms::SCREENS - row) * TALL), static_cast<float>(WIDE), -static_cast<float>(TALL)}, {x, y, w, h}, {0, 0}, 0, {255, 255, 255, 255}); }
  int row_for(const Rooms::Countdown &q) {
    for (size_t i = 0; i < displays.size(); i++)
      if (displays[i].shows == q.shows && displays[i].lines == q.lines) return static_cast<int>(i);
    displays.push_back({q.shows, q.lines});
    return static_cast<int>(displays.size()) - 1;
  }
  int row(const std::string &zone) const {
    const auto p = std::find(platforms.begin(), platforms.end(), zone);
    if (p != platforms.end()) return static_cast<int>(p - platforms.begin());
    // Off the platforms the name says whose it is: ac_mezz is the A C, and lex_mezz is both ways of the 4 5.
    // The longest name wins, so a zone under one platform is not taken for the whole line.
    int best = -1;
    size_t longest = 0;
    for (size_t i = 0; i < platforms.size(); i++)
      if (zone.starts_with(platforms[i] + "_") && platforms[i].size() > longest) best = static_cast<int>(i), longest = platforms[i].size();
    if (best >= 0) return best;
    for (size_t i = 0; i < lines.size(); i++)
      if (zone.starts_with(lines[i] + "_")) return static_cast<int>(platforms.size() + i);
    static const std::set<std::string> BROADWAY{"north_out", "north", "strip", "head", "ramp", "hall", "link"};
    return static_cast<int>(platforms.size()) + (BROADWAY.contains(zone) || lines.size() < 2 ? 0 : 1);  // Union Sq's halls, which are not named for a line
  }

  void update(const FloorPlan &f, const Trip &trip) {
    const int now = static_cast<int>(std::floor(trip.clock));
    if (now == shown) return;
    shown = now;
    static constexpr raylib::Color LIT{138, 220, 88, 255}, SOON{240, 160, 36, 255};
    struct Next { float due; const Service *what; };
    raylib::BeginTextureMode(sheet);
    glDisable(GL_DEPTH_TEST), glDisable(GL_CULL_FACE), glEnable(GL_BLEND), glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    raylib::ClearBackground({4, 5, 4, 255});
    auto wide = [&](const std::string &s, float size) { return raylib::MeasureTextEx(font, s.c_str(), size, 0).x; };
    auto write = [&](const std::string &s, float x, float y, float size, raylib::Color c) { raylib::DrawTextEx(font, s.c_str(), {x, y}, size, 0, c); };
    for (size_t p = 0; p < displays.size() && p < Rooms::SCREENS; p++) {
      // A case names platforms, or a whole line by the part before the underscore, or several of either.
      auto shows = [&](const std::string &name) {
        for (size_t a = 0; a <= displays[p].shows.size();) {
          size_t b = displays[p].shows.find(',', a);
          std::string want = displays[p].shows.substr(a, b == std::string::npos ? b : b - a);
          if (name == want || name.starts_with(want + "_")) return true;
          if (b == std::string::npos) break;
          a = b + 1;
        }
        return false;
      };
      std::vector<Next> next;
      for (size_t t = 0; t < f.trains.size(); t++)
        if (shows(Trip::platform(f.trains[t])))
          for (int shown = 0; const Train::Visit &v : trip.trains[t].visits)
            if (v.leaves > trip.clock + 2 && shown++ < displays[p].lines) next.push_back({v.due - trip.clock, &f.trains[t].services[static_cast<size_t>(v.service)]});  // a case cannot show more of one train than it has lines
      std::sort(next.begin(), next.end(), [](const Next &a, const Next &b) { return a.due < b.due; });
      const float pitch = static_cast<float>(TALL) / displays[p].lines, size0 = pitch * .72f;
      for (size_t i = 0; i < static_cast<size_t>(displays[p].lines) && i < next.size(); i++) {
        const float y = static_cast<float>(p) * TALL + static_cast<float>(i) * pitch;
        const Service &s = *next[i].what;
        std::string when = std::format("{} min", next[i].due <= 14 ? 0 : static_cast<int>(std::ceil(next[i].due / 60)));  // 0 only once the train is coming in, which starts at due minus 14
        const raylib::Color c = next[i].due < 8 ? SOON : LIT;
        Hud::badge(font, s, pitch * .55f, y + pitch / 2, pitch * .38f, true);
        float size = size0;
        while (wide(s.toward, size) > WIDE - pitch * 1.2f - wide(when, size0) - 50 && size > 18) size -= 2;
        write(s.toward, pitch * 1.15f, y + pitch / 2 - size / 2, size, c), write(when, WIDE - 18 - wide(when, size0), y + pitch / 2 - size0 / 2, size0, c);
      }
    }
    raylib::EndTextureMode();
    raylib::GenTextureMipmaps(&sheet.texture), raylib::SetTextureFilter(sheet.texture, raylib::TEXTURE_FILTER_TRILINEAR);
  }
};

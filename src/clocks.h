#pragma once
// The screens that say which trains come next, one row of the picture for each platform.
#include "hud.h"
#include "rooms.h"
#include <set>

class Clocks {
  static constexpr int WIDE = 704, TALL = 120;
  raylib::RenderTexture2D sheet;
  raylib::Font font;
  std::vector<std::string> platforms, lines;  // a line has a platform each way
  int shown = -1;

public:
  explicit Clocks(const FloorPlan &f) : sheet(raylib::LoadRenderTexture(WIDE, TALL * Rooms::SCREENS)), font(Hud::read("LiberationSans-Bold.ttf")) {
    for (const Berth &b : f.trains)
      if (std::string p = Trip::platform(b); std::ranges::find(platforms, p) == platforms.end()) {
        platforms.push_back(p);
        if (const std::string line = p.substr(0, p.find('_')); line != p && std::ranges::find(lines, line) == lines.end()) lines.push_back(line);
      }
  }
  Clocks(const Clocks &) = delete;
  ~Clocks() { raylib::UnloadRenderTexture(sheet), raylib::UnloadFont(font); }

  GLuint picture() const { return sheet.texture.id; }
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
    for (size_t p = 0; p < platforms.size() + lines.size() && p < Rooms::SCREENS; p++) {
      auto shows = [&](const std::string &name) { return p < platforms.size() ? name == platforms[p] : name.starts_with(lines[p - platforms.size()] + "_"); };
      std::vector<Next> next;
      for (size_t t = 0; t < f.trains.size(); t++)
        if (shows(Trip::platform(f.trains[t])))
          for (const Train::Visit &v : trip.trains[t].visits)
            if (v.leaves > trip.clock + 2) next.push_back({v.due - trip.clock, &f.trains[t].services[static_cast<size_t>(v.service)]});
      std::sort(next.begin(), next.end(), [](const Next &a, const Next &b) { return a.due < b.due; });
      for (size_t i = 0; i < 2 && i < next.size(); i++) {
        const float y = static_cast<float>(p) * TALL + static_cast<float>(i) * 60 + 4;
        const Service &s = *next[i].what;
        std::string when = std::format("{} min", static_cast<int>(std::max(0.f, next[i].due) / 60 + .5f));
        const raylib::Color c = next[i].due < 8 ? SOON : LIT;
        Hud::badge(font, s, 34, y + 27, 25, true);
        float size = 46;
        while (wide(s.toward, size) > 470) size -= 1;
        write(s.toward, 74, y + 26 - size / 2, size, c), write(when, WIDE - 14 - wide(when, 46), y + 3, 46, c);
      }
    }
    raylib::EndTextureMode();
    raylib::GenTextureMipmaps(&sheet.texture), raylib::SetTextureFilter(sheet.texture, raylib::TEXTURE_FILTER_TRILINEAR);
  }
};

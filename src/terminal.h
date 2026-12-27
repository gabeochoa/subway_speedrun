#pragma once
// A place to type commands, for trying things out. The keys are the ones Cartographer has: / opens it, Tab finishes a word,
// up and down go through what you typed before, and Esc closes it. commands.h has the commands.
#include "hud.h"
#include "src/plugins/e2e_testing/platform_test_input.h"
#include "src/plugins/terminal/console.h"
#include <algorithm>

struct Terminal {
  bool open = false;
  size_t at = 0;  // where the next letter goes
  afterhours::terminal::Console console{200};

  void show() {
    open = true, at = 0, console.input.clear();
    while (afterhours::testing::platform_input::get_char_pressed() > 0) {}  // the / itself
  }

  void type() {
    namespace graphics = afterhours::graphics;
    auto pressed = [](int key) { return graphics::is_key_pressed(key) || graphics::is_key_pressed_repeat(key); };
    std::string &line = console.input;
    for (int c; (c = afterhours::testing::platform_input::get_char_pressed()) > 0;)
      if (c >= 32 && c <= 126) line.insert(line.begin() + static_cast<std::ptrdiff_t>(at++), static_cast<char>(c));
    if (pressed(raylib::KEY_BACKSPACE) && at > 0) line.erase(--at, 1);
    if (pressed(raylib::KEY_TAB)) complete(), at = line.size();
    if (pressed(raylib::KEY_UP)) console.previous(), at = line.size();
    if (pressed(raylib::KEY_DOWN)) console.next(), at = line.size();
    if (pressed(raylib::KEY_LEFT) && at > 0) at--;
    if (pressed(raylib::KEY_RIGHT) && at < line.size()) at++;
    if (graphics::is_key_pressed(raylib::KEY_ENTER) || graphics::is_key_pressed(raylib::KEY_KP_ENTER)) console.submit(), at = 0;
    if (graphics::is_key_pressed(raylib::KEY_ESCAPE)) open = false;
  }

  // As far as there is no doubt about it, and then everything it could be.
  void complete() {
    const std::vector<std::string> all = console.complete(console.input);
    if (all.size() < 2) return console.complete_input();
    std::string same = all[0], row;
    for (const std::string &s : all) same.resize(static_cast<size_t>(std::ranges::mismatch(same, s).in1 - same.begin()));
    if (same.size() > console.input.size()) console.input = same;
    for (const std::string &s : all) {
      const std::string word = s.substr(s.rfind(' ') + 1);
      if (row.size() + word.size() > 74) console.print({std::exchange(row, "")});
      row += word + "   ";
    }
    console.print({row});
  }

  void draw(const Hud &h, float tall) const {
    const float W = std::min(1120.f, h.screen_w - 72), H = std::min(780.f, tall - 72);
    static constexpr float SIZE = 27, STEP = 34;
    static constexpr raylib::Color WRONG{240, 120, 104, 255}, SAID{160, 190, 240, 255};
    const float x = 36, y = tall - H - 36;
    h.box(x, y, W, H, {13, 13, 14, 244}), h.box(x, y + 6, W, 3, Hud::CHALK);
    const auto &out = console.output();
    const size_t fits = static_cast<size_t>((H - 92) / STEP), from = out.size() > fits ? out.size() - fits : 0;
    auto cut = [&](std::string s, const raylib::Font &f, float size) {
      while (!s.empty() && h.wide(f, s, size) > W - 44) s.pop_back();
      return s;
    };
    for (size_t i = from; i < out.size(); i++) h.write(h.plain, cut(out[i].text, h.plain, SIZE), x + 22, y + 24 + static_cast<float>(i - from) * STEP, SIZE, !out[i].success ? WRONG : out[i].text.starts_with("> ") ? SAID : Hud::SOFT);
    const float line = y + H - 54;
    h.box(x + 12, line - 6, W - 24, 48, {38, 38, 42, 255}), h.write(h.bold, cut("> " + console.input, h.bold, 32), x + 22, line, 32, Hud::CHALK);
    h.box(x + 23 + h.wide(h.bold, "> " + console.input.substr(0, at), 32), line, 3, 34, Hud::CHALK);
  }
};

#pragma once
// A title screen of thirty years ago: few colours, big pixels, a sprite train going past the skyline, PRESS
// START blinking, a high score table, and its own little tune.
namespace arcade_1994_look {
using namespace menu;

// The letters are five pixels wide and seven tall, drawn a pixel at a time.
static const std::map<char, std::array<int, 7>> &glyphs() {
  static const std::map<char, std::array<int, 7>> all{
    {'A', {{0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001}}},
    {'B', {{0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110}}},
    {'C', {{0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110}}},
    {'D', {{0b11100, 0b10010, 0b10001, 0b10001, 0b10001, 0b10010, 0b11100}}},
    {'E', {{0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111}}},
    {'F', {{0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000}}},
    {'G', {{0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111}}},
    {'H', {{0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001}}},
    {'I', {{0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110}}},
    {'J', {{0b00111, 0b00010, 0b00010, 0b00010, 0b10010, 0b10010, 0b01100}}},
    {'K', {{0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001}}},
    {'L', {{0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111}}},
    {'M', {{0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001}}},
    {'N', {{0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001}}},
    {'O', {{0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110}}},
    {'P', {{0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000}}},
    {'Q', {{0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101}}},
    {'R', {{0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001}}},
    {'S', {{0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110}}},
    {'T', {{0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100}}},
    {'U', {{0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110}}},
    {'V', {{0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100}}},
    {'W', {{0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b10101, 0b01010}}},
    {'X', {{0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b01010, 0b10001}}},
    {'Y', {{0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100}}},
    {'Z', {{0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111}}},
    {'0', {{0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110}}},
    {'1', {{0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110}}},
    {'2', {{0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b01000, 0b11111}}},
    {'3', {{0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110}}},
    {'4', {{0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010}}},
    {'5', {{0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110}}},
    {'6', {{0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110}}},
    {'7', {{0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000}}},
    {'8', {{0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110}}},
    {'9', {{0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100}}},
    {' ', {{0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00000}}},
    {':', {{0b00000, 0b00100, 0b00100, 0b00000, 0b00100, 0b00100, 0b00000}}},
    {'.', {{0b00000, 0b00000, 0b00000, 0b00000, 0b00000, 0b00110, 0b00110}}},
    {'-', {{0b00000, 0b00000, 0b00000, 0b01110, 0b00000, 0b00000, 0b00000}}},
    {'/', {{0b00001, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b10000}}},
    {'!', {{0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00000, 0b00100}}},
    {'?', {{0b01110, 0b10001, 0b00001, 0b00010, 0b00100, 0b00000, 0b00100}}},
    {'+', {{0b00000, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0b00000}}},
    {'(', {{0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010}}},
    {')', {{0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000}}},
    {',', {{0b00000, 0b00000, 0b00000, 0b00000, 0b00110, 0b00100, 0b01000}}},
    {39, {{0b00100, 0b00100, 0b01000, 0b00000, 0b00000, 0b00000, 0b00000}}},
    {'>', {{0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000}}},
    {'<', {{0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010}}},
    {'=', {{0b00000, 0b00000, 0b11111, 0b00000, 0b11111, 0b00000, 0b00000}}},
  };
  return all;
}
static float pixels(Canvas &c, const std::string &s, float x, float y, float scale, Ink colour, int align = 0, const std::vector<Ink> &rows = {}) {
  const std::string words = upper(s);
  const float wide = static_cast<float>(words.size()) * 6 * scale;
  x -= align == 1 ? wide / 2 : align == 2 ? wide : 0.f;
  for (size_t i = 0; i < words.size(); i++) {
    const auto it = glyphs().find(words[i]);
    if (it == glyphs().end()) continue;
    for (int r = 0; r < 7; r++)
      for (int k = 0; k < 5; k++)
        if (it->second[static_cast<size_t>(r)] >> (4 - k) & 1)
          c.rect(x + (static_cast<float>(i) * 6 + static_cast<float>(k)) * scale, y + static_cast<float>(r) * scale, scale, scale, rows.empty() ? colour : rows[static_cast<size_t>(std::min(r, static_cast<int>(rows.size()) - 1))]);
  }
  if (afterhours::testing::test_input::detail::test_mode) afterhours::testing::VisibleTextRegistry::instance().register_text(s);
  return wide;
}

static const Worn arcade_1994{Look{.name = "arcade_1994", .title = "The 1994 cabinet", .number = 9, .stiff = 400, .damp = 40,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink navy{12, 12, 48, 255}, purple{48, 20, 84, 255}, pink{232, 64, 140, 255}, cyan{40, 210, 230, 255}, yellow{250, 210, 40, 255}, white{245, 248, 255, 255}, red{232, 48, 48, 255};
    // A dithered evening sky over the city.
    for (int i = 0; i < 18; i++) c.rect(0, i * 34.f, c.w, 34, mix(navy, Ink{150, 54, 96, 255}, static_cast<float>(i) / 22));
    c.layer("arcade_sky", [&] {
      for (int i = 0; i < 260; i++) c.rect(std::floor(share(i + 7) * 240) * 8, std::floor(share(i + 11) * 60) * 8, 8, 8, share(i) > .7f ? Ink{255,255,255,255} : Ink{160,180,240,190});
      for (int layer = 0; layer < 3; layer++) {
        const Ink building = layer == 0 ? Ink{56, 44, 96, 255} : layer == 1 ? Ink{34, 28, 72, 255} : Ink{16, 14, 42, 255};
        float x = -40;
        for (int i = 0; x < c.w + 100; i++) {
          const float w = 72 + share(i * 7 + layer * 31) * 130, h = 160 + share(i * 13 + layer) * 330 + layer * 60;
          c.rect(x, 760 - h, w, h + 60, building);
          if (share(i + layer) > .55f) c.rect(x + w / 2 - 4, 760 - h - 56, 8, 56, building);
          for (int k = 0; k < 46; k++) if (share(i * 101 + k * 7 + layer) > .52f) c.rect(x + 14 + std::floor(share(k + i) * (w - 34) / 16) * 16, 780 - h + std::floor(share(k * 3 + i) * (h - 40) / 20) * 20, 9, 12, share(k) > .8f ? cyan : yellow);
          x += w + 10;
        }
      }
    });
    c.circle({1640, 150}, 76, {250, 240, 200, 255}), c.circle({1604, 128}, 68, mix(navy, Ink{150,54,96,255}, .12f));
    // The logo, chrome with a shadow, the way they all were.
    const std::vector<Ink> chrome{{255,255,255,255},{190,230,255,255},{70,170,240,255},{24,70,180,255},{40,210,230,255},{200,245,255,255},{90,120,220,255}};
    const float bob = std::round(std::sin(m.time * 2.2f) * 1.5f) * 6;
    pixels(c, "SUBWAY", c.w / 2 + 12, 74 + bob, 21, {10, 8, 40, 255}, 1);
    pixels(c, "SUBWAY", c.w / 2, 62 + bob, 21, white, 1, chrome);
    pixels(c, "SPEEDRUN", c.w / 2 + 12, 232 + bob, 21, {10, 8, 40, 255}, 1);
    pixels(c, "SPEEDRUN", c.w / 2, 220 + bob, 21, white, 1, {{255,250,200,255},{250,210,40,255},{240,140,30,255},{200,50,60,255},{240,90,60,255},{250,190,70,255},{180,80,40,255}});
    const bool blink = std::fmod(m.time, 1.06f) < .72f;
    if (m.page == Menu::Main && blink) pixels(c, "PRESS START", c.w / 2, 392, 9, yellow, 1);
    if (m.page != Menu::Main) pixels(c, m.page == Menu::Best ? "HIGH SCORES" : upper(Menu::page_name(m.page)), c.w / 2, 388, 11, cyan, 1);

    // A dark panel for the words, so the city stays behind them.
    const float panel_y = 456, panel_h = m.page == Menu::SeedPage ? 330 : 392;
    c.rect(c.w / 2 - 640, panel_y, 1280, panel_h, {8, 8, 34, 232});
    c.frame(c.w / 2 - 640, panel_y, 1280, panel_h, 7, cyan);
    c.frame(c.w / 2 - 620, panel_y + 20, 1240, panel_h - 40, 4, purple);
    if (m.page == Menu::SeedPage) {
      pixels(c, m.typed.empty() ? "________" : m.typed, c.w / 2, panel_y + 58, 16, yellow, 1);
      pixels(c, "UP TO EIGHT LETTERS", c.w / 2, panel_y + 190, 7, cyan, 1);
    }
    const int showing = m.page == Menu::SeedPage ? 2 : 7;
    const float row = 54, top = panel_y + (m.page == Menu::SeedPage ? 238 : 44), first = m.scroll(showing);
    c.clip(c.w / 2 - 606, top - 8, 1212, row * showing + 16);
    for (size_t i = 0; i < m.choices.size(); i++) {
      const Choice &ch = m.choices[i];
      const float y = top + (static_cast<float>(i) - first) * row;
      if (y < top - row || y > top + row * showing) continue;
      const bool on = static_cast<int>(i) == m.at;
      if (on) c.rect(c.w / 2 - 600, y - 7, 1200, 50, {40, 30, 110, 255});
      if (on && std::fmod(m.time, .53f) < .42f) pixels(c, ">", c.w / 2 - 575, y, 7, yellow);
      std::string label = upper(ch.kind == Choice::BestRow ? std::format("{}  {}", i + 1, ch.seed) : ch.label);
      if (label.size() > 17) label = label.substr(0, 17);
      pixels(c, label, c.w / 2 - 560, y, 7, on ? white : Ink{150, 170, 230, 255});
      std::string value = upper(ch.kind == Choice::BestRow ? ch.value : ch.value);
      
      if (!value.empty() && m.page != Menu::SeedPage) pixels(c, value, c.w / 2 + 580, y + (value.size() > 9 ? 7 : 0), std::min(7.f, 430.f / std::max(1.f, static_cast<float>(value.size()) * 6)), on ? yellow : cyan, 2);
      c.hit(static_cast<int>(i), c.w / 2 - 600, y - 7, 1200, 50);
    }
    c.unclip();
    // The train goes past on the elevated track, faster while you move.
    const float track_y = 902;
    c.rect(0, track_y + 92, c.w, 14, {20, 18, 48, 255}), c.rect(0, track_y + 122, c.w, 10, {20, 18, 48, 255});
    for (int i = 0; i < 16; i++) c.rect(i * 132.f + 30, track_y + 92, 18, 190, {16, 14, 42, 255});
    for (int i = 0; i < 60; i++) c.rect(i * 34.f, track_y + 84, 20, 10, {70, 60, 110, 255});
    const float at = std::fmod(900 + m.time * (300 + std::fabs(m.vel) * 240), c.w + 1500) - 750;
    for (int car = 0; car < 4; car++) {
      const float x = at - static_cast<float>(car) * 336, y = track_y + (car % 2 ? 3.f : 0);
      c.rect(x, y, 320, 88, {176, 188, 205, 255});
      c.rect(x, y, 320, 16, {220, 232, 245, 255});
      c.rect(x, y + 62, 320, 13, red);
      for (int i = 0; i < 6; i++) c.rect(x + 22 + static_cast<float>(i) * 50, y + 24, 34, 30, share(car * 9 + i) > .25f ? Ink{255, 224, 150, 255} : Ink{24, 34, 70, 255});
      for (float d : {66.f, 226.f}) c.frame(x + d, y + 20, 42, 68, 5, {90, 104, 130, 255});
      for (float wx : {52.f, 110.f, 222.f, 278.f}) c.circle({x + wx, y + 96}, 17, {18, 18, 34, 255}), c.circle({x + wx, y + 96}, 7, {120, 132, 160, 255});
      if (car == 0) c.rect(x + 320, y + 24, 14, 34, yellow), c.shade_across(x + 334, y + 18, 230, 48, {255, 230, 160, 110}, {255, 230, 160, 0});
    }
    pixels(c, "1 CREDIT", 90, 1018, 8, white);
    pixels(c, "7:05", c.w - 90, 1018, 8, pink, 2);
    if (blink) pixels(c, "INSERT COIN", c.w / 2, 1018, 8, {150, 170, 230, 255}, 1);
    // The tube it is all seen through.
    c.layer("arcade_crt", [&] {
      for (int y = 0; y < 270; y++) c.rect(0, y * 4.f + 2, c.w, 2, {0, 0, 10, 62});
      for (int x = 0; x < 480; x++) c.rect(x * 4.f, 0, 1.4f, c.h, {0, 0, 20, 18});
    });
    c.vignette(150, 360);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("arcade_move", .8f, .94f + .05f * static_cast<float>(n.at % 5));
      else if (n.kind == Noise::Pick) s.once("arcade_pick", .95f);
      else if (n.kind == Noise::Back) s.once("arcade_move", .75f, .8f);
      else s.once("arcade_move", .6f, 1.3f);
    if (m.open) s.loop("arcade_tune", .34f);
  }}};

}  // namespace arcade_1994_look

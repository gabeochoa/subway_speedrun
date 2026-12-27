#pragma once
// A split-flap departure board in a dark hall. Every choice is a train, with a time, a track and a remark, and
// all the letters flip with their clatter when the page changes.
namespace flaps_look {
using namespace menu;

// Some words in flap cells. age is how long the page has been up: the cells run through the alphabet from the
// left, each flap falling as it goes, and then they settle.
static void flaps(Canvas &c, Menu &m, const std::string &s, float x, float y, float cell, float tall, Ink ink, int seed, float age, int cells = 0) {
  static constexpr const char *FROM = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  const int n = cells ? cells : static_cast<int>(s.size());
  for (int i = 0; i < n; i++) {
    const float cx = x + static_cast<float>(i) * (cell + 4);
    c.rounded(cx, y, cell, tall, 5, {18, 19, 21, 255});
    c.shade(cx, y, cell, tall / 2, {58, 60, 64, 255}, {34, 35, 39, 255});
    c.shade(cx, y + tall / 2, cell, tall / 2, {26, 27, 30, 255}, {14, 14, 17, 255});
    const float done = (age - static_cast<float>(seed) * .026f - static_cast<float>(i) * .016f) / .34f;
    char ch = i < static_cast<int>(s.size()) ? s[static_cast<size_t>(i)] : ' ';
    float fall = 0;
    if (done < 1) {
      ch = done < 0 ? ' ' : FROM[(static_cast<int>(m.time * 26) + i * 7 + seed * 13) % 36];
      fall = std::fabs(std::sin((m.time * 13 + static_cast<float>(i) * .7f + static_cast<float>(seed)) * 3.14159f));
    }
    if (ch != ' ') {
      const std::string one(1, ch);
      c.clip(cx, y, cell, tall / 2);
      c.text(one, cx + cell / 2, y + tall * .06f - fall * tall * .12f, tall * .94f, ink, true, 0, 1);
      c.unclip();
      c.clip(cx, y + tall / 2, cell, tall / 2);
      c.text(one, cx + cell / 2, y + tall * .06f, tall * .94f, mix(ink, {20, 20, 22, 255}, .18f), true, 0, 1);
      c.unclip();
      // The flap on its way down, catching the light.
      if (fall > .05f) c.shade(cx, y + tall / 2, cell, tall / 2 * fall, {150, 154, 158, 120}, {40, 42, 46, 30});
    }
    c.rect(cx, y + tall / 2 - 2, cell, 4, {5, 5, 7, 255});
    c.rect(cx, y, cell, 2, {190, 196, 200, 70});
  }
}

static const Worn flaps_look{Look{.name = "flaps", .title = "The departure board", .number = 2, .stiff = 230, .damp = 28,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink cream{238, 228, 202, 255}, amber{255, 184, 64, 255}, dim{154, 150, 138, 255}, red{232, 76, 56, 255};
    c.layer("flaps_hall", [&] {
      c.shade(0, 0, c.w, c.h, {16, 24, 28, 255}, {5, 7, 9, 255});
      // Arched windows far behind the board, and what light they let in.
      for (int i = 0; i < 7; i++) {
        const float x = 70 + static_cast<float>(i) * 290, w = 190, top = 90, bottom = 820;
        std::vector<Dot> arch{{x, bottom}, {x, top + w / 2}};
        for (int k = 0; k <= 20; k++) arch.push_back({x + w / 2 - std::cos(static_cast<float>(k) / 20 * 3.14159f) * w / 2, top + w / 2 - std::sin(static_cast<float>(k) / 20 * 3.14159f) * w / 2});
        arch.push_back({x + w, bottom});
        c.shape(arch, [&](Dot p) { return mix(Ink{96, 118, 124, 255}, {24, 34, 40, 255}, (p.y - 60) / 780); });
        for (int k = 1; k < 4; k++) c.rect(x + w * static_cast<float>(k) / 4 - 4, top + 20, 8, bottom - top, {10, 15, 18, 255});
        for (int k = 0; k < 7; k++) c.rect(x, top + 110 + static_cast<float>(k) * 105, w, 8, {10, 15, 18, 255});
        c.shade(x - 60, bottom, w + 120, 260, {120, 140, 146, 42}, {120, 140, 146, 0});
      }
      c.shade(0, 800, c.w, 280, {8, 10, 12, 60}, {3, 4, 6, 255});
      for (int i = 0; i < 900; i++) c.rect(share(i + 4) * c.w, 810 + share(i + 8) * 260, 26 + share(i) * 70, 2, {150, 170, 176, static_cast<unsigned char>(10 + share(i + 2) * 26)});
      // Hanging lamps.
      for (float x : {250.f, 690.f, 1230.f, 1670.f}) {
        c.rect(x - 2, 0, 4, 74, {20, 22, 24, 255});
        c.shape({{x - 58, 116}, {x + 58, 116}, {x + 22, 72}, {x - 22, 72}}, {28, 34, 36, 255});
        c.ellipse({x, 118}, 46, 10, {255, 214, 150, 255});
        c.shade(x - 180, 118, 360, 330, {255, 205, 130, 34}, {255, 205, 130, 0});
      }
    });
    const float x = 168, w = c.w - 336, y = 150, h = 782;
    c.shadow(x, y, w, h, 34, 180);
    c.rounded(x - 14, y - 14, w + 28, h + 28, 18, {52, 58, 62, 255});
    c.rounded(x, y, w, h, 10, {10, 11, 13, 255});
    c.shade(x, y, w, 190, {255, 255, 255, 18}, {255, 255, 255, 0});
    for (Dot p : {Dot{x + 22, y + 22}, {x + w - 22, y + 22}, {x + 22, y + h - 22}, {x + w - 22, y + h - 22}})
      c.circle(p, 9, {96, 102, 108, 255}), c.line({p.x - 6, p.y + 3}, {p.x + 6, p.y - 3}, 3, {30, 33, 37, 255});
    c.text("SUBWAY SPEEDRUN", x + 64, y + 38, 66, cream, true, 7);
    c.text(m.page == Menu::Main ? "DEPARTURES" : upper(Menu::page_name(m.page)), x + 68, y + 122, 32, amber, true, 11);
    // The clock over the board, in a brass ring.
    const Dot clock{x + w - 150, y + 92};
    c.circle(clock, 78, {150, 118, 66, 255}), c.circle(clock, 69, {238, 232, 214, 255});
    for (int i = 0; i < 60; i++) {
      const float a = static_cast<float>(i) / 60 * 6.28318f, r = i % 5 ? 58.f : 50.f;
      c.line({clock.x + std::sin(a) * r, clock.y - std::cos(a) * r}, {clock.x + std::sin(a) * 64, clock.y - std::cos(a) * 64}, i % 5 ? 2 : 5, {30, 30, 32, 255});
    }
    const float mins = 5 + std::fmod(m.time, 300.f) / 60;  // always just before the train
    auto hand = [&](float turns, float len, float thick, Ink colour) { c.line(clock, {clock.x + std::sin(turns * 6.28318f) * len, clock.y - std::cos(turns * 6.28318f) * len}, thick, colour); };
    hand((7 + mins / 60) / 12, 38, 9, {24, 24, 27, 255}), hand(mins / 60, 58, 6, {24, 24, 27, 255}), hand(std::fmod(m.time, 60.f) / 60, 62, 3, red);
    c.circle(clock, 7, {24, 24, 27, 255});
    c.rect(x + 56, y + 184, w - 112, 3, {90, 86, 72, 255});

    const float age = m.since_page();
    if (m.page == Menu::SeedPage) {
      c.text("YOUR SEED", c.w / 2, y + 250, 34, dim, true, 12, 1);
      const float cell = 104, all = 8 * (cell + 8) - 8;
      flaps(c, m, m.typed, c.w / 2 - all / 2, y + 318, cell, 150, amber, 2, age + 2, 8);
      c.text("LETTERS AND NUMBERS, UP TO EIGHT", c.w / 2, y + 520, 28, dim, false, 5, 1);
      for (int i = 0; i < 2; i++) {
        const float ry = y + 596 + static_cast<float>(i) * 92;
        if (i == m.at) c.rounded(x + 300, ry - 10, w - 600, 84, 8, {255, 184, 64, 26}), c.rounded_frame(x + 300, ry - 10, w - 600, 84, 8, 3, amber);
        flaps(c, m, upper(m.choices[static_cast<size_t>(i)].label), c.w / 2 - static_cast<float>(m.choices[static_cast<size_t>(i)].label.size()) * 25, ry, 46, 64, i == m.at ? amber : cream, i + 4, age);
        c.hit(i, x + 300, ry - 10, w - 600, 84);
      }
      return;
    }
    const float columns[] = {x + 64, x + 330, x + 470, x + w - 520, x + w - 356};
    const bool settings = m.page == Menu::Settings;
    const char *heads[] = {"TIME", "TRAIN", settings ? "SETTING" : "TO", settings ? "VALUE" : "TRACK", "REMARKS"};
    for (int i = 0; i < (settings ? 4 : 5); i++) c.text(heads[i], columns[i], y + 202, 27, {126, 122, 108, 255}, true, 5);
    const int showing = 7;
    const float row = 82, top = y + 252, first = m.scroll(showing);
    c.clip(x + 30, top - 8, w - 60, row * showing + 16);
    const float bar = top + (m.pos - first) * row;
    c.rounded(x + 38, bar - 8, w - 76, 80, 8, {255, 184, 64, 30});
    c.rounded_frame(x + 38, bar - 8, w - 76, 80, 8, 3, amber);
    static constexpr const char *TRAINS[] = {"L", "N", "Q", "4", "5", "6", "R", "W"};
    for (size_t i = 0; i < m.choices.size(); i++) {
      const Choice &ch = m.choices[i];
      const float ry = top + (static_cast<float>(i) - first) * row;
      if (ry < top - row || ry > top + row * showing) continue;
      const bool on = static_cast<int>(i) == m.at;
      const Ink ink = on ? amber : cream;
      const int seed = static_cast<int>(i);
      const std::string when = ch.kind == Choice::BestRow ? ch.value.substr(0, ch.value.find(46)) : ch.kind == Choice::Back ? "--:--" : std::format("7:{:02}", 5 + static_cast<int>(i) * 4);
      flaps(c, m, when, columns[0], ry, 42, 62, ink, seed, age, 5);
      if (ch.kind != Choice::Back) c.bullet(TRAINS[i % 8], {columns[1] + 52, ry + 31}, 31, on ? 1.f : .82f);
      std::string label = upper(ch.kind == Choice::BestRow ? ch.seed : ch.label);
      if (label.size() > 18) label = label.substr(0, 18);
      flaps(c, m, label, settings ? x + 430 : columns[2], ry, settings ? 33 : 46, 66, ink, seed + 2, age, static_cast<int>(label.size()));
      if (!settings) flaps(c, m, ch.kind == Choice::Back ? "  " : std::format("{:2}", 1 + (i * 3) % 9), columns[3], ry, 42, 62, ink, seed + 5, age, 2);
      std::string remark = settings ? upper(ch.value) : on ? "BOARDING" : ch.kind == Choice::BestRow ? upper(ch.medal) : ch.turns() ? upper(ch.value) : ch.kind == Choice::Today ? "EVERYBODY" : ch.kind == Choice::Continue ? "WAITING" : ch.kind == Choice::Back ? "" : "ON TIME";
      if (on && (ch.turns() || ch.kind == Choice::BestRow)) remark = upper(ch.kind == Choice::BestRow ? ch.medal : ch.value);
      if (remark.size() > 20) remark = remark.substr(0, 20);
      flaps(c, m, remark, settings ? x + w - 575 : columns[4], ry, settings ? 24 : 34, 58, on ? amber : ch.kind == Choice::BestRow ? cream : dim, seed + 8, age);
      c.hit(static_cast<int>(i), x + 38, ry - 8, w - 76, 80);
    }
    c.unclip();
    if (static_cast<int>(m.choices.size()) > showing) c.text(std::format("{} OF {}", m.at + 1, m.choices.size()), x + w - 64, y + h - 52, 27, dim, true, 4, 2);
    const std::string detail = m.here().detail.empty() ? (m.page == Menu::Best ? "Enter plays that seed again" : "Esc goes back") : m.here().detail;
    c.text(detail, x + 64, y + h - 54, 31, {190, 184, 166, 255}, false, 1);
    c.vignette(90, 260);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("flaps_row", .8f, .96f + .03f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick || n.kind == Noise::Back) s.once("flaps_board", .95f);
      else if (n.kind == Noise::Denied) s.once("flaps_row", .5f, .8f);
      else s.once("flaps_row", .65f, 1.2f);
    if (m.open) s.loop("flaps_hall", .16f);
  }}};

}  // namespace flaps_look

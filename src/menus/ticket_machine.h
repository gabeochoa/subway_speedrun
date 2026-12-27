#pragma once
// The big touch screen of the machine in the hall, from where you would stand in front of it. Chunky buttons,
// fingerprints, a glare across the glass, and a card that comes out of the slot when you pick something.
namespace ticket_machine_look {
using namespace menu;

static const Worn ticket_machine{Look{.name = "ticket_machine", .title = "The ticket machine", .number = 4, .stiff = 300, .damp = 34,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink steel{148, 154, 160, 255}, dark{38, 42, 48, 255}, blue{0, 82, 160, 255}, yellow{250, 190, 30, 255}, screen{226, 232, 236, 255}, ink{20, 28, 38, 255};
    c.layer("ticket_hall", [&] {
      c.shade(0, 0, c.w, c.h, {58, 64, 66, 255}, {18, 20, 22, 255});
      // Tile on the wall either side, the floor below, and the lights of the hall.
      for (int y = 0; y < 15; y++) for (int x = 0; x < 34; x++) {
        const float tx = static_cast<float>(x) * 60 + (y % 2 ? 30.f : 0), ty = static_cast<float>(y) * 46;
        c.rect(tx + 2, ty + 2, 56, 42, mix(Ink{196, 198, 188, 255}, {120, 126, 122, 255}, share(x * 31 + y * 7) * .45f + static_cast<float>(y) / 40));
      }
      c.rect(0, 250, c.w, 54, {28, 74, 82, 255});
      for (int x = 0; x < 48; x++) c.rect(x * 42.f + 3, 256, 36, 42, mix(Ink{36, 96, 104, 255}, {18, 58, 66, 255}, share(x * 13)));
      c.shade(0, 0, c.w, 700, {10, 14, 16, 150}, {10, 14, 16, 40});
      c.quad({{{0, 860}, {c.w, 860}, {c.w, c.h}, {0, c.h}}}, Ink{52, 50, 48, 255});
      for (int i = 0; i < 26; i++) c.line({static_cast<float>(i) * 86 - 300, 860}, {static_cast<float>(i) * 150 - 700, c.h}, 4, {30, 29, 28, 190});
      for (int i = 0; i < 6; i++) { const float y = 880 + std::pow(static_cast<float>(i), 1.7f) * 18; c.line({0, y}, {c.w, y}, 4, {30, 29, 28, 190}); }
      for (float x : {180.f, 1740.f}) {
        c.rect(x - 54, 0, 108, 900, {24, 66, 52, 255});
        c.shade_across(x - 54, 0, 108, 900, {10, 30, 24, 255}, {44, 104, 82, 255});
        for (int i = 0; i < 18; i++) c.circle({x - 38, 40 + static_cast<float>(i) * 50}, 6, {16, 44, 36, 255}), c.circle({x + 38, 40 + static_cast<float>(i) * 50}, 6, {16, 44, 36, 255});
      }
      for (float x : {420.f, 960.f, 1500.f}) c.ellipse({x, 30}, 250, 26, {255, 240, 205, 200}), c.shade(x - 300, 30, 600, 360, {255, 232, 190, 30}, {255, 232, 190, 0});
    });
    // The machine: a steel cabinet with a step at the bottom, seen a little from above.
    const float x = 330, w = 1260, top = 104;
    c.shadow(x, top, w, 930, 42, 170);
    c.quad({{{x, top}, {x + 74, top - 46}, {x + 74, 990}, {x, 1030}}}, Ink{92, 98, 106, 255});
    c.quad({{{x + w, top}, {x + w - 74, top - 46}, {x + w - 74, 990}, {x + w, 1030}}}, Ink{76, 82, 90, 255});
    c.quad({{{x + 74, top - 46}, {x + w - 74, top - 46}, {x + w, top}, {x, top}}}, Ink{178, 184, 190, 255});
    c.shade_across(x, top, w, 926, {132, 140, 148, 255}, {104, 112, 120, 255});
    c.layer("ticket_steel", [&] {
      for (int i = 0; i < 2600; i++) c.rect(x + share(i + 5) * w, top + share(i + 9) * 926, 30 + share(i) * 90, 1.4f, share(i + 2) > .5f ? Ink{220, 226, 232, 22} : Ink{50, 56, 64, 20});
    });
    // The lit sign on top.
    c.rounded(x + 54, top + 26, w - 108, 96, 10, {16, 18, 22, 255});
    c.rounded(x + 66, top + 36, w - 132, 76, 7, yellow);
    c.text("Subway Speedrun", x + 108, top + 48, 66, {24, 20, 10, 255}, true, -1.5f);
    float bx = x + w - 470;
    for (const char *letter : {"L", "N", "Q", "R", "W", "4", "5", "6"}) c.circle({bx, top + 74}, 28, {24,20,10,255}), c.bullet(letter, {bx, top + 74}, 24), bx += 58;
    // The screen, in its bezel.
    const float sx = x + 64, sy = top + 152, sw = 850, sh = 700;
    c.rounded(sx - 18, sy - 18, sw + 36, sh + 36, 22, {28, 31, 36, 255});
    c.rounded(sx, sy, sw, sh, 12, screen);
    c.clip(sx, sy, sw, sh);
    c.shade(sx, sy, sw, sh, {238, 243, 246, 255}, {202, 214, 222, 255});
    // Fingerprints and the glare of the hall across the glass.
    c.layer("ticket_glass", [&] {
      for (int i = 0; i < 90; i++) {
        const Dot p{sx + share(i + 41) * sw, sy + 120 + share(i + 43) * (sh - 140)};
        for (int k = 0; k < 5; k++) c.ring(p, 4 + static_cast<float>(k) * 4, 6 + static_cast<float>(k) * 4, {255,255,255,16}, share(i) * 180, share(i) * 180 + 220);
      }
      c.quad({{{sx + 90, sy + sh}, {sx + 430, sy}, {sx + 620, sy}, {sx + 330, sy + sh}}}, Ink{255,255,255,20});
      c.quad({{{sx + 380, sy + sh}, {sx + 690, sy}, {sx + 760, sy}, {sx + 470, sy + sh}}}, Ink{255,255,255,13});
    });
    c.rect(sx, sy, sw, 92, blue);
    c.text(m.page == Menu::Main ? "What would you like to do?" : m.page == Menu::SeedPage ? "Type your seed" : Menu::page_name(m.page), sx + 40, sy + 24, 48, {255,255,255,255}, true, -1);
    c.text("7:05", sx + sw - 40, sy + 20, 54, {255,255,255,255}, true, 0, 2);
    const float slide = (1 - ease_out(m.since_page() / .38f)) * 120 * (m.page == Menu::Main ? -1 : 1);
    if (m.page == Menu::SeedPage) {
      c.rounded(sx + 70 + slide, sy + 170, sw - 140, 150, 14, {255,255,255,255});
      c.rounded_frame(sx + 70 + slide, sy + 170, sw - 140, 150, 14, 5, blue);
      c.text(m.typed.empty() ? "________" : m.typed, sx + sw / 2 + slide, sy + 196, 104, m.typed.empty() ? Ink{170,180,188,255} : ink, true, 8, 1);
      c.text("Letters and numbers, up to eight", sx + sw / 2, sy + 350, 32, {90,104,116,255}, false, 0, 1);
    }
    const int showing = m.page == Menu::SeedPage ? 2 : 6;
    const float row = m.page == Menu::SeedPage ? 104 : 92, first = m.scroll(showing);
    const float list_top = sy + (m.page == Menu::SeedPage ? 430 : 132);
    static constexpr Ink COLOURS[] = {{0, 122, 184, 255}, {0, 150, 112, 255}, {238, 126, 34, 255}, {128, 66, 150, 255}, {70, 90, 120, 255}, {196, 60, 50, 255}};
    for (size_t i = 0; i < m.choices.size(); i++) {
      const Choice &ch = m.choices[i];
      const float y = list_top + (static_cast<float>(i) - first) * row;
      if (y < list_top - row || y > sy + sh) continue;
      const bool on = static_cast<int>(i) == m.at;
      const float press = on ? ease_out(m.since_move() / .16f) * 5 - 5 : 0;  // it goes in under your finger, then comes back
      const float bx2 = sx + 54 + slide, bw = sw - 108, bh = row - 16;
      const Ink face = ch.kind == Choice::Back ? Ink{236, 238, 240, 255} : COLOURS[i % 6];
      c.rounded(bx2, y + 8, bw, bh, 16, mix(face, {0,0,0,255}, .42f));
      c.rounded(bx2, y + press, bw, bh, 16, on ? face : mix(face, screen, .28f));
      c.shade(bx2 + 8, y + press + 4, bw - 16, bh * .46f, {255,255,255, static_cast<unsigned char>(on ? 86 : 52)}, {255,255,255,0});
      if (on) c.rounded_frame(bx2 - 6, y + press - 6, bw + 12, bh + 12, 20, 7, yellow);
      const Ink label_ink = ch.kind == Choice::Back ? ink : Ink{255,255,255,255};
      const std::string label = ch.kind == Choice::BestRow ? ch.seed : ch.label;
      c.text(label, bx2 + 42, y + press + bh / 2 - 30, c.fits(label, 50, 470), label_ink, true, -.5f);
      if (!ch.value.empty() && m.page != Menu::SeedPage) c.text(ch.kind == Choice::BestRow ? ch.value + "  " + ch.medal : ch.value, bx2 + bw - 40, y + press + bh / 2 - 22, 36, alpha(label_ink, .92f), true, 0, 2);
      if (ch.turns()) for (float d : {-1.f, 1.f}) c.shape({{bx2 + bw - 40 + d * 0, y + press + bh / 2}}, label_ink);
      c.hit(static_cast<int>(i), bx2, y, bw, bh + 8);
    }
    if (static_cast<int>(m.choices.size()) > showing) c.text(std::format("{} of {}", m.at + 1, m.choices.size()), sx + sw - 40, sy + sh - 48, 30, {90,104,116,255}, true, 0, 2);
    c.unclip();
    // The right hand side: card slot, coin slot, speaker, and the card that comes out.
    const float rx = sx + sw + 64, rw = x + w - rx - 54;
    c.rounded(rx, sy, rw, 250, 14, {64, 70, 78, 255});
    c.text("CARD", rx + rw / 2, sy + 24, 34, {210,216,222,255}, true, 6, 1);
    c.rounded(rx + 34, sy + 86, rw - 68, 22, 11, {12, 14, 18, 255});
    c.circle({rx + rw / 2, sy + 160}, 17, std::fmod(m.time, 1.6f) < 1.1f ? Ink{60, 220, 110, 255} : Ink{26, 80, 48, 255});
    c.text("tap or insert", rx + rw / 2, sy + 196, 26, {170,178,186,255}, false, 0, 1);
    c.rounded(rx, sy + 286, rw, 170, 14, {64, 70, 78, 255});
    for (int i = 0; i < 7; i++) for (int k = 0; k < 5; k++) c.circle({rx + 44 + static_cast<float>(k) * 36, sy + 326 + static_cast<float>(i) * 19}, 5, {24, 28, 34, 255});
    c.rounded(rx, sy + 492, rw, 208, 14, {52, 58, 66, 255});
    c.text("YOUR TRIP", rx + rw / 2, sy + 512, 28, {190,198,206,255}, true, 5, 1);
    c.rounded(rx + 28, sy + 562, rw - 56, 20, 10, {10, 12, 16, 255});
    // A HurryCard easing out of the slot, further the longer you rest on a choice.
    const float out_by = 26 + 74 * ease_out(m.since_move() / .8f);
    c.clip(rx, sy + 578, rw, 150);
    c.rounded(rx + 42, sy + 574 - 110 + out_by, rw - 84, 132, 10, yellow);
    c.rect(rx + 42, sy + 574 - 110 + out_by + 76, rw - 84, 34, dark);
    c.text("HurryCard", rx + 58, sy + 574 - 96 + out_by, 29, blue, true, -1);
    c.text("7:05", rx + rw - 62, sy + 574 - 26 + out_by, 32, {255,255,255,255}, true, 0, 2);
    c.unclip();
    c.rounded(x + 40, 958, w - 80, 58, 8, {62, 68, 76, 255});
    c.text("Touch a button, or use the keys.   Esc goes back.", c.w / 2, 972, 30, {198,206,214,255}, false, 1, 1);
    c.vignette(80, 280);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("ticket_touch", .8f, .95f + .04f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick) s.once("ticket_card", .95f);
      else if (n.kind == Noise::Back) s.once("ticket_touch", .7f, .82f);
      else if (n.kind == Noise::Denied) s.once("ticket_touch", .6f, .7f);
      else s.once("ticket_touch", .65f, 1.25f);
    if (m.open) s.loop("ticket_hum", .12f);
  }}};

}  // namespace ticket_machine_look

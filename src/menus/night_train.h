#pragma once
// You sit in a moving car at night. The choices are the cards over the windows, the tunnel lights run past
// outside, and the straps sway as the car goes.
namespace night_train_look {
using namespace menu;

static const Worn night_train{Look{.name = "night_train", .title = "A car at night", .number = 6, .station = true, .station_sound = .55f, .stiff = 62, .damp = 14,
  .camera = [](Game &g, Menu &m, View &v, Zones &seen) {
    // A seat in a real car, in whichever train is in the station. When it leaves, the station slides past.
    static int riding = -1;
    auto in = [&](int t) { return t >= 0 && g.trip.trains[static_cast<size_t>(t)].visit(g.trip.clock) && std::fabs(g.gone[static_cast<size_t>(t)]) < 160; };
    if (!in(riding)) { riding = -1; for (size_t t = 0; t < g.floor->trains.size(); t++) if (in(static_cast<int>(t))) { riding = static_cast<int>(t); break; } }
    if (riding < 0) riding = 0;
    const Berth &b = g.floor->trains[static_cast<size_t>(riding)];
    const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
    seen = g.floor->sees[static_cast<size_t>(b.zone)];
    const Stand at = b.car_at(std::min(2, b.cars - 1), car, g.gone[static_cast<size_t>(riding)]);
    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
    const float sway = std::sin(m.time * 1.7f) * .03f;
    const Spot eye = at.at.at(-.25f, 1.0f + m.pos * .3f), look = at.at.at(.75f, 15.0f + m.pos * .3f);
    v.cam.position = {eye.x + shift.x, at.y + 1.72f + sway, eye.z + shift.z};
    v.cam.target = {look.x + shift.x, at.y + 1.50f, look.z + shift.z};
    v.cam.up = {0, 1, 0}, v.cam.fovy = 82;
    v.aim();
  },
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink cream{132, 136, 132, 255}, steel{128, 138, 146, 255}, dark{24, 28, 34, 255}, seat{16, 54, 86, 255}, yellow{252, 204, 10, 255};
    const float sway = std::sin(m.time * .8f) * 5 + m.vel * 7, bob = std::sin(m.time * 2.3f) * 2.5f + std::sin(m.time * 7.1f) * 1.2f;
    c.shade(0, 0, c.w, 300, {4, 6, 12, 120}, {4, 6, 12, 0});
    // The strip map over the windows, with the game on it.
    c.rounded(c.w / 2 - 390, 196 + bob, 780, 70, 12, dark);
    c.text("SUBWAY SPEEDRUN", c.w / 2 - 350, 212 + bob, 42, {255, 190, 70, 255}, true, 5);
    c.text("7:05", c.w / 2 + 350, 208 + bob, 50, {255, 190, 70, 255}, true, 2, 2);
    // The cards. They slide along the car as you move, and the one over your seat is lit.
    static constexpr Ink POSTERS[] = {{0, 96, 160, 255}, {238, 150, 34, 255}, {0, 140, 104, 255}, {150, 66, 140, 255}, {54, 74, 110, 255}, {200, 62, 50, 255}};
    for (size_t i = 0; i < m.choices.size(); i++) {
      const Choice &ch = m.choices[i];
      const float x = c.w / 2 + (static_cast<float>(i) - m.pos) * 540 + sway, y = 262 + bob;
      if (x < -340 || x > c.w + 340) continue;
      const bool on = static_cast<int>(i) == m.at;
      const float near = clamp01(1 - std::fabs(m.pos - static_cast<float>(i)));
      const float w = 470 + near * 50, h = 250 + near * 34, cx = x - w / 2, cy = y - near * 18;
      c.shadow(cx, cy, w, h, 18, 150);
      c.rect(cx - 10, cy - 10, w + 20, h + 20, {70, 76, 84, 255});
      const Ink face = ch.kind == Choice::Back ? Ink{232, 230, 222, 255} : POSTERS[i % 6];
      c.shade(cx, cy, w, h, mix(face, {255,255,255,255}, .14f), mix(face, {0,0,0,255}, .18f));
      c.clip(cx, cy, w, h);
      // Each card has a picture of its own, drawn the way a car card is.
      if (i % 6 == 0) { c.circle({cx + w * .82f, cy + h * .78f}, 120, alpha(yellow, .9f)); for (int k = 0; k < 12; k++) c.line({cx + w * .82f, cy + h * .78f}, {cx + w * .82f + std::cos(static_cast<float>(k) * .52f) * 210, cy + h * .78f + std::sin(static_cast<float>(k) * .52f) * 210}, 10, alpha(yellow, .35f)); }
      else if (i % 6 == 1) for (int k = 0; k < 7; k++) c.ring({cx + w * .86f, cy + h}, 40 + static_cast<float>(k) * 34, 54 + static_cast<float>(k) * 34, alpha(Ink{255,255,255,255}, .28f));
      else if (i % 6 == 2) for (int k = 0; k < 9; k++) c.rect(cx + static_cast<float>(k) * 62, cy + h - 50 - share(k + 4) * 130, 44, 200, {10, 60, 52, 170});
      else if (i % 6 == 3) for (int k = 0; k < 5; k++) c.circle({cx + 70 + static_cast<float>(k) * 96, cy + h - 58}, 34, alpha(yellow, .8f));
      else if (i % 6 == 4) for (int k = 0; k < 12; k++) c.line({cx + static_cast<float>(k) * 48, cy + h}, {cx + static_cast<float>(k) * 48 + 160, cy}, 7, {255,255,255,60});
      else { c.rect(cx, cy + h - 76, w, 18, {255,255,255,200}); for (int k = 0; k < 6; k++) c.circle({cx + 60 + static_cast<float>(k) * 82, cy + h - 67}, 17, {255,255,255,230}); }
      const Ink ink = ch.kind == Choice::Back ? dark : Ink{255,255,255,255};
      const std::string label = ch.kind == Choice::BestRow ? ch.seed : ch.label;
      c.text(label, cx + 38, cy + 30, c.fits(label, 72, w - 70), ink, true, -1.5f);
      if (m.page == Menu::SeedPage && i == 0) c.text(m.typed.empty() ? "________" : m.typed, cx + 38, cy + 118, 72, ink, true, 5);
      else {
        const std::string detail = ch.detail.empty() ? (ch.kind == Choice::BestRow ? ch.medal : "") : ch.detail;
        c.text(detail, cx + 40, cy + 122, c.fits(detail, 32, w - 76, false), alpha(ink, .92f), false);
        if (!ch.value.empty()) c.text(ch.value, cx + 40, cy + h - 66, 44, ink, true, 0);
      }
      c.unclip();
      if (!on) c.rect(cx, cy, w, h, alpha(Ink{8, 12, 20, 255}, .58f - near * .3f));
      else c.frame(cx - 10, cy - 10, w + 20, h + 20, 5, yellow);
      c.hit(static_cast<int>(i), cx, cy, w, h);
    }
    c.text(m.page == Menu::SeedPage ? "Enter starts it      Esc goes back" : "Esc goes back", c.w / 2, 1026, 28, {190, 200, 210, 210}, false, 1, 1);
    c.vignette(110, 300);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("night_train_joint", .8f, .95f + .04f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick) s.once("night_train_chime", .95f);
      else if (n.kind == Noise::Back) s.once("night_train_joint", .7f, .84f);
      else s.once("menu_move", .5f, 1.1f);
    if (m.open) s.loop("night_train_rolling", .42f + std::min(.3f, std::fabs(m.vel) * .2f), .5f, 1 + std::fabs(m.vel) * .12f);
  }}};

}  // namespace night_train_look

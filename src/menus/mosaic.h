#pragma once
// The menu as the tablets set into the station wall: cream letters, big, on a tablet so dark it is nearly
// black, with all the ornament kept out in the border and the band along the top of the wall. That is how the
// real ones stay readable from across a platform, and it is the whole point of this look. The letters are made
// of small tiles, so fine seams cross them, but the seams are faint and the letters are bigger than the plain
// signs have them, and nothing else is allowed to get in their way.
namespace mosaic_look {
using namespace menu;

static const Worn mosaic{Look{.name = "mosaic", .title = "The tiled wall", .number = 7, .stiff = 230, .damp = 29,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink deep{8, 27, 25, 255}, cream{250, 246, 232, 255}, slab{246, 238, 218, 255};
    const Ink buff{192, 168, 114, 255}, wine{142, 54, 44, 255}, teal{14, 56, 60, 255}, ink{20, 34, 32, 255};
    c.layer("mosaic_wall", [&] {
      // Glazed brick in running bond, every one its own shade, and none of it shouting.
      for (int y = 0; y < 19; y++)
        for (int x = -1; x < 18; x++) {
          const float tx = static_cast<float>(x) * 122 + (y % 2 ? 61 : 0), ty = static_cast<float>(y) * 61;
          c.rect(tx, ty, 122, 61, {172, 166, 148, 255});
          c.rect(tx + 1.5f, ty + 1.5f, 119, 58, mix(Ink{234, 228, 208, 255}, {208, 202, 180, 255}, share(x * 37 + y * 101) * .75f));
          c.rect(tx + 1.5f, ty + 1.5f, 119, 4, {255, 252, 240, 70});
        }
      // The mosaic band along the top of the wall and the one at the floor, well away from the words.
      for (float by : {0.f, c.h - 48}) {
        c.rect(0, by, c.w, 48, teal);
        for (int i = 0; i < 24; i++) {
          const float x = static_cast<float>(i) * 96 + 48;
          c.shape({{x, by + 7}, {x + 26, by + 24}, {x, by + 41}, {x - 26, by + 24}}, i % 2 ? buff : wine);
          c.circle({x, by + 24}, 7, cream), c.circle({x, by + 24}, 3.5f, teal);
          c.rect(x + 42, by + 18, 12, 12, cream), c.rect(x + 45, by + 21, 6, 6, teal);
        }
        for (float x = 0; x < c.w; x += 12) c.rect(x, by, 1.2f, 48, {0, 0, 0, 70});
        for (float y = by; y < by + 48; y += 12) c.rect(0, y, c.w, 1.2f, {0, 0, 0, 70});
        c.rect(0, by ? by - 6 : by + 48, c.w, 6, buff);
      }
      // Riveted columns in front of the wall, when the window is wide enough to spare them.
      if (c.w >= 1700)
        for (float x : {64.f, c.w - 172}) {
          c.rect(x + 12, 0, 108, c.h, {0, 0, 0, 55});
          c.rect(x, 0, 108, c.h, {26, 58, 52, 255}), c.rect(x + 16, 0, 76, c.h, {19, 46, 42, 255});
          c.rect(x, 0, 7, c.h, {52, 86, 78, 255}), c.rect(x + 101, 0, 7, c.h, {12, 32, 29, 255});
          for (float y = 30; y < c.h; y += 76)
            for (float rx : {x + 8, x + 100}) c.circle({rx, y}, 6, {58, 92, 84, 255}), c.circle({rx - 1.5f, y - 1.5f}, 2.5f, {110, 142, 130, 255});
          for (float y : {118.f, c.h - 150}) c.rect(x - 10, y, 128, 30, {30, 64, 57, 255}), c.rect(x - 10, y, 128, 5, {66, 100, 92, 255});
        }
      c.shade(0, 0, c.w, 220, {36, 44, 44, 55}, {36, 44, 44, 0});
      c.shade(0, c.h - 220, c.w, 220, {30, 36, 36, 0}, {30, 36, 36, 75});
    });

    // A tablet: a buff and wine border, then plain dark ground with nothing in it but the words.
    auto tablet = [&](float x, float y, float w, float h) {
      c.shadow(x, y, w, h, 16, 95);
      c.rect(x - 15, y - 15, w + 30, h + 30, buff);
      c.rect(x - 8, y - 8, w + 16, h + 16, wine);
      c.rect(x, y, w, h, deep);
      for (Dot p : {Dot{x - 15, y - 15}, {x + w, y - 15}, {x - 15, y + h}, {x + w, y + h}}) c.rect(p.x, p.y, 15, 15, teal), c.rect(p.x + 4, p.y + 4, 7, 7, cream);
      // A few tiles in the ground catch the light differently from their neighbours.
      for (float ty = y; ty < y + h - 11; ty += 12)
        for (float tx = x; tx < x + w - 11; tx += 12)
          if (const float s = share(static_cast<int>(tx * 3 + ty * 17)); s > .86f)
            c.rect(tx, ty, 12, 12, s > .92f ? Ink{255, 250, 230, 8} : Ink{0, 0, 0, 16});
    };
    // The seams go on last and only over the tablet: 12 to a tile, a hair of grout, faint. On the dark ground
    // they all but vanish, and across a cream letter they cut it into the little tiles it is really made of.
    auto seams = [&](float x, float y, float w, float h) {
      for (float tx = x + 12; tx < x + w; tx += 12) c.rect(tx, y, 1.2f, h, {0, 0, 0, 44});
      for (float ty = y + 12; ty < y + h; ty += 12) c.rect(x, ty, w, 1.2f, {0, 0, 0, 44});
    };

    const float w = std::min(1240.f, c.w - 180), x = c.w / 2 - w / 2;
    const float in = ease_out(m.since_page() / .32f), rise = (1 - in) * 16;
    // The name tablet. On the other pages it carries the page, the way a tablet says DOWNTOWN TRAINS.
    tablet(x, 66, w, 122);
    c.frame(x + 12, 78, w - 24, 98, 3, alpha(cream, .8f));
    const std::string name = m.page == Menu::Main ? "SUBWAY SPEEDRUN" : upper(Menu::page_name(m.page));
    const float name_size = c.fits(name, 86, w - 220, true, 5);
    c.text(name, c.w / 2, 127 - name_size * .58f, name_size, cream, true, 5, 1);
    for (float dx : {x + 52, x + w - 52}) c.shape({{dx, 103}, {dx + 18, 127}, {dx, 151}, {dx - 18, 127}}, buff), c.circle({dx, 127}, 6, wine);
    seams(x, 66, w, 122);

    float top = 216 + rise;
    if (m.page == Menu::SeedPage) {
      tablet(x, top, w, 252);
      c.text("Type a seed", x + 56, top + 34, 44, cream);
      const std::string shown = m.typed.empty() ? "--------" : m.typed;
      c.text(shown, x + 52, top + 102, 126, m.typed.empty() ? Ink{150, 156, 146, 255} : cream, true, 8);
      if (!m.typed.empty()) c.rect(x + 66 + c.wide(m.typed, 126, true, 8), top + 122, 8, 94, alpha(buff, .4f + .6f * std::fabs(std::sin(m.time * 2.4f))));
      seams(x, top, w, 252);
      top += 284;
    }

    const bool main = m.page == Menu::Main;
    const int showing = main ? static_cast<int>(m.choices.size()) : std::min(7, std::max(1, static_cast<int>(m.choices.size())));
    const float row = main ? std::min(94.f, 660 / std::max(1.f, static_cast<float>(m.choices.size()))) : 94, first = m.scroll(showing), tall = row * static_cast<float>(showing);
    tablet(x, top, w, tall);
    c.clip(x, top, w, tall);
    // The one you are on is a cream slab laid into the tablet, with dark letters on it. It rides the spring, so
    // the keys answer the same frame and the slab catches up behind them.
    const float bar = top + (m.pos - first) * row;
    c.rect(x + 12, bar + 7, w - 24, row - 14, slab);
    c.frame(x + 12, bar + 7, w - 24, row - 14, 4, buff);
    c.shape({{x + 44, bar + row / 2 - 15}, {x + 60, bar + row / 2}, {x + 44, bar + row / 2 + 15}, {x + 28, bar + row / 2}}, wine);
    for (size_t i = 0; i < m.choices.size(); i++) {
      const Choice &ch = m.choices[i];
      const float y = top + (static_cast<float>(i) - first) * row, mid = y + row / 2;
      if (y + row < top || y > top + tall) continue;
      if (i) c.rect(x + 36, y, w - 72, 2, {250, 246, 232, 40});
      const float near = clamp01(1.15f - std::fabs(m.pos - static_cast<float>(i)) * 1.9f);
      const Ink letters = mix(cream, deep, near);
      const float label_size = c.fits(ch.label, main ? std::min(66.f, row * .82f) : 54.f, w - 540);
      c.text(ch.label, x + 82, mid - label_size * .58f, label_size, letters, true, -.5f);
      if (ch.kind == Choice::BestRow) {
        // Seed, station, medal and time each get a column of their own, all of them full strength.
        const Ink medal = ch.medal == "Gold" || ch.medal == "Top time" ? Ink{232, 178, 44, 255} : ch.medal == "Silver" ? Ink{186, 196, 204, 255} : ch.medal == "Bronze" ? Ink{205, 128, 72, 255} : Ink{140, 144, 140, 255};
        c.text(ch.station, x + 410, mid - 24, 42, letters);
        c.circle({x + w - 510, mid}, 13, medal);
        c.text(ch.medal, x + w - 480, mid - 24, 42, letters);
        c.text(ch.value, x + w - 48, mid - 31, 54, letters, true, 0, 2);
      } else {
        if (!ch.station.empty()) c.text(ch.station, x + 82 + c.wide(ch.label, label_size, true, -.5f) + 28, mid - 23, 40, letters);
        if (ch.turns()) {
          const float size = c.fits(ch.value, 50, 420), vx = x + w - 92;
          c.text(ch.value, vx, mid - size * .58f, size, letters, true, 0, 2);
          const float left = vx - c.wide(ch.value, size) - 30;
          c.shape({{left - 20, mid}, {left, mid - 15}, {left, mid + 15}}, letters);
          c.shape({{x + w - 42, mid}, {x + w - 62, mid - 15}, {x + w - 62, mid + 15}}, letters);
        } else if (!ch.value.empty() && m.page != Menu::SeedPage)
          c.text(ch.value, x + w - 48, mid - 27, ch.kind == Choice::Today ? 44.f : 50.f, letters, true, 0, 2);
      }
      c.hit(static_cast<int>(i), x, y, w, row);
    }
    c.unclip();
    seams(x, top, w, tall);
    // Light sweeps across the new tablet once. It never covers a word, and at rest there is nothing moving.
    if (m.since_page() < .55f) {
      const float sx = x - 260 + ease_out(m.since_page() / .55f) * (w + 520);
      c.clip(x, top, w, tall);
      c.shape({{sx, top}, {sx + 150, top}, {sx + 60, top + tall}, {sx - 90, top + tall}}, {255, 244, 210, 22});
      c.unclip();
    }
    if (static_cast<int>(m.choices.size()) > showing) {
      const float track = tall - 24, thumb = std::max(48.f, track * static_cast<float>(showing) / static_cast<float>(m.choices.size()));
      c.rect(x + w + 34, top + 12, 10, track, {150, 146, 130, 255});
      c.rect(x + w + 32, top + 12 + (track - thumb) * first / std::max(1.f, static_cast<float>(m.choices.size() - showing)), 14, thumb, teal);
    }

    // What the one you are on is, in a tablet of its own, in the same letters as everything else.
    const float dy = top + tall + 28;
    const std::string detail = !m.here().detail.empty() ? m.here().detail : m.page == Menu::Best ? "Enter plays that seed again" : "Esc goes back";
    tablet(x, dy, w, 76);
    c.shape({{x + 44, dy + 24}, {x + 58, dy + 38}, {x + 44, dy + 52}, {x + 30, dy + 38}}, buff);
    c.text(detail, x + 82, dy + 38 - c.fits(detail, 38, w - 140) * .58f, c.fits(detail, 38, w - 140), cream);
    seams(x, dy, w, 76);

    const std::string hint = m.page == Menu::SeedPage ? "Enter starts it    Esc goes back" : m.page == Menu::Settings ? "Up and down choose    Left and right change it    Esc goes back" : "Up and down choose    Enter picks    Esc goes back";
    c.text(hint, x - 8, dy + 90, 30, ink);
    if (static_cast<int>(m.choices.size()) > showing) c.text(std::format("{} of {}", m.at + 1, m.choices.size()), x + w + 44, dy + 90, 30, ink, true, 0, 2);
    c.vignette(46, 240);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("mosaic_tile", .8f, .92f + .06f * static_cast<float>(n.at % 5));
      else if (n.kind == Noise::Pick || n.kind == Noise::Back) s.once("mosaic_wave", .95f);
      else s.once("mosaic_tile", .6f, 1.25f);
  }}};

}  // namespace mosaic_look

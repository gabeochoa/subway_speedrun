#pragma once
// Up a long flight to the street. Every choice is painted on a riser, and moving walks you up to the one you
// are on, with the daylight getting closer.
namespace stairs_look {
using namespace menu;

static const Worn stairs{Look{.name = "stairs", .title = "The stairs to the street", .number = 8, .stiff = 52, .damp = 13,
  .draw = [](Game &, Menu &m, Canvas &c) {
    const Ink concrete{150, 148, 142, 255}, worn{196, 192, 180, 255}, dark{28, 30, 34, 255}, teal{18, 92, 102, 255}, yellow{252, 204, 10, 255};
    const float bob = std::sin(m.pos * 12.566f) * 7 * clamp01(std::fabs(m.vel) * 2) + std::sin(m.time * .9f) * 2;
    const float horizon = 548 + bob;
    struct P { float x, y, z; };
    auto put = [&](P p) { const float z = std::max(.4f, p.z); return Dot{c.w / 2 + p.x / z * 980, horizon - (p.y - 1.65f) / z * 980}; };
    const float wide = 2.55f;
    auto step_z = [&](float k) { return 4.4f + (k - m.pos * 2) * .92f; };
    auto step_y = [&](float k) { return .55f + (k - m.pos * 2) * .40f; };
    const float far_z = step_z(m.pos * 2 + 15), far_y = step_y(m.pos * 2 + 15);
    c.rect(0, 0, c.w, c.h, {24, 28, 32, 255});
    // The street at the top: daylight, buildings, and people going past the railings.
    {
      const Dot tl = put({-wide - .5f, far_y + 4.6f, far_z}), br = put({wide + .5f, far_y - .2f, far_z});
      c.shade(tl.x, tl.y, br.x - tl.x, br.y - tl.y, {196, 220, 238, 255}, {250, 240, 210, 255});
      for (int i = 0; i < 9; i++) {
        const float x = tl.x + (br.x - tl.x) * static_cast<float>(i) / 9, h = (br.y - tl.y) * (.34f + share(i * 7) * .34f);
        c.rect(x, br.y - h, (br.x - tl.x) / 9 - 5, h, mix(Ink{92, 108, 128, 255}, {150, 168, 188, 255}, share(i)));
        for (int k = 0; k < 18; k++) if (share(i * 31 + k) > .45f) c.rect(x + 8 + share(k + i) * ((br.x - tl.x) / 9 - 24), br.y - h + 10 + share(k * 3) * (h - 24), 7, 10, {230, 240, 250, 200});
      }
      c.circle({(tl.x + br.x) / 2 + 190, tl.y + 66}, 52, {255, 246, 210, 255});
      for (int i = 0; i < 6; i++) {
        const float at = std::fmod(share(i * 13) * 1.6f + m.time * .055f * (i % 2 ? 1 : -1), 1.6f);
        const float x = tl.x + (br.x - tl.x) * (at < 0 ? at + 1.6f : at) / 1.6f, y = br.y - 8, s = (br.y - tl.y) * .16f;
        c.circle({x, y - s}, s * .16f, {34, 40, 50, 230});
        c.rounded(x - s * .13f, y - s * .86f, s * .26f, s * .55f, s * .1f, {34, 40, 50, 230});
        const float stride = std::sin(m.time * 7 + static_cast<float>(i) * 2) * s * .16f;
        c.line({x, y - s * .34f}, {x + stride, y}, 6, {34, 40, 50, 230}), c.line({x, y - s * .34f}, {x - stride, y}, 6, {34, 40, 50, 230});
      }
      // The green entrance sign over the opening.
      const float sw = (br.x - tl.x) * .76f;
      c.rounded(c.w / 2 - sw / 2, tl.y - 18, sw, 86, 14, {14, 66, 48, 255});
      c.text("Subway Speedrun", c.w / 2, tl.y - 4, c.fits("Subway Speedrun", 62, sw - 50), {245, 248, 240, 255}, true, -1, 1);
    }
    // Walls either side, tiled, with the light falling down them.
    for (float side : {-1.f, 1.f}) {
      const std::array<Dot, 4> wall{{put({side * wide, -1.2f, 1.2f}), put({side * wide, far_y - .4f, far_z}), put({side * wide, far_y + 4.6f, far_z}), put({side * wide, 4.4f, 1.2f})}};
      c.quad(wall, side < 0 ? std::array<Ink,4>{Ink{104,112,112,255},Ink{176,178,168,255},Ink{210,210,198,255},Ink{44,50,54,255}} : std::array<Ink,4>{Ink{88,96,100,255},Ink{148,152,146,255},Ink{188,190,180,255},Ink{34,40,44,255}});
      for (int i = 0; i < 30; i++) {
        const float z = 1.4f + static_cast<float>(i) * .62f, base = .55f + (z - 4.4f) / .92f * .40f;
        c.line(put({side * wide, base - .5f, z}), put({side * wide, base + 4.2f, z}), 3, {40, 46, 48, 130});
      }
      for (int i = 0; i < 12; i++) {
        const float up = static_cast<float>(i) * .42f - .3f;
        c.line(put({side * wide, up, 1.2f}), put({side * wide, far_y + up + .4f, far_z}), 3, {40, 46, 48, 110});
      }
      // A band of teal tile, and a mosaic number on it.
      c.quad({{put({side * (wide - .01f), 2.2f, 1.2f}), put({side * (wide - .01f), far_y + 2.6f, far_z}), put({side * (wide - .01f), far_y + 3.1f, far_z}), put({side * (wide - .01f), 2.7f, 1.2f})}}, teal);
    }
    c.quad({{put({-wide, 4.4f, 1.2f}), put({wide, 4.4f, 1.2f}), put({wide, far_y + 4.6f, far_z}), put({-wide, far_y + 4.6f, far_z})}}, Ink{30, 34, 38, 255});
    // The steps, far to near. The ones with no choice on them are just worn concrete.
    for (int k = static_cast<int>(std::ceil(m.pos * 2)) + 15; k >= static_cast<int>(std::floor(m.pos * 2)) - 5; k--) {
      const float z = step_z(static_cast<float>(k)), y = step_y(static_cast<float>(k));
      if (z < .7f) continue;
      const float light = std::clamp(.25f + (z - 3) / 15, 0.f, 1.f);
      const bool has = k >= 0 && k % 2 == 0 && k / 2 < static_cast<int>(m.choices.size());
      const bool on = has && k / 2 == m.at;
      // Tread, then the nosing, then the riser facing you.
      c.quad({{put({-wide, y + .40f, z}), put({wide, y + .40f, z}), put({wide, y + .40f, z + .92f}), put({-wide, y + .40f, z + .92f})}},
             {mix(Ink{168,166,158,255}, worn, light), mix(Ink{168,166,158,255}, worn, light), mix(Ink{196,192,180,255}, {226,222,208,255}, light), mix(Ink{196,192,180,255}, {226,222,208,255}, light)});
      c.quad({{put({-wide, y + .40f, z}), put({wide, y + .40f, z}), put({wide, y + .34f, z}), put({-wide, y + .34f, z})}}, on ? yellow : Ink{52, 54, 56, 255});
      const Ink face = on ? Ink{18, 74, 86, 255} : mix(Ink{126,128,126,255}, concrete, light * .8f);
      c.quad({{put({-wide, y + .34f, z}), put({wide, y + .34f, z}), put({wide, y, z}), put({-wide, y, z})}},
             {mix(face, {255,255,255,255}, .10f), mix(face, {255,255,255,255}, .10f), mix(face, {0,0,0,255}, .16f), mix(face, {0,0,0,255}, .16f)});
      for (int i = 0; i < 22; i++) {
        const float sx = -wide + share(k * 41 + i) * wide * 2;
        const Dot q = put({sx, y + .04f + share(i + k) * .28f, z - .01f});
        c.ellipse(q, 16 / z * 3, 5 / z * 3, {30, 30, 32, 70});
      }
      if (!has) continue;
      const Choice &ch = m.choices[static_cast<size_t>(k / 2)];
      const std::string label = upper(ch.kind == Choice::BestRow ? ch.seed : ch.label);
      const float fits = std::min(.27f, 3.6f / std::max(1.f, c.capitals(label, true, .04f)));
      const float all = c.capitals(label, true, .04f) * fits;
      c.warp(label, on ? Ink{255, 244, 210, 255} : alpha(Ink{238, 236, 228, 255}, .55f + light * .4f), true, [&](float letters, float up) {
        return put({-all / 2 + letters * fits, y + .055f + up * fits, z - .015f});
      }, .04f, 4);
      const Dot tl = put({-wide, y + .4f, z}), br = put({wide, y, z});
      c.hit(k / 2, tl.x, tl.y, br.x - tl.x, std::max(26.f, br.y - tl.y));
    }
    // Handrails, with the light on top of them.
    for (float side : {-1.f, 1.f}) {
      Dot was{};
      for (int i = 0; i <= 40; i++) {
        const float z = 1.1f + static_cast<float>(i) / 40 * (far_z - 1.1f), y = .55f + (z - 4.4f) / .92f * .40f + 1.15f;
        const Dot q = put({side * (wide - .28f), y, z});
        if (i) c.line(was, q, 13, {36, 44, 50, 255}), c.line({was.x, was.y - 4}, {q.x, q.y - 4}, 5, {190, 205, 214, 255});
        was = q;
        if (i % 4 == 0) c.line(q, put({side * (wide - .28f), y - 1.15f, z}), 7, {36, 44, 50, 255});
      }
    }
    // Daylight spilling down, and what the step you are on is for.
    c.shade(0, 0, c.w, 520, {255, 242, 200, 54}, {255, 242, 200, 0});
    const Choice &ch = m.here();
    const std::string line = m.page == Menu::SeedPage ? (m.typed.empty() ? "Type a seed" : m.typed) : (ch.detail.empty() ? (m.page == Menu::Best ? "Enter plays that seed again" : "Esc goes back") : ch.detail) + (ch.value.empty() || m.page == Menu::SeedPage ? "" : "      " + (ch.kind == Choice::BestRow ? ch.value + "  " + ch.medal : ch.value));
    const float line_w = c.wide(line, 38, m.page == Menu::SeedPage && !m.typed.empty(), 2) + 120;
    c.rounded(c.w / 2 - line_w / 2, 984, line_w, 68, 10, {12, 14, 18, 225});
    c.text(line, c.w / 2, 1000, 38, {240, 242, 238, 255}, m.page == Menu::SeedPage && !m.typed.empty(), 2, 1);
    c.vignette(96, 300);
  },
  .sound = [](Game &, Menu &m, Sounds &s, float) {
    for (const Noise &n : m.noises)
      if (n.kind == Noise::Move) s.once("stairs_step", .9f, .94f + .05f * static_cast<float>(n.at % 4));
      else if (n.kind == Noise::Pick) s.once("stairs_street", .95f);
      else if (n.kind == Noise::Back) s.once("stairs_step", .8f, .85f);
      else s.once("stairs_step", .55f, 1.2f);
    if (m.open) s.loop("stairs_hall", .2f);
  }}};

}  // namespace stairs_look

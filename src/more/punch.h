#pragma once
// The dark edge of being punched, and nothing else. The swing itself is in the crowd,
// because a tape has to be able to play it again.

namespace punch_edge {

inline Idea idea{{
    .name = "punch",
    .about = "bump the same person three times and they swing",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          for (size_t i = 0; i < g.crowd.x.size(); i++) if (g.crowd.anger[i] > 0) {
            const float dx = g.crowd.x[i] - g.you.x, dz = g.crowd.z[i] - g.you.z, fwd = dx * std::sin(g.you.yaw) + dz * std::cos(g.you.yaw);
            if (fwd > .5f && fwd < 8) {
              static const char *lines[] = {"Hey! I'm walking here!", "Watch it, pal!", "You kidding me?", "Three times? Really?", "Where you going in such a hurry?"};
              const char *line = lines[(g.crowd.dice[i] + static_cast<unsigned>(g.trip.clock / 2.5f)) % 5];
              const float side = dx * std::cos(g.you.yaw) - dz * std::sin(g.you.yaw), x = w / 2 + side / fwd * w * .55f, y = high * .28f, wide = h.wide(h.bold, line, 30) + 36;
              h.box(x - wide / 2, y, wide, 58, {0,0,0,220}); h.write(h.bold, line, x - wide / 2 + 18, y + 14, 30, Hud::CHALK);
            }
            break;
          }
          const float t = g.you.since_punch;
          if (t > .8f) return;
          const float k = std::exp(-t * 4.5f);
          for (int i = 0; i < 7; i++) {
            const float f = static_cast<float>(i) / 7, a = 190 * k * (1 - f) * (1 - f);
            const raylib::Color c{5, 4, 6, static_cast<unsigned char>(a)};
            const float x = w * .20f * f, y = high * .24f * f;
            h.box(x, 0, w - 2 * x, high * .035f, c), h.box(x, high - high * .035f - y * .15f, w - 2 * x, high * .035f, c);
            h.box(0, y, w * .028f + x * .15f, high - 2 * y, c), h.box(w - w * .028f - x * .15f, y, w * .028f + x * .15f, high - 2 * y, c);
          }
        },
}};

}  // namespace punch_edge

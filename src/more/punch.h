#pragma once
// The dark edge of being punched, and nothing else. The swing itself is in the crowd,
// because a tape has to be able to play it again.

namespace punch_edge {

inline Idea idea{{
    .name = "punch",
    .about = "bump the same person three times and they swing",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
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

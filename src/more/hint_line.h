#pragma once
// A soft line on the floor for the next stretch, only for somebody who asked for help. It runs
// a little way ahead and no further, so it gets you to the next sign instead of replacing them.

namespace hint_line {

inline Idea idea{{
    .name = "hint_line",
    .about = "a soft line on the floor for the next stretch",
    .things =
        [](Game &g, const View &, const Zones &) {
          if (g.trip.state != Trip::WALKING || g.watching) return;
          const FloorPlan &f = *g.floor;
          float x = g.you.x, z = g.you.z;
          for (int i = 0; i < 26; i++) {
            const size_t cell = static_cast<size_t>(f.cell(x, z));
            const uint8_t way = f.way(g.trip.to * f.tastes, cell);
            if (way == FloorPlan::STUCK || f.left(g.trip.to * f.tastes, cell) < 1) return;
            const float a = static_cast<float>(way) / 254.f * 2 * PI_F;
            x += std::sin(a) * .75f, z += std::cos(a) * .75f;
            if (const uint8_t hop = f.hop_at(static_cast<size_t>(f.cell(x, z)), g.crowd.doors)) x += f.hops[hop].x, z += f.hops[hop].z;
            if (!f.walkable(x, z) || i < 2) continue;
            const Spot to = f.shift[f.zone[static_cast<size_t>(f.cell(x, z))]];
            const float fade = 1 - static_cast<float>(i) / 30;
            g.sprites.add({x + to.x, f.height(x, z) + .12f, z + to.z}, .2f, {.2f, 1.6f, 1.3f, .5f * fade, 1}, Sprites::DISC, .35f);
          }
        },
    .usual = 0,
}};

}  // namespace hint_line

#pragma once
// Y says excuse me. Whoever is right in front takes half a step aside, once, the way people do
// when somebody asks instead of pushing.

namespace polite_nudge {

std::set<int> asked;
float said_until = -9;

inline Idea idea{{
    .name = "polite_nudge",
    .about = "Y says excuse me",
    .start = [](Game &) { asked.clear(), said_until = -9; },
    .keys =
        [](Game &g) {
          if (!graphics::is_key_pressed(raylib::KEY_Y) || g.trip.state != Trip::WALKING) return;
          const float fx = std::sin(g.you.yaw), fz = std::cos(g.you.yaw);
          int best = -1;
          float near = 1.6f;
          for (int i = 0; i < g.crowd.count(); i++) {
            const float dx = g.crowd.x[size_t(i)] - g.you.x, dz = g.crowd.z[size_t(i)] - g.you.z, ahead = dx * fx + dz * fz, side = std::fabs(-dx * fz + dz * fx);
            if (ahead > .2f && ahead < near && side < .7f && !asked.contains(i)) best = i, near = ahead;
          }
          said_until = g.trip.lasted() + 1.4f;
          if (best < 0) return;
          asked.insert(best);
          const size_t i = size_t(best);
          for (float side : {.55f, -.55f}) {
            const float x = g.crowd.x[i] - fz * side, z = g.crowd.z[i] + fx * side;
            if (g.floor->walkable(x, z)) { g.crowd.x[i] = x, g.crowd.z[i] = z; return; }
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.lasted() > said_until) return;
          const char *words = "\"Excuse me\"";
          const float wide = h.wide(h.plain, words, 34) + 56;
          h.box(w / 2 - wide / 2, high - 160, wide, 76, Hud::BOARD);
          h.write(h.plain, words, w / 2 - wide / 2 + 28, high - 140, 34, Hud::CHALK);
        },
}};

}  // namespace polite_nudge

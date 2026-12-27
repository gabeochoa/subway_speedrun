#pragma once
// A hard bump makes the picture swim for a moment, the way your eyes do. The game already takes your legs away for
// a few seconds; this is what that feels like from inside.

static Idea bump_swims_idea{{
    .name = "bump_swims",
    .about = "The picture swims after a hard bump",
    .camera =
        [](Game &g, View &v, Zones &) {
          const float s = g.you.since_hit;
          if (s > 1.6f) return;
          const float hold = std::exp(-s * 2.2f) * std::clamp(s * 9, 0.f, 1.f);
          v.cam.fovy += std::sin(s * 9.5f) * 7 * hold;
          v.cam.target.y += std::sin(s * 7.2f + 1) * .055f * hold;
          v.cam.position.y += std::sin(s * 5.8f) * .03f * hold;
          const float roll = g.you.hit_side * std::sin(s * 6.4f) * .09f * hold;
          v.cam.up.x += roll * std::cos(g.you.yaw), v.cam.up.z -= roll * std::sin(g.you.yaw);
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (g.you.since_hit < 1.6f) g.film.shutter = .55f + .55f * std::exp(-g.you.since_hit * 2.2f);
        },
    .usual = 0,
}};

#pragma once
// Nobody in real footage floats. A soft dark pool under each person, tighter where the feet are, is the
// cheapest grounding there is, and it follows the crowd the camera can already see.

static Idea contact_shadows_idea{{
    .name = "contact_shadows",
    .about = "Shadows under people", .part = true,
    .things =
        [](Game &g, const View &v, const Zones &) {
          for (const auto &s : g.view.close_up()) {
            const raylib::Vector3 at{s.x + s.sx, s.y + .025f, s.z + s.sz};
            if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 30) continue;
            for (const auto &[r, a] : {std::pair{.42f, .20f}, std::pair{.26f, .30f}, std::pair{.15f, .34f}})
              g.sprites.quad({raylib::Vector3{at.x - r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z - r}, raylib::Vector3{at.x + r, at.y, at.z + r}, raylib::Vector3{at.x - r, at.y, at.z + r}}, {.012f, .010f, .009f, a, 0}, Sprites::SOFT);
          }
        },
}};

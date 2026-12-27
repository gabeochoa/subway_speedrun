#pragma once
// A fisheye screwed onto the front, the way skate videos are filmed. The station bends round you and your feet get big.

static Idea skate_fisheye_idea{{
    .name = "skate_fisheye",
    .about = "Fisheye, stronger",
    .camera =
        [](Game &, View &v, Zones &) {
          v.cam.fovy = std::min(118.f, v.cam.fovy + 22);
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          g.film.bend1 = .95f, g.film.bend2 = .35f, g.film.zoom = .52f;
        },
    .usual = 0,
}};

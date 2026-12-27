#pragma once
// The phone held the way people hold it, upright, with black at the sides. The camera really sees a tall picture,
// so you get more ceiling and floor than you lose in width.

static Idea upright_phone_idea{{
    .name = "upright_phone",
    .about = "Phone held upright",
    .camera =
        [](Game &, View &v, Zones &) {
          v.aspect = 9.f / 16.f, v.cam.fovy = 104;
          v.aim();
        },
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("upright_phone"); },
    .usual = 0,
}};

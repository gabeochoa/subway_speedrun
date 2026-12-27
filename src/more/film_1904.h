#pragma once
// The year the subway opened, filmed the way it was then: brown, scratched, a little too fast, and never steady.

static Idea film_1904_idea{{
    .name = "film_1904",
    .about = "Old film from 1904",
    // Hand cranked at sixteen and shown at twenty, so everybody hurries.
    .step = [](Game &g) { g.behind += Player::STEP * .18f; },
    .camera =
        [](Game &g, View &v, Zones &) {
          const auto frame = static_cast<uint32_t>(std::max(0.f, g.you.time) * 16) * 2654435761u;
          const float x = (Crowd::share(frame, 1) - .5f) * .012f, y = (Crowd::share(frame, 2) - .5f) * .018f, roll = (Crowd::share(frame, 3) - .5f) * .012f;
          v.cam.target.y += y;
          v.cam.target.x += x * std::cos(g.you.yaw), v.cam.target.z -= x * std::sin(g.you.yaw);
          v.cam.up.x += roll * std::cos(g.you.yaw), v.cam.up.z -= roll * std::sin(g.you.yaw);
          v.aim();
        },
    .things = [](Game &g, const View &, const Zones &) { g.film.shutter = 0, g.film.looks.push_back("film_1904"); },
    .usual = 0,
}};

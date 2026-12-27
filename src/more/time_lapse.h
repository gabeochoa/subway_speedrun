#pragma once
// A corner of the hall for a minute, in five seconds. People go past as streaks, the stairs never empty, and a
// train comes and goes under the railing while you watch.
namespace time_lapse {
static void stand_at(Game &g, View &v, Zones &seen, const char *zone, float x, float d, float yaw_degrees, float pitch, float high, float fovy) {
  const Game::Place p = g.place(zone, x, d);
  const float yaw = PI_F - yaw_degrees * DEG2RAD;
  v.cam.position = {p.at.x, p.at.y + high, p.at.z};
  v.cam.target = {p.at.x + std::sin(yaw) * std::cos(pitch), p.at.y + high + std::sin(pitch), p.at.z + std::cos(yaw) * std::cos(pitch)};
  v.cam.up = {0, 1, 0}, v.cam.fovy = fovy;
  seen = g.floor->sees[p.zone];
  v.aim();
}
}
static Idea time_lapse_idea{{
    .name = "time_lapse",
    .about = "A minute in five seconds",
    .start = [](Game &g) { g.options.words = false; },
    .step = [](Game &g) { g.behind += Player::STEP * .92f; },
    .camera = [](Game &g, View &v, Zones &seen) { time_lapse::stand_at(g, v, seen, "hall", -12.6f, 57.1f, 195, -.10f, 2.35f, 62); g.view.whole = true; },
    .things =
        [](Game &g, const View &v, const Zones &) {
          g.film.shutter = 1.1f;
          for (const auto &s : g.view.close_up()) {
            const raylib::Vector3 at{s.x + s.sx, s.y + .9f, s.z + s.sz};
            if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) < 42) g.sprites.add(at, .20f, {.75f, .72f, .68f, .30f, 0}, Sprites::SOFT, 4.2f);
          }
        },
    .usual = 0,
}};

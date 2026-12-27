#pragma once
// The busiest stairs at a hundred and twenty pictures a second. A step that takes a second in the game takes
// eight here, and you can watch people pick their gaps.
namespace slow_crowd {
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
static Idea slow_crowd_idea{{
    .name = "slow_crowd",
    .about = "The busiest stairs, very slowly",
    .start = [](Game &g) { g.options.words = false; },
    .step = [](Game &g) { g.behind -= Player::STEP * 7; },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          slow_crowd::stand_at(g, v, seen, "hall", -19.6f, 31.9f, 15, -.08f, 2.25f, 54);
          g.view.whole = true;
        },
    .things = [](Game &g, const View &, const Zones &) { g.film.shutter = .08f, g.film.bend1 = .08f, g.film.zoom = .94f; },
    .usual = 0,
}};

#pragma once
// One long take with no cuts in it. The camera floats ahead of you looking back, comes in close where the stairs
// pinch, and finds its distance again in the halls.

namespace one_shot {
static raylib::Vector3 player(Game &g) {
  const Berth::Moved real = g.where();
  return {g.you.x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up, g.you.z + real.at.z};
}
static float room(Game &g, float yaw, float want) {
  // The whole line has to be floor, not just where the camera ends up.
  for (float d = want; d > .65f; d -= .15f) {
    bool clear = true;
    for (float t = .3f; t <= d && clear; t += .25f) clear = g.floor->walkable(g.you.x + std::sin(yaw) * t, g.you.z + std::cos(yaw) * t);
    if (clear) return d;
  }
  return .65f;
}
static void put(View &v, raylib::Vector3 at, raylib::Vector3 target, float fovy) {
  v.cam.position = at, v.cam.target = target, v.cam.up = {0, 1, 0}, v.cam.fovy = fovy;
  v.aim();
}
}  // namespace one_shot

namespace one_shot { static float yaw = 0, last = -1, far = 3; }
static Idea one_shot_idea{{
    .name = "one_shot",
    .about = "One long take",
    .start = [](Game &g) { g.you.alone = true, g.options.words = false, one_shot::last = -1; },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          seen = Zones{}.set();
          using namespace one_shot;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          if (last < 0) yaw = g.you.yaw;
          last = g.you.time;
          yaw += std::remainder(g.you.yaw - yaw, 2 * PI_F) * (1 - std::exp(-dt * 1.35f));
          const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
          const bool stairs = g.floor->steep[g.here()] || zone.starts_with("st_") || zone.starts_with("up_");
          const float sway = stairs ? 0 : std::sin(g.you.time * .21f) * .28f, allowed = room(g, yaw + sway, stairs ? 1.15f : 3.3f);
          far += (allowed - far) * (1 - std::exp(-dt * 2.2f));
          far = std::min(far, allowed);
          raylib::Vector3 you = player(g);
          const float a = yaw + g.where().turn + sway;
          put(v, {you.x + std::sin(a) * far, you.y + (stairs ? 1.42f : 1.72f + std::sin(g.you.time * .17f) * .22f), you.z + std::cos(a) * far}, {you.x, you.y + 1.12f, you.z}, 64);
          g.view.whole = true;
        },
    .things = [](Game &g, const View &v, const Zones &) { g.film.bend1 = .10f, g.film.bend2 = .03f, g.film.zoom = .92f;
        },
    .usual = 0,
}};

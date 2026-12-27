#pragma once
// The camera picks somebody in the crowd with a long way still to go and stays with them, through the halls and
// down the stairs, all the way to their train. You are in the crowd somewhere and it does not care.

namespace stranger {
static void put(View &v, raylib::Vector3 at, raylib::Vector3 target, float fovy) {
  v.cam.position = at, v.cam.target = target, v.cam.up = {0, 1, 0}, v.cam.fovy = fovy;
  v.aim();
}
}  // namespace stranger

namespace stranger { static size_t who = 0; static uint32_t dice = 0; static float yaw = 0, last = -1; }
static Idea following_a_stranger_idea{{
    .name = "following_a_stranger",
    .about = "Following a stranger",
    .start = [](Game &g) { g.options.words = false, stranger::dice = 0, stranger::last = -1; },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          using namespace stranger;
          if (!dice || who >= g.crowd.x.size() || g.crowd.dice[who] != dice) {
            float best = -1;
            for (size_t i = 0; i < g.crowd.x.size(); i++) {
              const size_t cell = static_cast<size_t>(g.floor->cell(g.crowd.x[i], g.crowd.z[i])), zone = g.floor->zone[cell];
              if (g.floor->car[zone] >= 0 || g.floor->zones[zone].starts_with("up_") || g.floor->zones[zone].starts_with("st_")) continue;
              if (g.floor->goals[g.crowd.goal[i]].train < 0) continue;
              const float left = g.floor->left(static_cast<size_t>(g.crowd.goal[i]) * g.floor->tastes, cell);
              const float score = left > 55 && left < 220 ? left + Crowd::share(g.crowd.dice[i], 77) * 130 : -1;
              if (score > best) best = score, who = i;
            }
            dice = g.crowd.dice[who], yaw = g.crowd.yaw[who], last = -1;
          }
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          yaw += std::remainder(g.crowd.yaw[who] - yaw, 2 * PI_F) * (1 - std::exp(-dt * 2.2f));
          const size_t cell = static_cast<size_t>(g.floor->cell(g.crowd.x[who], g.crowd.z[who])), zone = g.floor->zone[cell];
          const Spot to = g.floor->shift[zone];
          float back = 3.1f;
          while (back > .7f && !g.floor->walkable(g.crowd.x[who] - std::sin(yaw) * back, g.crowd.z[who] - std::cos(yaw) * back)) back -= .18f;
          const raylib::Vector3 them{g.crowd.x[who] + to.x, g.floor->height(g.crowd.x[who], g.crowd.z[who]), g.crowd.z[who] + to.z};
          put(v, {them.x - std::sin(yaw) * back, them.y + 1.78f, them.z - std::cos(yaw) * back}, {them.x + std::sin(yaw) * 1.2f, them.y + 1.12f, them.z + std::cos(yaw) * 1.2f}, 66);
          seen = g.floor->sees[zone];
          g.view.whole = true;
        },
    .usual = 0,
}};

#pragma once
// Somebody brisk is going your way, a little ahead, at a pace worth keeping. Follow them and
// the station parts around you both.

namespace the_pacer {

float x = 0, z = 0, yaw = 0, steps = 0;
bool going = false;

Spot follow(Game &g, size_t r, Spot at, float stop) {
  for (int i = 0; i < 6000; i++) {
    const size_t c = static_cast<size_t>(g.floor->cell(at.x, at.z));
    const uint8_t w = g.floor->way(r, c);
    if (w == FloorPlan::STUCK || g.floor->left(r, c) <= stop) break;
    const float a = static_cast<float>(w) / 254 * 6.2831853f;
    at.x += std::sin(a) * .25f, at.z += std::cos(a) * .25f;
    if (const uint8_t k = g.floor->hop_at(static_cast<size_t>(g.floor->cell(at.x, at.z)), g.crowd.doors)) at.x += g.floor->hops[k].x, at.z += g.floor->hops[k].z;
  }
  return at;
}
void place(Game &g, size_t i, Spot at) { if (g.floor->walkable(at.x, at.z)) g.crowd.x[i] = at.x, g.crowd.z[i] = at.z, g.crowd.part[i] = g.floor->zone[static_cast<size_t>(g.floor->cell(at.x, at.z))]; }
inline Idea idea{{
    .name = "the_pacer",
    .about = "somebody brisk to follow",
    .start = [](Game &) { going = false; },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::WALKING) return;
          if (going && std::hypot(x - g.you.x, z - g.you.z) > 6) return;  // they wait when you fall behind
          if (!going) { going = true, x = g.you.x, z = g.you.z, yaw = g.you.yaw; const size_t r = g.trip.to * g.floor->tastes; const float whole = g.floor->left(r, static_cast<size_t>(g.floor->cell(x, z))); const Spot at = follow(g, r, {x, z}, std::max(2.f, whole - 2)); x = at.x, z = at.z; }
          const FloorPlan &f = *g.floor;
          for (int n = 0; n < 2; n++) {
            const size_t c = static_cast<size_t>(f.cell(x, z));
            const uint8_t way = f.way(g.trip.to * f.tastes, c);
            if (way == FloorPlan::STUCK || f.left(g.trip.to * f.tastes, c) < .5f) return;
            yaw = static_cast<float>(way) / 254.f * 2 * PI_F;
            const float pace = 2.6f;
            x += std::sin(yaw) * pace * Player::STEP / 2, z += std::cos(yaw) * pace * Player::STEP / 2, steps += pace * Player::STEP / 2 / .75f;
            if (const uint8_t hop = f.hop_at(static_cast<size_t>(f.cell(x, z)), g.crowd.doors)) x += f.hops[hop].x, z += f.hops[hop].z;
          }
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &seats) {
          if (!going || g.trip.state != Trip::WALKING || std::hypot(x - g.you.x, z - g.you.z) < 1.2f) return;
          const Spot to = g.floor->shift[g.floor->zone[static_cast<size_t>(g.floor->cell(x, z))]];
          seats.push_back({x, CrowdView::footing(*g.floor, x, z, yaw).y, z, yaw, (steps / 2 - std::floor(steps / 2)) * 24, 0, 0, 5.45f, to.x, to.z});
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (!going || g.trip.state != Trip::WALKING) return;
          const Spot to = g.floor->shift[g.floor->zone[static_cast<size_t>(g.floor->cell(x, z))]];
          g.sprites.add({x + to.x, g.floor->height(x, z) + 1.78f, z + to.z}, .24f, {3.6f, .2f, .15f, .95f, 1}, Sprites::SOFT, 2.4f);
        },
    .usual = 0,
}};

}  // namespace the_pacer

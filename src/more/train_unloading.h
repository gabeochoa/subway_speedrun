#pragma once
// A full train empties right in front of you as your doors open.

namespace train_unloading {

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
    .name = "train_unloading",
    .about = "a full train empties in front of you",
    .start =
        [](Game &g) {
          g.by_hand = false;  // a different crowd, so the time is not comparable
          if (g.trip.came < 0) return;
          const Berth &t = g.floor->trains[size_t(g.trip.came)];
          size_t street = 0;
          while (g.floor->goals[street].train >= 0) street++;
          for (int n = 0; n < 90 && n < g.crowd.count(); n++) {
            const size_t i = size_t(n * 11 % g.crowd.count());
            const Spot d = t.doors[size_t(n) % t.doors.size()];
            g.crowd.from[i] = uint8_t(g.trip.from), g.crowd.goal[i] = g.crowd.heading[i] = uint8_t(street), g.crowd.group[i] = 0, g.crowd.pause[i] = float(n % 5) * .4f;
            Spot at{d.x + t.home.x, d.z + t.home.z};
            if (!g.floor->walkable(at.x, at.z)) at = g.you.x ? Spot{g.you.x, g.you.z} : at;
            place(g, i, at);
            g.crowd.last_x[i] = g.crowd.x[i], g.crowd.last_z[i] = g.crowd.z[i];
          }
        },
    .usual = 0,
}};

}  // namespace train_unloading

#pragma once
// One of the long banks stands still today, picked by the seed, at whichever station you are in.
// Its steps stay where they stopped and people walk up it like stairs.

namespace dead_escalator {
// About one trip in eight. An escalator was never the step-free way, so stopping one
// takes nothing from somebody who cannot take stairs; the elevator still is.
inline int chosen(Game &g) { return g.station->dead_bank; }
inline Idea idea{{
    .name = "dead_escalator",
    .about = "the long escalator stands still today", .part = true,
    .things =
        [](Game &g, const View &, const Zones &) {
          if (g.station->escalators.empty()) return;
          const int dead = chosen(g);
          if (dead < 0) return;
          Piece &step = g.station->rooms.piece("escalator_step");
          step.placed.clear();
          for (size_t n = 0; n < g.station->escalators.size(); n++) {
            const Station::Moving &e = g.station->escalators[n];
            const float time = static_cast<int>(n) == dead ? 0 : g.crowd.time() * Escalator::SPEED * e.way;
            for (int i = 0; i < e.shape.steps(); i++) {
              const EscalatorPoint at = e.shape.step_at(time + static_cast<float>(i) * Escalator::PITCH);
              const raylib::Vector3 p = to_world(e.at, 0, at.d);
              Placed q = e.at;
              q.x = p.x, q.y = e.at.y + at.h, q.z = p.z, q.floor = q.y;
              step.placed.push_back(q);
            }
          }
        },
    .usual = 1,
}};
}  // namespace dead_escalator

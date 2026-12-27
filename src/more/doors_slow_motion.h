#pragma once
// The second after you step through the doors goes slowly: the chime, the leaves coming together, and you turning
// round to watch the platform go. Your time is already written down, so nothing about the run changes.

namespace doors_slow_motion {
static float since = 99;
}

static Idea doors_slow_motion_idea{{
    .name = "doors_slow_motion",
    .about = "Slow motion when you make the doors",
    .start = [](Game &) { doors_slow_motion::since = 99; },
    .step =
        [](Game &g) {
          if (g.trip.state != Trip::MADE_IT) return;
          if (doors_slow_motion::since > 90) doors_slow_motion::since = 0;
          doors_slow_motion::since += Player::STEP;
          const float s = doors_slow_motion::since;
          if (s > 1.35f) return;
          const float hold = std::clamp(std::min(s * 5, (1.35f - s) * 3), 0.f, 1.f);
          g.behind -= Player::STEP * 2.1f * hold;
        },
    .camera =
        [](Game &, View &v, Zones &) {
          const float s = doors_slow_motion::since;
          if (s > 1.35f) return;
          v.cam.fovy -= 9 * std::clamp(std::min(s * 5, (1.35f - s) * 3), 0.f, 1.f);
          v.aim();
        },
    .usual = 0,
}};

#pragma once
// The screen goes quiet while you walk. A gate, a bump, a turnstile or a train about to leave
// brings the boards straight back.

namespace quiet_screen {

float since = 0;
size_t gates = 0;
int hits = 0;

inline Idea idea{{
    .name = "quiet_screen",
    .about = "the boards leave while nothing is happening",
    .start = [](Game &g) { since = -99, gates = 0, hits = 0, g.options.words = true; },
    .step =
        [](Game &g) {
          const bool event = g.splits.gates.size() != gates || g.you.hits != hits || g.you.gate >= 0 || (g.trip.state == Trip::WALKING && g.trip.next_leaves() - g.trip.clock < 15);
          gates = g.splits.gates.size(), hits = g.you.hits;
          if (event || g.trip.state != Trip::WALKING) since = g.trip.clock;
          g.options.words = g.trip.state != Trip::WALKING || g.trip.clock - since < 4;
        },
    .usual = 0,
}};

}  // namespace quiet_screen

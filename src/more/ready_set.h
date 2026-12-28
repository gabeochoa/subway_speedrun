#pragma once
// Hold R and the new trip waits for you. Let go and it starts that instant, which is how a run
// that counts should begin. A daily try is never restarted this way: its first try started when
// the day was picked, and holding R there is only the ordinary key.
#include "daily.h"

namespace ready_set {

bool armed = false;
std::function<bool()> was;

inline Idea idea{{
    .name = "ready_set",
    .about = "hold the restart key until you are ready",
    .keys =
        [](Game &g) {
          if (graphics::is_key_pressed(raylib::KEY_R) && !armed && !daily::of_seed(g.options.seed.name)) armed = true, was = g.stop;
          if (!armed) return;
          if (graphics::is_key_down(raylib::KEY_R)) g.stop = [] { return true; };
          else armed = false, g.stop = was;
        },
    .hud =
        [](Game &, Hud &h, float w, float high) {
          if (!armed) return;
          const std::string words = "Ready. Let go to start.";
          const float wide = h.wide(h.bold, words, 42) + 72, x = w / 2 - wide / 2, y = high * .72f;
          h.box(x, y, wide, 92, Hud::BOARD), h.box(x, y + 7, wide, 4, Hud::CHALK);
          h.write(h.bold, words, x + 36, y + 26, 42, Hud::CHALK);
        },
}};

}  // namespace ready_set

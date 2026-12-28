#pragma once
#include "out_of_breath.h"
// Running out of breath, felt rather than read. Nothing at all while there is plenty left.
// Then your breathing gets into the sound and the camera: faster and louder, the picture dips
// and sways with it, and the edges close in a little on every breath. Out of puff is the
// strongest of it, and it all lets go as the breath comes back. No bar and no words, because
// the middle of the screen is for the station.

namespace breath_line {

// The picture goes with the breath you hear, in and then out. 1 is as full as it gets.
float lungs() { return out_of_breath::since < out_of_breath::lasts ? std::sin(out_of_breath::since / out_of_breath::lasts * 2 * PI_F) : 0; }

// How hard it is, 0 to 1. The first third of the breath is free, so an ordinary hurry across
// a platform says nothing; being winded holds it up until some breath is really back.
float effort(const Game &g) {
  if (g.trip.state != Trip::WALKING || g.watching) return 0;
  const float e = std::clamp((.65f - g.you.breath) / .65f, 0.f, 1.f);
  return std::max(e * e * (3 - 2 * e), g.you.winded ? .75f : 0.f);
}

inline Idea idea{{
    .name = "breath_line",
    .about = "running out of breath, in the picture",
    .camera =
        [](Game &g, View &v, Zones &) {
          const float e = effort(g);
          if (e <= 0) return;
          const float in = lungs(), dip = .02f * e + .028f * e * (.5f + .5f * in);
          raylib::Vector3 look{v.cam.target.x - v.cam.position.x, 0, v.cam.target.z - v.cam.position.z};
          const float distance = std::max(.001f, std::hypot(look.x, look.z)), sway = .018f * e * in;
          const raylib::Vector3 side{-look.z / distance, 0, look.x / distance};
          v.cam.position.x += side.x * sway, v.cam.position.z += side.z * sway, v.cam.position.y -= dip;
          v.cam.target.x += side.x * sway, v.cam.target.z += side.z * sway, v.cam.target.y -= dip + .025f * e;
          v.cam.fovy += -2.5f * e + 1.2f * e * in;  // the picture breathes with you, a little
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (const float e = effort(g); e > 0) g.film.looks.push_back({std::string("breath_line"), e, lungs()});
        },
}};

}  // namespace breath_line

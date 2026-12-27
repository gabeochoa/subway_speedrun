#pragma once
// Running out of breath, felt rather than read. Nothing at all while there is plenty left.
// Then your breathing gets into the sound and the camera: faster and louder, the picture dips
// and sways with it, and the edges close in a little on every breath. Out of puff is the
// strongest of it, and it all lets go as the breath comes back. No bar and no words, because
// the middle of the screen is for the station.

namespace breath_line {

float phase = 0;     // breaths, counted in whole ones
int sounded = -1;    // the last half breath anybody heard

// How hard it is, 0 to 1. The first third of the breath is free, so an ordinary hurry across
// a platform says nothing; being winded holds it up until some breath is really back.
float effort(const Game &g) {
  if (g.trip.state != Trip::WALKING || g.watching) return 0;
  const float e = std::clamp((.65f - g.you.breath) / .65f, 0.f, 1.f);
  return std::max(e * e * (3 - 2 * e), g.you.winded ? .75f : 0.f);
}

inline Idea idea{{
    .name = "breath_line",
    .about = "running out of breath, in the picture and the sound",
    .start = [](Game &) { phase = 0, sounded = -1; },
    .step =
        [](Game &g) {
          const float e = effort(g);
          if (e > 0) phase += Player::STEP * (.32f + .75f * e);  // a breath in three seconds, up to one a second
        },
    .camera =
        [](Game &g, View &v, Zones &) {
          const float e = effort(g);
          if (e <= 0) return;
          const float in = std::sin(phase * 2 * PI_F), dip = .02f * e + .028f * e * (.5f + .5f * in);
          raylib::Vector3 look{v.cam.target.x - v.cam.position.x, 0, v.cam.target.z - v.cam.position.z};
          const float far = std::max(.001f, std::hypot(look.x, look.z)), sway = .018f * e * std::cos(phase * 2 * PI_F);
          const raylib::Vector3 side{-look.z / far, 0, look.x / far};
          v.cam.position.x += side.x * sway, v.cam.position.z += side.z * sway, v.cam.position.y -= dip;
          v.cam.target.x += side.x * sway, v.cam.target.z += side.z * sway, v.cam.target.y -= dip + .025f * e;
          v.cam.fovy += -2.5f * e + 1.2f * e * in;  // the picture breathes with you, a little
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (const float e = effort(g); e > 0) g.film.looks.push_back({std::string("breath_line"), e, std::sin(phase * 2 * PI_F)});
        },
    .sound =
        [](Game &g, Sounds &s, float) {
          const float e = effort(g), half = std::floor(phase * 2);
          if (static_cast<int>(half) == sounded) return;
          sounded = static_cast<int>(half);
          if (e < .08f) return;
          // In a little higher than out, and neither of them loud until it matters.
          s.once("breath", .10f + .58f * e, (sounded % 2 ? .92f : 1.06f) + .10f * e);
        },
}};

}  // namespace breath_line

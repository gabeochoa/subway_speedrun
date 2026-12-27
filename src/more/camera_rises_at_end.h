#pragma once
// When the run is over the camera leaves your hand, rises, and goes round you once while the ticket is on screen.
// In a train it only has the car to work with, and it knows that.

namespace camera_rises {
static float since = 99, from = 0;
}

static Idea camera_rises_at_end_idea{{
    .name = "camera_rises_at_end",
    .about = "The camera rises when it is over",
    .start = [](Game &) { camera_rises::since = 99; },
    .step =
        [](Game &g) {
          if (g.trip.state < Trip::MADE_IT) return;
          if (camera_rises::since > 90) camera_rises::since = 0, camera_rises::from = g.you.yaw;
          camera_rises::since += Player::STEP;
        },
    .camera =
        [](Game &g, View &v, Zones &) {
          const float s = camera_rises::since;
          if (s < .35f || s > 90) return;
          const float k = std::clamp((s - .35f) / 2.2f, 0.f, 1.f), eased = k * k * (3 - 2 * k);
          const Berth::Moved real = g.where();
          const float floor_y = g.floor->height(g.you.x, g.you.z) + real.up;
          const raylib::Vector3 you{g.you.x + real.at.x, floor_y, g.you.z + real.at.z};
          const bool train = g.inside() >= 0;
          const float radius = train ? 1.75f : 3.4f;
          const float a = camera_rises::from + real.turn + PI_F + (train ? std::sin((s - .35f) * .45f) * .65f : (s - .35f) * .20f);
          const raylib::Vector3 risen{you.x + std::sin(a) * radius * eased, floor_y + 1.4f + eased * (train ? .55f : 1.7f), you.z + std::cos(a) * radius * eased};
          v.cam.position = {v.cam.position.x + (risen.x - v.cam.position.x) * eased, v.cam.position.y + (risen.y - v.cam.position.y) * eased, v.cam.position.z + (risen.z - v.cam.position.z) * eased};
          const raylib::Vector3 at{you.x, floor_y + 1.15f, you.z};
          v.cam.target = {v.cam.target.x + (at.x - v.cam.target.x) * eased, v.cam.target.y + (at.y - v.cam.target.y) * eased, v.cam.target.z + (at.z - v.cam.target.z) * eased};
          v.cam.up = {0, 1, 0}, v.cam.fovy += (58 - v.cam.fovy) * eased;
          g.view.whole = eased > .3f;
          v.aim();
        },
    .usual = 0,
}};

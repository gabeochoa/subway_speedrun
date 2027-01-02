#pragma once
// Hold the right mouse button to look closer. Signs are the whole game, and a sign at the end of a platform is
// small on a wide lens. The lens straightens out as you zoom and the mouse slows down with it, so you can actually
// hold the thing still.

namespace zoom_signs {
static float amount = 0, last = -1, was_yaw = 0, was_pitch = 0;
}

static Idea zoom_signs_idea{{
    .name = "zoom_signs",
    .about = "Hold the right mouse button to look closer", .part = true,
    .start = [](Game &) { zoom_signs::amount = 0, zoom_signs::last = -1, Hud::fade = 1; },
    .keys =
        [](Game &g) {
          using namespace zoom_signs;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          if (amount > 0 && !g.you.alone && std::fabs(std::remainder(g.you.yaw - was_yaw, 2 * PI_F)) < .5f) {
            g.you.yaw = was_yaw + std::remainder(g.you.yaw - was_yaw, 2 * PI_F) * (1 - .62f * amount);
            g.you.pitch = was_pitch + (g.you.pitch - was_pitch) * (1 - .62f * amount);
          }
          const bool holding = testing::platform_input::is_mouse_button_down(raylib::MOUSE_BUTTON_RIGHT);
          amount = std::clamp(amount + (holding ? dt * 3.2f : -dt * 4.5f), 0.f, 1.f);
          was_yaw = g.you.yaw, was_pitch = g.you.pitch;
          Hud::fade = 1 - .85f * amount;
        },
    .camera =
        [](Game &, View &v, Zones &) {
          const float a = zoom_signs::amount;
          if (a <= 0) return;
          const float eased = a * a * (3 - 2 * a);
          v.cam.fovy += (34 - 86) * eased;
          v.cam.target.y += .13f * eased;
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          const float a = zoom_signs::amount, eased = a * a * (3 - 2 * a);
          g.film.bend1 = .30f * (1 - .85f * eased), g.film.bend2 = .10f * (1 - .85f * eased), g.film.zoom = .74f + .22f * eased, g.film.shutter = .55f * (1 - .7f * eased);
        },
}};

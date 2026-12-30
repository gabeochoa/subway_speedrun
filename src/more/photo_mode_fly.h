#pragma once
// F2 stops the station where it stands and lets you fly about it with W A S D and the mouse. The wheel zooms, shift
// goes faster, and F2 again puts you back in your own shoes with the clock exactly where you left it.

namespace photo_mode {
static bool on = false, was_alone = true, was_words = true;
static raylib::Vector3 at{};
static float was_yaw = 0, was_pitch = 0, fovy = 60;
static std::function<bool()> was_stop;
}

static Idea photo_mode_fly_idea{{
    .name = "photo_mode_fly",
    .about = "Photo mode, on F2", .part = true,
    .start =
        [](Game &g) {
          if (photo_mode::on) g.options.words = photo_mode::was_words, g.stop = photo_mode::was_stop;  // a new trip moves, whatever photo mode left behind
          photo_mode::on = false;
        },
    .keys =
        [](Game &g) {
          using namespace photo_mode;
          if (controls::pressed("photo")) {
            on = !on;
            if (on) {
              was_alone = g.you.alone, was_words = g.options.words, was_yaw = g.you.yaw, was_pitch = g.you.pitch, was_stop = g.stop, fovy = 60;
              const Berth::Moved real = g.where();
              at = {g.you.x + real.at.x, g.floor->height(g.you.x, g.you.z) + real.up + 1.65f, g.you.z + real.at.z};
              g.you.alone = false, g.options.words = false;
            } else
              g.you.alone = was_alone, g.options.words = was_words, g.you.yaw = was_yaw, g.you.pitch = was_pitch, g.stop = was_stop;
          }
          if (!on) return;
          g.stop = [] { return true; };
          const float dt = g.options.scripted ? 1 / 60.f : std::clamp(graphics::get_frame_time(), 0.f, .05f);
          fovy = std::clamp(fovy - testing::platform_input::get_mouse_wheel_move() * 6, 22.f, 92.f);
          const float speed = (graphics::is_key_down(raylib::KEY_LEFT_SHIFT) ? 13.f : 4.2f) * dt;
          const float yaw = g.you.yaw, pitch = g.you.pitch - .20f;
          const raylib::Vector3 look{std::sin(yaw) * std::cos(pitch), std::sin(pitch), std::cos(yaw) * std::cos(pitch)}, side{std::cos(yaw), 0, -std::sin(yaw)};
          auto go = [&](int key, raylib::Vector3 d, float k) {
            if (graphics::is_key_down(key)) at.x += d.x * speed * k, at.y += d.y * speed * k, at.z += d.z * speed * k;
          };
          go(raylib::KEY_W, look, 1), go(raylib::KEY_S, look, -1), go(raylib::KEY_D, side, -1), go(raylib::KEY_A, side, 1);
          go(raylib::KEY_SPACE, {0, 1, 0}, 1);
        },
    .camera =
        [](Game &g, View &v, Zones &seen) {
          if (!photo_mode::on) return;
          const float yaw = g.you.yaw + g.where().turn, pitch = g.you.pitch - .20f;
          v.cam.position = photo_mode::at;
          v.cam.target = {photo_mode::at.x + std::sin(yaw) * std::cos(pitch), photo_mode::at.y + std::sin(pitch), photo_mode::at.z + std::cos(yaw) * std::cos(pitch)};
          v.cam.up = {0, 1, 0}, v.cam.fovy = photo_mode::fovy;
          seen = Zones{}.set();
          g.view.whole = true;
          v.aim();
        },
    .things =
        [](Game &g, const View &, const Zones &) {
          if (photo_mode::on) g.film.bend1 = g.film.bend2 = 0, g.film.zoom = 1, g.film.shutter = 0;
        },
}};

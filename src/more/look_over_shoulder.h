#pragma once
// Hold Q to look back over your shoulder while you keep walking. It turns the way a head does, quickly and then
// settling, and it comes back the moment you let go.

namespace look_over_shoulder {
static float amount = 0, last = -1;
}

static Idea look_over_shoulder_idea{{
    .name = "look_over_shoulder",
    .about = "Look back while you hold Q",
    .start = [](Game &) { look_over_shoulder::amount = 0, look_over_shoulder::last = -1; },
    .keys =
        [](Game &g) {
          using namespace look_over_shoulder;
          const float dt = last < 0 ? 0.f : std::clamp(g.you.time - last, 0.f, .1f);
          last = g.you.time;
          amount = std::clamp(amount + (graphics::is_key_down(raylib::KEY_Q) ? dt * 3.4f : -dt * 4.4f), 0.f, 1.f);
        },
    .camera =
        [](Game &g, View &v, Zones &) {
          const float a = look_over_shoulder::amount;
          if (a <= 0) return;
          const float eased = a * a * (3 - 2 * a), turn = PI_F * .92f * eased;
          raylib::Vector3 look{v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y, v.cam.target.z - v.cam.position.z};
          const float co = std::cos(turn), si = std::sin(turn);
          look = {look.x * co + look.z * si, look.y + .10f * eased, look.z * co - look.x * si};
          const Berth::Moved real = g.where();
          v.cam.position.y += .22f * eased;
          v.cam.position.x += std::sin(g.you.yaw + real.turn) * .25f * eased, v.cam.position.z += std::cos(g.you.yaw + real.turn) * .25f * eased;
          v.cam.target = {v.cam.position.x + look.x, v.cam.position.y + look.y, v.cam.position.z + look.z};
          v.cam.up = {0, 1, 0};
          v.aim();
        },
    .people =
        [](Game &g, std::vector<CrowdView::Seat> &) {
          if (look_over_shoulder::amount > .25f) g.view.you.y -= 20;  // your own chest, from an inch away
        },
}};

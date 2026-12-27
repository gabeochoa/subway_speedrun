#pragma once
// The car leans and shakes as it runs, so you do too. A little of it, the way a phone on a chest really moves.
static Setting car_sway_amount("car_sway_amount", "How much the car leans and shakes", .6f, 0, 2);
static Idea car_sway({.name = "car_sway",
                      .about = "The camera sways with the car",
                      .camera =
                          [](Game &g, View &v, Zones &) {
                            const int t = g.inside();
                            if (t < 0 || !g.riding()) return;
                            const Train &train = g.trip.trains[static_cast<size_t>(t)];
                            const float a = train.along(g.trip.clock), b = train.along(g.trip.clock - .1f);
                            if (a > 1e5f || b > 1e5f) return;
                            const float fast = std::fabs(a - b) / .1f;
                            const float strength = std::min(1.f, fast / 9) * car_sway_amount;
                            if (strength <= .01f) return;
                            const float s = g.gone[static_cast<size_t>(t)];
                            const float lean = (std::sin(s * .52f) * .030f + std::sin(s * 1.37f + 2) * .011f) * strength;
                            const float joint = std::exp(-std::pow(std::fmod(s + 1000.f, 11.2f) / .42f, 2.f)) * .020f * strength;
                            const float bob = std::sin(s * 2.4f) * .008f * strength - joint;
                            using V3 = raylib::Vector3;
                            const V3 look{v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y, v.cam.target.z - v.cam.position.z};
                            const float n = std::hypot(look.x, look.z);
                            const V3 side{-look.z / n, 0, look.x / n};
                            for (V3 *p : {&v.cam.position, &v.cam.target}) p->x += side.x * lean, p->z += side.z * lean, p->y += bob;
                            v.cam.target.y += std::sin(s * .83f + 1) * .018f * strength - joint * .7f;
                            const float roll = std::sin(s * .52f + .5f) * .045f * strength;
                            v.cam.up = {v.cam.up.x * std::cos(roll) + side.x * std::sin(roll), v.cam.up.y * std::cos(roll), v.cam.up.z * std::cos(roll) + side.z * std::sin(roll)};
                            v.aim();
                          }});

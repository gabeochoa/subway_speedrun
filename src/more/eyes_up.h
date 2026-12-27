#pragma once
// A pair of eyes instead of a phone on your chest: higher, level, and much calmer.
static Idea eyes_up({.name = "eyes_up",
                     .about = "Eyes instead of a phone on your chest",
                     .camera = [](Game &g, View &v, Zones &) {
                       const float bob = std::sin(g.you.steps * PI_F) * .008f;
                       v.cam.position.y += .34f + bob;
                       raylib::Vector3 look{v.cam.target.x - v.cam.position.x, v.cam.target.y - v.cam.position.y + .34f, v.cam.target.z - v.cam.position.z};
                       look.y = look.y * .35f + std::tan(g.you.pitch) * .65f;
                       v.cam.target = afterhours::vector3_add(v.cam.position, look);
                       v.cam.up = {v.cam.up.x * .15f, 1, v.cam.up.z * .15f}, v.cam.fovy = 74;
                       v.aim();
                     },
                     .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = "Eyes up";
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                     .usual = 0});

#pragma once
// Your breath in the cold, only out on the street, and faster when you have been hurrying.
static Idea breath_cold({.name = "breath_cold",
                         .about = "You can see your breath out in the cold",
                         .things = [](Game &g, const View &v, const Zones &) {
                           if (!g.riding()) return;
                           const std::string &zone = g.floor->zones[g.floor->zone[g.here()]];
                           if (!zone.starts_with("up_")) return;
                           const float every = g.you.breath < .55f ? 1.25f : 2.6f;
                           const float age = std::fmod(g.crowd.time(), every);
                           if (age > .95f) return;
                           const raylib::Vector3 eye = v.cam.position;
                           raylib::Vector3 ahead = {v.cam.target.x - eye.x, v.cam.target.y - eye.y, v.cam.target.z - eye.z};
                           const float len = std::hypot(ahead.x, std::hypot(ahead.y, ahead.z));
                           ahead = {ahead.x / len, ahead.y / len, ahead.z / len};
                           for (int i = 0; i < 10; i++) {
                             const float t = age - static_cast<float>(i) * .045f;
                             if (t < 0) continue;
                             const float out = .35f + t * .55f;
                             g.sprites.add({eye.x + ahead.x * out + std::sin(i * 2.7f + t * 6) * t * .16f, eye.y - .34f + ahead.y * out * .35f + t * .20f,
                                            eye.z + ahead.z * out + std::cos(i * 2.1f + t * 5) * t * .14f},
                                           .018f + t * .075f, {1.9f, 2.0f, 2.1f, .16f * (1 - t / .95f) * std::min(1.0f, t * 9 + .25f)}, Sprites::PUFF, 1.1f, i * .8f + t * 2);
                           }
                         }});

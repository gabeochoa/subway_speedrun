#pragma once
// The red lights at the back of a train, and the wash they leave on the tunnel as it goes.
static Idea tail_light_glow({.name = "tail_light_glow",
                             .about = "Red tail lights glowing as a train leaves", .part = true,
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               if (!g.riding()) return;
                               for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                 const Berth &b = g.floor->trains[t];
                                 if (!seen[static_cast<size_t>(b.zone)] || g.crowd.doors.showing[t] < 0 || std::fabs(g.gone[t]) > 400) continue;
                                 const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                 const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                 const float length = static_cast<float>(b.cars) * car.pitch - Berth::BETWEEN;
                                 const bool forward = b.drives > 0;
                                 const float rear = g.gone[t] + (forward ? 0.f : length), away = forward ? -1.f : 1.f;
                                 const Stand on = b.track(rear);
                                 for (float side : {-1.f, 1.f}) {
                                   const Spot p = on.at.at(side * car.half * .62f, away * .38f);
                                   const raylib::Vector3 at{p.x + shift.x, on.y + .72f, p.z + shift.z};
                                   if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 120) continue;
                                   g.sprites.add(at, .30f, {1.5f, .12f, .08f, .50f, 1}, Sprites::SOFT);
                                   g.sprites.add(at, .085f, {3.4f, .28f, .16f, .95f, 1}, Sprites::SOFT);
                                 }
                                 // and what they light behind the train: the walls and the track bed, fading with distance
                                 for (int i = 1; i <= 5; i++) {
                                   const float s = rear + away * static_cast<float>(i) * 2.2f;
                                   const Stand there = b.track(s);
                                   const float fade = 1.f / static_cast<float>(i);
                                   for (float side : {-1.f, 1.f}) {
                                     const Spot p = there.at.at(side * 2.3f, 0);
                                     g.sprites.add({p.x + shift.x, there.y + 1.1f, p.z + shift.z}, 1.5f, {.55f * fade, .05f * fade, .035f * fade, .30f * fade, 1}, Sprites::SOFT, 1.4f);
                                   }
                                   const Spot p = there.at.at(0, 0);
                                   g.sprites.add({p.x + shift.x, there.y - .7f, p.z + shift.z}, 1.3f, {.45f * fade, .04f * fade, .03f * fade, .28f * fade, 1}, Sprites::SOFT, .45f);
                                 }
                               }
                             }});

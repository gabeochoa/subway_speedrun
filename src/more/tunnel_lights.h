#pragma once
// Work lights in the tunnels, fixed to the walls. A train carries you past them, so they come
// faster while it is running and slow down with it into the station.
static Idea tunnel_lights({.name = "tunnel_lights",
                           .about = "Tunnel lights going past the windows", .part = true,
                           .things = [](Game &g, const View &v, const Zones &seen) {
                             if (!g.riding()) return;
                             for (size_t t = 0; t < g.floor->trains.size(); t++) {
                               const Berth &b = g.floor->trains[t];
                               if (!seen[static_cast<size_t>(b.zone)] || (b.shares >= 0 && static_cast<size_t>(b.shares) < t)) continue;
                               const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                               const float train = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                               for (int side = -1; side <= 1; side += 2)
                                 for (float s = -b.before + (side > 0 ? 4.f : 10.5f); s < train + 72; s += 13) {
                                   if (s > -13 && s < train + 13) continue;  // the platform has its own lamps
                                   const Stand on = b.track(s);
                                   const Spot p = on.at.at(static_cast<float>(side) * 2.25f, 0);
                                   const raylib::Vector3 at{p.x + shift.x, on.y + 1.55f, p.z + shift.z};
                                   if (std::hypot(at.x - v.cam.position.x, at.z - v.cam.position.z) > 80) continue;
                                   const uint32_t dice = Crowd::scramble(static_cast<uint32_t>(t * 977 + (s + 100) * 13 + side + 1));
                                   const float warm = .8f + Crowd::share(dice, 1) * .35f;
                                   if (Crowd::share(dice, 2) < .08f) continue;  // that one is out
                                   g.sprites.add(at, .24f, {1.0f * warm, .82f * warm, .48f, .34f, 1}, Sprites::SOFT);
                                   g.sprites.add(at, .075f, {3.2f * warm, 2.5f * warm, 1.6f, .95f, 1}, Sprites::SOFT);
                                 }
                             }
                           }});

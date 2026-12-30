#pragma once
// Light from an arriving train's headlights slides along the tunnel wall before the train itself is in.
static Idea headlight_wash({.name = "headlight_wash",
                            .about = "Headlight light arrives along the wall before the train does", .part = true,
                            .things =
                                [](Game &g, const View &, const Zones &seen) {
                                  if (!g.riding()) return;
                                  for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                    const Berth &b = g.floor->trains[t];
                                    const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock);
                                    if (!seen[static_cast<size_t>(b.zone)] || std::fabs(g.gone[t]) > 400 || !v || g.trip.clock > v->due + 1) continue;
                                    const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                    const float length = static_cast<float>(b.cars) * car.pitch;
                                    const float front = (b.drives > 0 ? length : 0.f) + g.gone[t];
                                    const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                    // A long soft patch on the far wall ahead of the train, and a brighter pool on the track bed.
                                    // Both are built from short pieces so they follow the curve of the Lexington tracks.
                                    for (int i = 0; i < 9; i++) {
                                      const float ahead = 4.f + static_cast<float>(i) * 4.5f;
                                      const float strength = std::max(0.f, 1 - static_cast<float>(i) / 9.f);
                                      const Stand a = b.track(front + b.drives * ahead), c = b.track(front + b.drives * (ahead + 4.5f));
                                      const float wall = -b.side * (b.name.find("express") == std::string::npos ? 2.38f : 1.98f);
                                      const Spot p0 = a.at.at(wall, 0), p1 = c.at.at(wall, 0);
                                      const float blink = .92f + .08f * std::sin(g.crowd.time() * 17 + static_cast<float>(t * 3 + i));
                                      const Sprites::Color wash{1.65f * strength * blink, 1.40f * strength * blink, .98f * strength * blink, 1, 1};
                                      g.sprites.quad({{{p0.x + shift.x, a.y - .9f, p0.z + shift.z}, {p1.x + shift.x, c.y - .9f, p1.z + shift.z}, {p1.x + shift.x, c.y + 2.7f, p1.z + shift.z}, {p0.x + shift.x, a.y + 2.7f, p0.z + shift.z}}}, wash, Sprites::SOFT);
                                      const Spot q0 = a.at.at(-1.5f, 0), q1 = a.at.at(1.5f, 0), q2 = c.at.at(1.5f, 0), q3 = c.at.at(-1.5f, 0);
                                      g.sprites.quad({{{q0.x + shift.x, a.y - 1.10f, q0.z + shift.z}, {q1.x + shift.x, a.y - 1.10f, q1.z + shift.z}, {q2.x + shift.x, c.y - 1.10f, q2.z + shift.z}, {q3.x + shift.x, c.y - 1.10f, q3.z + shift.z}}},
                                                      {1.05f * strength * blink, .90f * strength * blink, 1.0f * strength * blink, 1, 1}, Sprites::SOFT);
                                    }
                                  }
                                }});

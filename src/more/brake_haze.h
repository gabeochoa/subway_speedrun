#pragma once
// A haze of brake dust hangs in the light behind a train that has just gone, then settles.
static Idea brake_haze({.name = "brake_haze",
                        .about = "Brake dust hangs in the air behind departing trains", .part = true,
                        .things =
                            [](Game &g, const View &, const Zones &seen) {
                              if (!g.riding()) return;
                              for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                const Berth &b = g.floor->trains[t];
                                if (!seen[static_cast<size_t>(b.zone)]) continue;
                                for (const Train::Visit &v : g.trip.trains[t].visits) {
                                  const float since = g.trip.clock - v.leaves;
                                  const float braking = g.trip.clock - (v.due - 3.f);
                                  const float age = since >= 0 && since < 24 ? since : braking >= 0 && braking < 5 ? braking * .6f : -1.f;
                                  if (age < 0) continue;
                                  const float length = static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
                                  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                  const float fade = std::max(0.f, 1 - age / 22.f);
                                  if (fade <= 0) continue;
                                  for (int i = 0; i < 80; i++) {
                                    const float u = Crowd::share(Crowd::scramble(static_cast<uint32_t>(t * 10007 + i * 131 + static_cast<int>(v.due))), 1);
                                    const float w = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 7919 + t)), 2);
                                    const float q = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 104729 + static_cast<int>(v.leaves))), 3);
                                    const float drift = b.drives * age * (1.2f + 2.2f * q) * std::exp(-age * .18f) * 3.f;
                                    const Stand a = b.track((b.drives > 0 ? length * (.25f + .85f * u) : length * (.75f - .85f * u)) + drift + (since >= 0 ? b.drives * age * .8f : 0.f));
                                    const Spot p = a.at.at((w - .5f) * (2.2f + age * .22f), (q - .5f) * 3.f);
                                    const float y = a.y - .35f + q * 2.1f + age * .10f * w - age * age * .006f;
                                    const float alpha = .20f * fade * (.45f + .55f * w);
                                    g.sprites.add({p.x + shift.x, y, p.z + shift.z}, .70f + age * .10f + w * .7f, {.78f, .66f, .50f, alpha, 0}, Sprites::PUFF, .72f, q * 3 + age * .05f);
                                  }
                                }
                              }
                            }});

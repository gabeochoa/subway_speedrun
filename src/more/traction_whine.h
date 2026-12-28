#pragma once
// The traction motors climb in pitch as a newer train gets going, and fall as it brakes.
// The old cars have a different sound entirely, so they keep the one they had.
static Idea traction_whine({.name = "traction_whine",
                            .about = "The traction motors climbing as the train starts", .part = true,
                            .sound = [](Game &g, Sounds &s, float dt) {
                              if (!g.riding()) return;
                              for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                const Berth &b = g.floor->trains[t];
                                if (g.floor->cars[static_cast<size_t>(b.car)].name == "r68" || std::fabs(g.gone[t]) > 300) continue;
                                const Train &train = g.trip.trains[t];
                                const Train::Visit *v = train.visit(g.trip.clock);
                                if (!v) continue;
                                const float a = train.along(g.trip.clock), was = train.along(g.trip.clock - dt);
                                if (a > 1e5f || was > 1e5f) continue;
                                const float fast = std::fabs(a - was) / std::max(dt, .001f);
                                const bool mine = g.inside() == static_cast<int>(t);
                                if (!mine && !g.floor->sees[g.floor->zone[g.here()]][static_cast<size_t>(b.zone)]) continue;  // unseen motors are rumble, not whine
                                // By the closest car, through the same walls and floors as everything else. Taking
                                // it from the plan put one level's motors on another wherever the sheets lined up.
                                Game::Ear best{mine ? 1.f : 0.f, .5f};
                                const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                for (int k = 0; k <= 24 && !mine; k++) {
                                  const Frame at = b.track(g.gone[t] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch * static_cast<float>(k) / 24).at;
                                  const Game::Ear e = g.ear(at.x + shift.x, at.z + shift.z, static_cast<size_t>(b.zone), 18);
                                  if (e.volume > best.volume) best = e;
                                }
                                if (best.volume <= .01f) continue;
                                if (g.trip.clock >= v->leaves && g.trip.clock - dt < v->leaves) s.once("brake_release", .40f * best.volume, 1, best.pan);
                                if (fast > .35f) s.loop("traction_whine", std::min(1.f, fast / 5) * (mine ? .20f : .24f) * best.volume, best.pan, .42f + .95f * std::sqrt(std::min(fast, 15.f) / 15));
                              }
                            }});

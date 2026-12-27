#pragma once
// The traction motors climb in pitch as a newer train gets going, and fall as it brakes.
// The old cars have a different sound entirely, so they keep the one they had.
static Idea traction_whine({.name = "traction_whine",
                            .about = "The traction motors climbing as the train starts",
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
                                // How near the train is, taken at the track beside you rather than at its ends.
                                const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                const float near = std::clamp(b.how_far({g.you.x - shift.x, g.you.z - shift.z}), g.gone[t], g.gone[t] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch);
                                const Frame at = b.track(near).at;
                                const float off = std::hypot(at.x + shift.x - g.you.x, at.z + shift.z - g.you.z);
                                const float hear = mine ? 1.f : off < 42 ? std::pow(1 - off / 42, 1.6f) : 0.f;
                                if (hear <= 0) continue;
                                if (g.trip.clock >= v->leaves && g.trip.clock - dt < v->leaves) s.once("brake_release", .65f * hear);
                                if (fast > .35f) s.loop("traction_whine", std::min(1.f, fast / 5) * (mine ? .30f : .38f) * hear, .5f, .42f + .95f * std::sqrt(std::min(fast, 15.f) / 15));
                              }
                            }});

#pragma once
// Plates on the curved downtown 4 5 6 slide out to a train and clank back before it leaves.
namespace gap_detail {
inline float out(Game &g, size_t t) {
  const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock);
  if (!v) return 0;
  const float extend = std::clamp((g.trip.clock - v->due + 1.5f) / 2.2f, 0.f, 1.f);
  const float back = std::clamp((v->leaves - 3.f - g.trip.clock) / 2.f, 0.f, 1.f);
  const float k = std::min(extend, back);
  return k * k * (3 - 2 * k);
}
inline float heard = -100;
}  // namespace gap_detail

static Idea gap_plates({.name = "gap_plates",
                        .about = "The 4 5 6 gap plates slide out to trains", .part = true,
                        .start = [](Game &) { gap_detail::heard = -100; },
                        .things =
                            [](Game &g, const View &, const Zones &seen) {
                              if (!g.riding()) return;
                              auto &placed = g.station->rooms.piece("gap_plates").placed;
                              placed.clear();
                              for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                const Berth &b = g.floor->trains[t];
                                if (!seen[static_cast<size_t>(b.zone)] || (b.name != "lex_down/local" && b.name != "lex_down/express")) continue;
                                const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                const float k = gap_detail::out(g, t);
                                for (float s = 34; s < 92; s += 2.55f) {
                                  const Stand a = b.track(s);
                                  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                  // Retracted, most of the plate lives under the platform. Out, its striped lip reaches the cars.
                                  const Spot p = a.at.at(b.side * (car.half + 1.61f - k * .63f), 0);
                                  Placed q{p.x + shift.x, a.y + .012f, p.z + shift.z, a.at.turn + (b.side > 0 ? PI_F : 0.f)};
                                  q.sx = shift.x, q.sz = shift.z, q.floor = a.y, q.own = static_cast<float>(b.zone + 1);
                                  q.lean_x = -std::sin(a.at.turn) * a.tilt, q.lean_z = -std::cos(a.at.turn) * a.tilt;
                                  placed.push_back(q);
                                }
                              }
                            },
                        .sound =
                            [](Game &g, Sounds &s, float dt) {
                              for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                const Berth &b = g.floor->trains[t];
                                if (b.name != "lex_down/local" && b.name != "lex_down/express") continue;
                                for (const Train::Visit &v : g.trip.trains[t].visits)
                                  for (float when : {v.due - 1.5f, v.leaves - 3.f})
                                    if (g.trip.clock >= when && g.trip.clock - dt < when) {
                                      const Stand a = b.track(62);
                                      const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                      const Game::Ear ear = g.ear(a.at.x + shift.x, a.at.z + shift.z, static_cast<size_t>(b.zone), 12);
                                      if (g.crowd.time() - gap_detail::heard > 4) gap_detail::heard = g.crowd.time(), s.once("gap_plates", .60f * ear.volume, 1, ear.pan);
                                    }
                              }
                            }});

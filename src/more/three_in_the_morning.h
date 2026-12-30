#pragma once
// The station at three in the morning: nearly nobody around, the vent hum is the loudest thing
// here, other trains are a long time coming, and a few people are asleep on the benches.
static Idea three_in_the_morning({.name = "three_in_the_morning",
                                  .about = "Nearly nobody, loud vents, a long wait between trains",
                                  .start = [](Game &g) {
                                    g.by_hand = false;
                                    Crowd &c = g.crowd;
                                    for (size_t i = c.x.size(); i-- > 0;) {
                                      if (i % 11 == 0) continue;
                                      for (auto *v : c.floats()) v->erase(v->begin() + static_cast<long>(i));
                                      for (auto *v : c.bytes()) v->erase(v->begin() + static_cast<long>(i));
                                      c.group.erase(c.group.begin() + static_cast<long>(i)), c.dice.erase(c.dice.begin() + static_cast<long>(i)), c.escapes.erase(c.escapes.begin() + static_cast<long>(i));
                                    }
                                    for (size_t t = 0; t < g.trip.trains.size(); t++) {
                                      if (static_cast<int>(t) == g.trip.came || static_cast<int>(t) == g.trip.boards) continue;
                                      auto &visits = g.trip.trains[t].visits;
                                      std::erase_if(visits, [k = 0](const Train::Visit &) mutable { return k++ % 3 != 0; });
                                    }
                                  },
                                  .step = [](Game &g) { g.by_hand = false; },
                                  .people = [](Game &g, std::vector<CrowdView::Seat> &sitters) {
                                    std::vector<CrowdView::Seat> few;
                                    for (size_t i = 0; i < sitters.size(); i += 7) few.push_back(sitters[i]);
                                    sitters = few;
                                    const auto &benches = g.station->rooms.piece("bench").placed;
                                    for (size_t i = 2; i < benches.size(); i += 5) {
                                      const Placed &p = benches[i];
                                      sitters.push_back({p.x, p.y + .02f, p.z, p.turn + PI_F, 0, 2.f, CrowdView::SITTING, static_cast<float>((i * 7) % std::max<size_t>(1, g.view.kinds.size())) + .37f, 0, 0});
                                    }
                                  },
                                  .hud = [](Game &, Hud &h, float, float tall) {
                                    const std::string words = "Three in the morning";
                                    const float w = h.wide(h.bold, words, 30) + 40;
                                    h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                                  },
                                  .heard = [](Game &, Sounds &, Sounds::Moment &m) { m.crowds *= .12f, m.mine *= 1.25f, m.trains *= 1.1f; },
                                  .usual = 0});

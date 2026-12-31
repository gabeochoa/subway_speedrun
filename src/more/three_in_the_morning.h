#pragma once
// The station at three in the morning: nearly nobody around, the vent hum is the loudest thing
// here, other trains are a long time coming, and a few people are asleep on the benches.
// The run sends everybody home (modifiers.h), so the perfect run is solved in the empty
// station too, instead of promising a crowded time nobody was playing for.
static Idea three_in_the_morning({.name = "three_in_the_morning",
                                  .about = "Nearly nobody, loud vents, a long wait between trains",
                                  .start = [](Game &g) { g.by_hand = false; },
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

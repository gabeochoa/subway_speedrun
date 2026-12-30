#pragma once
// Water drips from tunnel ceilings onto the track beds. Each place keeps its own uneven clock and
// its own surface, so a drop into standing water never sounds like one on a tie.
namespace drip_detail {
struct Drip { const char *track; float at, right, every, phase; int surface; };  // 0 standing water, 1 wet concrete, 2 a tie or rail
inline float starts(Game &g, const Drip &d, int which, int cycle) {
  return d.phase + static_cast<float>(cycle) * d.every + (Crowd::share(Crowd::scramble(g.crowd.seed ^ (0xd712u + static_cast<uint32_t>(which) * 977u)), static_cast<uint32_t>(cycle + 1000)) - .5f) * d.every * .55f;
}
inline std::pair<float, int> age(Game &g, const Drip &d, int which) {
  int cycle = static_cast<int>(std::floor((g.crowd.time() - d.phase) / d.every));
  while (g.crowd.time() < starts(g, d, which, cycle)) cycle--;
  while (g.crowd.time() >= starts(g, d, which, cycle + 1)) cycle++;
  return {g.crowd.time() - starts(g, d, which, cycle), cycle};
}
inline bool under_a_train(Game &g, const Berth &b, size_t t, const Drip &d) {
  return d.at > g.gone[t] && d.at < g.gone[t] + static_cast<float>(b.cars) * g.floor->cars[static_cast<size_t>(b.car)].pitch;
}
inline constexpr Drip DRIPS[] = {{"l/west", 35, .3f, 2.3f, 0, 0}, {"l/west", 92, -.5f, 3.4f, 1, 2}, {"l/east", 60, 0, 2.8f, .4f, 1},
                                 {"lex_down/local", 80, .2f, 2.0f, .2f, 0}, {"bway_down/local", 100, -.3f, 3.8f, 1.2f, 1}, {"lex_up/local", 70, .4f, 2.6f, .7f, 2}};
}  // namespace drip_detail

static Idea tunnel_drips({.name = "tunnel_drips",
                          .about = "Water dripping onto the track beds", .part = true,
                          .things =
                              [](Game &g, const View &, const Zones &seen) {
                                if (!g.riding()) return;
                                for (int which = 0; const drip_detail::Drip &d : drip_detail::DRIPS) { which++;
                                  const size_t t = static_cast<size_t>(std::ranges::find_if(g.floor->trains, [&](const Berth &b) { return b.name == d.track; }) - g.floor->trains.begin());
                                  if (t >= g.floor->trains.size()) continue;
                                  const Berth &b = g.floor->trains[t];
                                  if (!seen[static_cast<size_t>(b.zone)] || drip_detail::under_a_train(g, b, t, d)) continue;
                                  const Stand a = b.track(d.at);
                                  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(d.right, 0);
                                  const float age = drip_detail::age(g, d, which).first, fall = 4.9f * age * age;
                                  if (fall < 4.2f) g.sprites.add({p.x + shift.x, a.y + 3.05f - fall, p.z + shift.z}, .018f, {1.2f, 1.3f, 1.45f, .9f, 0}, Sprites::SOFT, 1 + age * 5);
                                  const float land = std::sqrt(4.2f / 4.9f);
                                  for (int i = 0; i < 10 && age > land && age < land + .3f; i++) {
                                    const float s = age - land, way = static_cast<float>(i) * .63f;
                                    g.sprites.add({p.x + shift.x + std::sin(way) * s * .8f, a.y - 1.10f + s * 1.5f - 4.9f * s * s, p.z + shift.z + std::cos(way) * s * .8f}, .010f, {1.1f, 1.2f, 1.35f, .8f, 0});
                                  }
                                }
                              },
                          .sound =
                              [](Game &g, Sounds &s, float dt) {
                                for (int which = 0; const drip_detail::Drip &d : drip_detail::DRIPS) { which++;
                                  const size_t t = static_cast<size_t>(std::ranges::find_if(g.floor->trains, [&](const Berth &b) { return b.name == d.track; }) - g.floor->trains.begin());
                                  if (t >= g.floor->trains.size()) continue;
                                  const Berth &b = g.floor->trains[t];
                                  if (drip_detail::under_a_train(g, b, t, d)) continue;
                                  const auto [age, cycle] = drip_detail::age(g, d, which); const float land = std::sqrt(4.2f / 4.9f);
                                  if (age < land || age - dt >= land) continue;
                                  const Stand a = b.track(d.at);
                                  const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)], p = a.at.at(d.right, 0);
                                  const Game::Ear ear = g.ear(p.x + shift.x, p.z + shift.z, static_cast<size_t>(b.zone), 9);
                                  const Berth::Moved me = g.where();
                                  const float off = std::hypot(p.x + shift.x - g.you.x - me.at.x, p.z + shift.z - g.you.z - me.at.z);
                                  const uint32_t dice = Crowd::scramble(g.crowd.seed ^ (0xd712u + static_cast<uint32_t>(which) * 977u));
                                  s.once(std::format("tunnel_drip_{}{}{}", "wct"[d.surface], ((cycle % 3) + 3) % 3, off > 8 ? "_far" : ""), .22f * ear.volume,
                                         .92f + .16f * Crowd::share(dice, static_cast<uint32_t>(cycle + 2000)), ear.pan);
                                }
                              }});

#pragma once
// Drops from a leaking pipe into a bucket, about one every second and a half and never quite on time.
static constexpr float LEAK_EVERY = 1.5f, LEAK_FALL = 2.5f;
inline std::pair<float, int> leak_age(Game &g) {
  auto starts = [&](int cycle) { return static_cast<float>(cycle) * LEAK_EVERY + (Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x1eac), static_cast<uint32_t>(cycle + 1000)) - .5f) * LEAK_EVERY * .5f; };
  int cycle = static_cast<int>(std::floor(g.crowd.time() / LEAK_EVERY));
  while (g.crowd.time() < starts(cycle)) cycle--;
  while (g.crowd.time() >= starts(cycle + 1)) cycle++;
  return {g.crowd.time() - starts(cycle), cycle};
}

static Idea leak({.name = "leak",
                  .about = "Water drips from the ceiling into a bucket",
                  .things =
                      [](Game &g, const View &, const Zones &seen) {
                        if (!g.riding()) return;
                        const Game::Place at = g.place("hall", -14.45f, 35.95f);
                        if (!seen[at.zone]) return;
                        const float t = leak_age(g).first, fell = 4.9f * t * t, land = std::sqrt(LEAK_FALL / 4.9f);
                        if (fell < LEAK_FALL) g.sprites.add({at.at.x, at.at.y + 2.75f - fell, at.at.z}, .012f, {1.1f, 1.15f, 1.2f, .8f}, Sprites::SOFT, 1 + t * 4);
                        for (int i = 0; i < 7 && t > land && t < land + .25f; i++) {  // and splashes
                          const float s = t - land, way = static_cast<float>(i) * .9f;
                          g.sprites.add({at.at.x + std::sin(way) * s * .5f, at.at.y + .2f + s * (1.6f - static_cast<float>(i % 3) * .3f) - 4.9f * s * s, at.at.z + std::cos(way) * s * .5f}, .006f, {1.1f, 1.15f, 1.2f, .8f});
                        }
                      },
                  .sound =
                      [](Game &g, Sounds &s, float dt) {
                        const Game::Place at = g.place("hall", -14.45f, 35.95f);
                        const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 4);
                        const float land = std::sqrt(LEAK_FALL / 4.9f);
                        const auto [now, cycle] = leak_age(g);
                        if (now >= land && now - dt < land) s.once("leak_drop", .38f * ear.volume, .93f + .14f * Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x1eac), static_cast<uint32_t>(cycle + 2000)), ear.pan);
                      }});

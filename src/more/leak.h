#pragma once
// A leak over a bucket. A bead gathers under the ceiling, stretches until its neck breaks, and leaves a
// smaller drop behind it. What lands makes a little crown and rings that run out to the bucket's wall.
// Now and then a second drip misses altogether and rings the puddle.
namespace leak_water {
constexpr float EVERY = 1.9f, GROWS = .72f, TOP = 2.66f, IN_BUCKET = .19f;
inline float lands() { return GROWS + std::sqrt(2 * (TOP - IN_BUCKET) / 9.8f); }
// When a drop starts to gather: about every two seconds, and never quite on time.
inline float share(const Game &g, int cycle, int what) { return Crowd::share(Crowd::scramble(g.crowd.seed ^ 0x1eac), static_cast<uint32_t>(cycle + what)); }
inline float starts(const Game &g, int cycle) { return (static_cast<float>(cycle) + .2f * (share(g, cycle, 1000) - .5f)) * EVERY; }
inline int now(const Game &g) {
  int cycle = static_cast<int>(std::floor(g.crowd.time() / EVERY));
  while (g.crowd.time() < starts(g, cycle)) cycle--;
  while (g.crowd.time() >= starts(g, cycle + 1)) cycle++;
  return cycle;
}
inline void ring(Game &g, raylib::Vector3 at, float radius, float left) {
  if (radius <= .004f || left <= 0) return;
  auto corner = [&](float x, float z) { return raylib::Vector3{at.x + x * radius, at.y, at.z + z * radius}; };
  g.sprites.quad({corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)}, {1.5f, 1.6f, 1.7f, .55f * left, 1}, Sprites::RING);
}
inline void drop(Game &g, raylib::Vector3 at, float half, float tall) { g.sprites.add(at, half, {1.15f, 1.22f, 1.3f, .92f}, Sprites::DROP, tall); }
}  // namespace leak_water

static Idea leak({.name = "leak",
                  .about = "Water drips from the ceiling into a bucket", .part = true,
                  .things =
                      [](Game &g, const View &, const Zones &seen) {
                        using namespace leak_water;
                        if (!g.riding() || g.station->name != "union_sq") return;
                        const Game::Place at = g.place("hall", -14.45f, 35.95f);
                        if (!seen[at.zone]) return;
                        const int cycle = now(g);
                        const float t = g.crowd.time() - starts(g, cycle), x = at.at.x, y = at.at.y, z = at.at.z;
                        if (t < GROWS) {  // it gathers, then the neck gives
                          const float grown = t / GROWS, stretch = grown * grown * grown;
                          drop(g, {x, y + TOP + .035f - .055f * grown - .05f * stretch, z}, .005f + .007f * std::sqrt(grown), 1 + 2.6f * stretch);
                        } else if (const float s = t - GROWS, fell = 4.9f * s * s; TOP - fell > IN_BUCKET) {
                          drop(g, {x, y + TOP - fell, z}, .012f, 1.55f - .65f * std::min(1.f, s * 7));  // round again once it is falling
                          if (s > .05f && TOP - 4.9f * (s - .05f) * (s - .05f) > IN_BUCKET + .1f) drop(g, {x + .004f, y + TOP + .02f - 4.9f * (s - .05f) * (s - .05f), z}, .004f, 1.2f);
                        }
                        for (int c : {cycle - 1, cycle}) {  // the last drop's rings may still be running out
                          const float s = g.crowd.time() - starts(g, c) - lands();
                          if (s <= 0 || s >= .5f) continue;
                          for (int i = 0; i < 3; i++) {  // rings out to the wall of the bucket, each behind the last
                            const float age = s - .07f * static_cast<float>(i);
                            if (age > 0) ring(g, {x, y + IN_BUCKET + .004f, z}, std::min(.132f, .018f + .42f * age), (1 - s / .5f) / (1.f + .7f * static_cast<float>(i)));
                          }
                          for (int i = 0; i < 9 && s < .16f; i++) {  // a crown a few centimetres tall, no more
                            const float way = static_cast<float>(i) * 2.4f + static_cast<float>(c), out = (.16f + .05f * static_cast<float>(i % 3)) * s;
                            drop(g, {x + std::sin(way) * out, y + IN_BUCKET + (.55f + .13f * static_cast<float>(i % 3)) * s - 4.9f * s * s, z + std::cos(way) * out}, .0035f, 1.3f);
                          }
                        }
                        if (cycle % 4 == 2) {  // the one that misses
                          const float s = t - .25f, px = x + .38f, pz = z - .22f;
                          if (s > 0 && TOP - 4.9f * s * s > .02f) drop(g, {px, y + TOP - 4.9f * s * s, pz}, .007f, 1.25f);
                          else if (s > 0 && s < 1.25f) ring(g, {px, y + .012f, pz}, .02f + .30f * (s - .73f), std::max(0.f, 1 - (s - .73f) / .5f));
                        }
                      },
                  .sound =
                      [](Game &g, Sounds &s, float dt) {
                        if (!g.riding() || g.station->name != "union_sq") return;
                        const Game::Place at = g.place("hall", -14.45f, 35.95f);
                        const Game::Ear ear = g.ear(at.at.x, at.at.z, at.zone, 4);
                        const int cycle = leak_water::now(g);
                        const float t = g.crowd.time() - leak_water::starts(g, cycle);
                        if (t >= leak_water::lands() && t - dt < leak_water::lands()) s.once("leak_drop", .38f * ear.volume, .93f + .14f * leak_water::share(g, cycle, 2000), ear.pan);
                      }});

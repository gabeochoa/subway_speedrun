#pragma once
// Air pushed ahead of an arriving train lifts the papers on the track and the platform edge.
namespace gust_detail {
inline void paper(Game &g, const Stand &a, const Spot &shift, float right, float ahead, float y, float turn, float tilt, float wide, Sprites::Color c) {
  std::array<raylib::Vector3, 4> corners;
  int n = 0;
  for (auto [x, z] : {std::pair{-1.f, -1.f}, {1.f, -1.f}, {1.f, 1.f}, {-1.f, 1.f}}) {
    const float across = (x * std::cos(turn) - z * std::sin(turn) * std::cos(tilt)) * wide;
    const float along = (x * std::sin(turn) + z * std::cos(turn) * std::cos(tilt)) * wide * 1.35f;
    const Spot p = a.at.at(right + across, ahead + along);
    corners[static_cast<size_t>(n++)] = {p.x + shift.x, y + z * wide * std::sin(tilt), p.z + shift.z};
  }
  g.sprites.quad(corners, c, Sprites::SQUARE);
  std::swap(corners[1], corners[3]);
  g.sprites.quad(corners, {c.r * .72f, c.g * .72f, c.b * .72f, c.a, 0}, Sprites::SQUARE);
}
}  // namespace gust_detail

static Idea train_gust({.name = "train_gust",
                        .about = "The gust ahead of a train lifts papers on the track", .part = true,
                        .things =
                            [](Game &g, const View &, const Zones &seen) {
                              if (!g.riding()) return;
                              for (size_t t = 0; t < g.floor->trains.size(); t++) {
                                const Berth &b = g.floor->trains[t];
                                const Train::Visit *v = g.trip.trains[t].visit(g.trip.clock);
                                if (!seen[static_cast<size_t>(b.zone)] || !v) continue;
                                const float until = v->due - g.trip.clock;
                                if (until < -2 || until > 11) continue;
                                const Car &car = g.floor->cars[static_cast<size_t>(b.car)];
                                const float length = static_cast<float>(b.cars) * car.pitch;
                                const float front = (b.drives > 0 ? length : 0.f) + (std::fabs(g.gone[t]) > 400 ? -b.drives * 160.f : g.gone[t]);
                                const Spot shift = g.floor->shift[static_cast<size_t>(b.zone)];
                                const float gust = std::clamp(1 - until / 11.f, 0.f, 1.f);
                                for (int i = 0; i < 64; i++) {
                                  const float u = Crowd::share(Crowd::scramble(static_cast<uint32_t>(t * 8191 + i * 131)), 1);
                                  const float w = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 7919 + t * 17)), 2);
                                  const float q = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 31337)), 3);
                                  // Each scrap sits at its own place until the air reaches it, then tumbles and settles further on.
                                  const float home = length * u;
                                  const float reach = b.drives * (home - front);  // how far ahead of the train it is
                                  const float lift = std::clamp((34.f - reach) / 26.f, 0.f, 1.f) * std::clamp(reach / 7.f + .25f, 0.f, 1.f);
                                  if (lift <= .02f && until > 0) continue;
                                  const float edge = w > .72f ? b.side * (car.half + .35f + w * .35f) : (w - .5f) * 3.1f;
                                  const float carried = b.drives * lift * (3.f + 7.f * q) * gust;
                                  const Stand a = b.track(home + carried);
                                  const float floor = w > .72f ? a.y + .03f : a.y - 1.10f;
                                  const float bob = std::sin(g.crowd.time() * (3.f + 4.f * q) + u * 31);
                                  const float y = floor + lift * gust * (.35f + 1.25f * q + .28f * bob);
                                  const Sprites::Color colors[] = {{.46f, .45f, .41f, 1, 0}, {.38f, .36f, .32f, 1, 0}, {.43f, .38f, .28f, 1, 0}, {.30f, .32f, .37f, 1, 0}};
                                  gust_detail::paper(g, a, shift, edge + std::sin(g.crowd.time() * 2 + u * 20) * lift * .5f, 0, y,
                                                     u * 6 + g.crowd.time() * lift * (2 + 3 * q), .25f + lift * (1.2f + bob), .065f + .060f * w, colors[i % 4]);
                                }
                              }
                            }});

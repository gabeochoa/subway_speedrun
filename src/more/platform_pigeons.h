#pragma once
// Pigeons work the ends of the platforms and scatter when a train comes in.
namespace pigeon_detail {
struct Flock { const char *zone, *track; float x, d; int birds; };
inline constexpr Flock FLOCKS[] = {{"l", "l/west", -68, .5f, 3}, {"l", "l/east", 62, -.5f, 2}, {"lex_down", "lex_down/local", 39, 120, 3}, {"bway_up", "bway_up/local", -55, 182, 2}};
inline float cx = 0, cy = 0, cz = 0; inline size_t zone = 0; inline bool have = false;
}  // namespace pigeon_detail

static Idea platform_pigeons({.name = "platform_pigeons",
                              .about = "Pigeons on the platforms that scatter for trains", .part = true,
                              .things =
                                  [](Game &g, const View &, const Zones &seen) {
                                    if (!g.riding()) return;
                                    for (const char *n : {"platform_pigeons", "pigeon_flap_up", "pigeon_flap_down", "pigeon_glide"}) g.station->rooms.piece(n).placed.clear();
                                    const float now = g.crowd.time();
                                    int flock = 0;
                                    for (const pigeon_detail::Flock &f : pigeon_detail::FLOCKS) {
                                      flock++;
                                      const Game::Place home = g.place(f.zone, f.x, f.d);
                                      if (!seen[home.zone]) continue;
                                      const size_t t = static_cast<size_t>(std::ranges::find_if(g.floor->trains, [&](const Berth &b) { return b.name == f.track; }) - g.floor->trains.begin());
                                      float scare = 0;
                                      if (t < g.floor->trains.size())
                                        for (const Train::Visit &v : g.trip.trains[t].visits) {
                                          const float since = g.trip.clock - (v.due - 5.f);
                                          if (since >= 0 && since < 7) scare = std::max(scare, std::sin(std::min(since / 7.f, 1.f) * PI_F));
                                        }
                                      for (int i = 0; i < f.birds; i++) {
                                        const float u = Crowd::share(Crowd::scramble(static_cast<uint32_t>(flock * 1009 + i * 131)), 1);
                                        const float w = Crowd::share(Crowd::scramble(static_cast<uint32_t>(i * 7919 + flock)), 2);
                                        const float pace = .10f + .13f * w, phase = now * pace + u * 6.28f;
                                        const float x = f.x + std::sin(phase) * (1.2f + 2.4f * u) + scare * (4.f + 7.f * u) * (u > .5f ? 1 : -1);
                                        const float d = f.d + std::sin(phase * 1.7f + w * 5) * 1.15f + scare * (w - .5f) * 5.f;
                                        const Game::Place at = g.place(f.zone, x, d);
                                        const float faces = std::fmod((phase * 57.f + u * 360.f + scare * 140.f), 360.f);
                                        Placed q = Game::stands(at, faces, scare * (1.3f + 1.1f * w));
                                        q.y = home.at.y + scare * (1.3f + 1.1f * w), q.floor = home.at.y;
                                        // hard wingbeats on the way up, a glide at the top
                                        const char *pose = scare <= .18f ? "platform_pigeons" : scare > .85f ? "pigeon_glide" : std::fmod(now * 7 + u * 9, 1.f) < .5f ? "pigeon_flap_up" : "pigeon_flap_down";
                                        if (scare <= .18f) q.y += std::fabs(std::sin(now * 9 + u * 20)) * .008f;  // the head-bob walk, as far as one piece can
                                        if (flock == 1 && i == 0) pigeon_detail::cx = q.x, pigeon_detail::cy = q.y, pigeon_detail::cz = q.z, pigeon_detail::zone = home.zone, pigeon_detail::have = true;
                                        g.station->rooms.piece(pose).placed.push_back(q);
                                      }
                                    }
                                  }});

static Idea pigeon_camera({.name = "pigeon_camera",
                           .about = "A low camera by one pigeon", .terminal = true,
                           .camera = [](Game &g, View &v, Zones &seen) {
                             if (!pigeon_detail::have) return;
                             seen = g.floor->sees[pigeon_detail::zone];
                             v.cam.position = {pigeon_detail::cx + .75f, pigeon_detail::cy + .38f, pigeon_detail::cz + .55f};
                             v.cam.target = {pigeon_detail::cx, pigeon_detail::cy + .10f, pigeon_detail::cz};
                             v.cam.up = {0, 1, 0};
                             v.aim();
                           },
                           .usual = 0});

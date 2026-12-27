#pragma once
// Three pigeons work the L platform for crumbs, head bobbing, and each bursts up and flies down the platform when you get close to it.
// They land far enough away to feel safe and starts again, which is exactly the deal pigeons offer.
static Idea platform_pigeon({.name = "platform_pigeon",
                             .about = "A pigeon walks the L platform and flies up when you come",
                             .things = [](Game &g, const View &v, const Zones &seen) {
                               for (const char *c : {"platform_pigeon", "pigeon_wings_up", "pigeon_wings_down"}) g.station->rooms.piece(c).placed.clear();
                               if (!g.riding()) return;
                               struct Bird { float x = -34.0f, d = 1.4f, up = 0, faces = 90, since = 0, from_x = 0, from_d = 0, to_x = 0, to_d = 0, last = -1; int mode = 0, home = 0; };
                               static Bird birds[3] = {{}, {-35.5f, 1.9f}, {-32.5f, 1.0f}};
                               for (int which = 0; which < 3; which++) { Bird &b = birds[which];
                               const float now = g.crowd.time(), dt = b.last < 0 ? 0.f : std::clamp(now - b.last, 0.f, .1f);
                               b.last = now, b.since += dt;
                               static constexpr float HOMES[][2] = {{-34.0f, 1.4f}, {-48.0f, 1.3f}};
                               const Game::Place at = g.place("l", b.x, b.d);
                               const float off = std::hypot(v.cam.position.x - at.at.x, v.cam.position.z - at.at.z);
                               if (b.mode == 0 && off < 2.3f && std::fabs(v.cam.position.y - at.at.y) < 3) {
                                 b.mode = 1, b.since = 0, b.home = 1 - b.home, b.from_x = b.x, b.from_d = b.d, b.to_x = HOMES[b.home][0] + (which - 1) * 1.1f, b.to_d = HOMES[b.home][1];
                               }
                               if (b.mode == 1) {
                                 const float t = std::min(1.f, b.since / 2.6f), k = t * t * (3 - 2 * t);
                                 b.x = b.from_x + (b.to_x - b.from_x) * k, b.d = b.from_d + (b.to_d - b.from_d) * k + std::sin(k * PI_F) * .7f;
                                 b.up = std::sin(std::min(1.f, t * 1.08f) * PI_F) * 2.0f;
                                 b.faces = b.to_x > b.from_x ? 90.f : 270.f;
                                 if (t >= 1) b.mode = 0, b.since = 0, b.up = 0;
                               } else {
                                 // a slow patrol round home, with pauses built into the shape of it
                                 const float t = now * .22f + b.home * 9.f + which * 2.4f;
                                 const float nx = HOMES[b.home][0] + (which - 1) * 1.1f + std::sin(t) * 1.2f + std::sin(t * 2.7f) * .35f, nd = HOMES[b.home][1] + std::sin(t * 1.7f + 1.3f) * .38f;
                                 if (std::hypot(nx - b.x, nd - b.d) > .002f && dt > 0) b.faces = std::atan2(nx - b.x, nd - b.d) / DEG2RAD;
                                 b.x = nx, b.d = nd, b.up = std::fabs(std::sin(now * 9)) * .008f;  // the head bob, near enough
                               }
                               const Game::Place here = g.place("l", b.x, b.d);
                               if (!seen[here.zone]) continue;
                               const char *piece = b.mode == 0 ? "platform_pigeon" : std::sin(b.since * 34) > 0 ? "pigeon_wings_up" : "pigeon_wings_down";
                               g.station->rooms.piece(piece).placed.push_back(Game::stands(here, b.faces, b.up));
                               }
                             }});

#pragma once
// Nothing moves: cabs nose to tail both ways, inching a metre at a time, and everybody leaning on the horn.
struct CabStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr CabStreet CABSTREETS[] = {{"up_42_7w", -42.17f, 92.77f, 0.826f, 0.563f, -0.563f, 0.826f, 18.30f}, {"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}, {"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}, {"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}, {"up_41_bway", 11.45f, -42.77f, -0.953f, 0.303f, -0.303f, -0.953f, 18.30f}, {"up_40_7", -109.64f, -56.02f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_w", -10.84f, -98.80f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_e", 39.76f, -127.71f, -0.707f, -0.707f, 0.707f, -0.707f, 18.30f}};
static std::vector<std::vector<Placed>> cab_jam_parked;
static Idea yellow_cabs_jam({.name = "yellow_cabs_jam",
                             .about = "Yellow cabs sit in a jam and honk",
                             .things =
                                 [](Game &g, const View &, const Zones &seen) {
                                   if (g.station->name != "times_sq") return;
                                   static const char *PIECES[] = {"car_taxi", "car_dark2", "car_suv"};
                                   if (cab_jam_parked.empty())
                                     for (const char *n : PIECES) cab_jam_parked.push_back(g.station->rooms.piece(n).placed);
                                   for (size_t i = 0; i < 3; i++) g.station->rooms.piece(PIECES[i]).placed = cab_jam_parked[i];
                                   const float creep = std::pow(.5f + .5f * std::sin(g.crowd.time() * .55f), 3.0f) * 1.4f;
                                   for (const CabStreet &s : CABSTREETS) {
                                     const Game::Place base = g.place(s.zone, s.x, s.d);
                                     if (!seen[base.zone]) continue;
                                     for (int lane = 0; lane < 3; lane++)
                                       for (int i = 0; i < 6; i++) {
                                         const float go = lane == 1 ? -1.0f : 1.0f;
                                         const float x = -14.0f + static_cast<float>(i) * 5.6f + static_cast<float>(lane) * 1.7f + go * creep * (lane == 1 ? .4f : 1.0f);
                                         const float l = 6.6f + static_cast<float>(lane) * 2.7f;
                                         Game::Place at = base;
                                         at.at = {s.x + x * s.ux + l * s.vx, s.y - .15f, -(s.d + x * s.ud + l * s.vd)};
                                         g.station->rooms.piece(PIECES[(i + lane) % 5 == 4 ? 1 + (i % 2) : 0]).placed.push_back(
                                             Game::stands(at, std::atan2(-go * s.ux, -go * s.ud) * 180 / PI_F));
                                         for (float side : {-.62f, .62f}) {
                                           const float px = x + go * 2.42f, pl = l - go * side;
                                           g.sprites.add({s.x + px * s.ux + pl * s.vx, s.y + .48f, -(s.d + px * s.ud + pl * s.vd)}, .16f, {3.4f, 3.0f, 2.2f, .35f, 1}, Sprites::SOFT);
                                           const float tx = x - go * 2.42f;
                                           g.sprites.add({s.x + tx * s.ux + pl * s.vx, s.y + .50f, -(s.d + tx * s.ud + pl * s.vd)}, .18f, {3.4f, .3f, .2f, .7f, 1}, Sprites::SOFT);
                                         }
                                       }
                                   }
                                 },
                             .sound = [](Game &g, Sounds &snd, float) {
                               if (g.station->name != "times_sq") return;
                               for (const CabStreet &s : CABSTREETS) {
                                 const Game::Ear ear = g.ear(s.x, -s.d, g.place(s.zone, s.x, s.d).zone, 9);
                                 if (ear.volume > .01f) snd.loop("cab_jam", .9f * ear.volume, ear.pan);
                               }
                             }});

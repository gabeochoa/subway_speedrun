#pragma once
// You hear the square before you see it: the roar comes down every stair in the station.
struct RoarStreet { const char *zone; float x, d, ux, ud, vx, vd, y; };
static constexpr RoarStreet ROARSTREETS[] = {{"up_42_7w", -42.17f, 92.77f, 0.826f, 0.563f, -0.563f, 0.826f, 18.30f}, {"up_42_north", 56.93f, 96.99f, 0.962f, -0.272f, 0.272f, 0.962f, 18.30f}, {"up_42_bway", 74.10f, 67.47f, 0.886f, -0.464f, 0.464f, 0.886f, 18.30f}, {"up_41_7", -53.61f, 1.20f, -0.826f, 0.563f, -0.563f, -0.826f, 18.30f}, {"up_41_bway", 11.45f, -42.77f, -0.953f, 0.303f, -0.303f, -0.953f, 18.30f}, {"up_40_7", -109.64f, -56.02f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_w", -10.84f, -98.80f, 0.707f, 0.707f, -0.707f, 0.707f, 18.30f}, {"up_40_bway_e", 39.76f, -127.71f, -0.707f, -0.707f, 0.707f, -0.707f, 18.30f}};
static Idea sound_of_the_square({.name = "sound_of_the_square",
                                 .about = "The roar of Times Square comes down the stairs",
                                 .sound = [](Game &g, Sounds &snd, float) {
                                   if (g.station->name != "times_sq") return;
                                   float best = 0, pan = .5f;
                                   for (const RoarStreet &s : ROARSTREETS) {
                                     const Game::Ear ear = g.ear(s.x + 6 * s.vx, -(s.d + 6 * s.vd), g.place(s.zone, s.x, s.d).zone, 16);
                                     if (ear.volume > best) best = ear.volume, pan = ear.pan;
                                   }
                                   if (best > .004f) snd.loop("square_roar", std::min(1.15f, best * 1.25f), pan);
                                 }});

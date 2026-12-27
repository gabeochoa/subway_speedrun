#pragma once
// Everything at half speed, for learning a route without the station rushing past.
static Idea half_speed({.name = "half_speed",
                        .about = "Everything at half speed",
                        .start = [](Game &g) { g.by_hand = false; },
                        .keys = [](Game &g) {
                          const float dt = g.options.scripted ? 1.f / static_cast<float>(std::max(1, g.options.fps)) : std::min(graphics::get_frame_time(), .05f);
                          g.behind -= dt * .5f;
                        },
                        .hud = [](Game &g, Hud &h, float, float tall) {
                      const std::string words = std::format("Half speed   {:.2f}s of station time", std::max(0.f, g.trip.lasted()));
                      const float w = h.wide(h.bold, words, 30) + 40;
                      h.box(36, tall - 92, w, 56, Hud::BOARD), h.box(36, tall - 92, 5, 56, Hud::CHALK), h.write(h.bold, words, 58, tall - 79, 30, Hud::CHALK);
                    },
                        .usual = 0});

#pragma once
// X copies the seed, and the screen says so. Racing somebody should not mean reading eight
// letters off one screen and typing them into another from memory.

namespace copy_the_seed {

float until = -1, from = 0;
std::string seed;

inline Idea idea{{
    .name = "copy_the_seed",
    .about = "X copies the seed",
    .keys =
        [](Game &g) {
          if (!graphics::is_key_pressed(raylib::KEY_X)) return;
          raylib::SetClipboardText(g.options.seed.name.c_str());
          seed = g.options.seed.name, from = g.trip.clock, until = g.trip.clock + 2.5f;
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (seed.empty() || seed != g.options.seed.name || g.trip.clock < from || g.trip.clock > until) return;
          const std::string words = std::format("Seed {} copied", seed);
          const float wide = h.wide(h.bold, words, 34) + 56, x = w / 2 - wide / 2, y = high - 128;
          h.box(x, y, wide, 72, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::CHALK);
          h.write(h.bold, words, x + 28, y + 20, 34, Hud::CHALK);
        },
}};

}  // namespace copy_the_seed

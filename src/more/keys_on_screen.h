#pragma once
// Your hands, in the corner: the walking keys lit while they are held. A run playing back shows
// the keys that made it, which is how you learn what the computer did with the stairs.

namespace keys_on_screen {

inline Idea idea{{
    .name = "keys_on_screen",
    .about = "the keys you are holding, in the corner",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::WALKING) return;
          const bool live = !g.watching && !g.you.alone;
          auto down = [&](int key, bool played) { return live ? graphics::is_key_down(key) : played; };
          const std::vector<std::tuple<std::string, float, float, bool>> caps{
              {"W", 62, 0, down(raylib::KEY_W, g.you.keys.forward > .2f)},
              {"A", 0, 62, down(raylib::KEY_A, g.you.keys.right < -.2f)},
              {"S", 62, 62, down(raylib::KEY_S, g.you.keys.forward < -.2f)},
              {"D", 124, 62, down(raylib::KEY_D, g.you.keys.right > .2f)},
          };
          (void)w;
          const float x = 52, y = high - 220;
          h.box(x - 16, y - 16, 230, 204, {13, 13, 14, 190});
          for (const auto &[name, dx, dy, lit] : caps) {
            h.box(x + dx, y + dy, 54, 54, lit ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
            h.write(h.bold, name, x + dx + 27 - h.wide(h.bold, name, 32) / 2, y + dy + 11, 32, lit ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
          }
          const bool shift = down(raylib::KEY_LEFT_SHIFT, g.you.keys.hurry), space = down(raylib::KEY_SPACE, g.you.keys.tap);
          h.box(x, y + 124, 86, 46, shift ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
          h.write(h.bold, "Shift", x + 43 - h.wide(h.bold, "Shift", 26) / 2, y + 134, 26, shift ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
          h.box(x + 94, y + 124, 84, 46, space ? Hud::CHALK : raylib::Color{58, 58, 56, 255});
          h.write(h.bold, "Space", x + 136 - h.wide(h.bold, "Space", 26) / 2, y + 134, 26, space ? raylib::Color{13, 13, 14, 255} : Hud::FAR);
        },
    .usual = 0,
}};

}  // namespace keys_on_screen

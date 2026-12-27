#pragma once
// The moment it ended, kept as a still beside the card. The doors, the platform edge and
// whoever was in the way, exactly as the camera saw them.

namespace photo_finish {

raylib::Texture2D photo{};
bool have = false;

inline Idea idea{{
    .name = "photo_finish",
    .about = "a still of the moment the trip ended",
    .start = [](Game &) { have = false; },
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.state < Trip::MADE_IT) return;
          if (!have) {
            have = true;
            if (!photo.id) {
              glGenTextures(1, &photo.id);
              photo.width = g.film.out.w, photo.height = g.film.out.h, photo.mipmaps = 1, photo.format = raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8;
            }
            glBindTexture(GL_TEXTURE_2D, photo.id);
            glCopyTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, 0, 0, g.film.out.w, g.film.out.h, 0);
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR), glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
            glBindTexture(GL_TEXTURE_2D, 0);
          }
          const auto at = h.board(300);
          if (!at) return;
          h.write(h.bold, g.trip.state == Trip::MADE_IT ? "The moment you made it" : "The moment it ended", at->x + 22, at->y + 18, 30, Hud::CHALK);
          raylib::DrawTexturePro(photo, {0, 0, static_cast<float>(photo.width), -static_cast<float>(photo.height)}, {(at->x + 18) * h.u, (at->y + 72) * h.u, (Hud::BOARD_WIDE - 36) * h.u, (Hud::BOARD_WIDE - 36) * 9 / 16 * h.u}, {0, 0}, 0, {255, 255, 255, 255});
        },
}};

}  // namespace photo_finish

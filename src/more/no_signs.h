#pragma once
// Every hanging board, wall tablet, plate and arrival clock is blank. The tile and the
// columns still tell you where you are, if you know the station.

namespace no_signs {

inline modes::Added mode{modes::Mode{
    .id = "no_signs",
    .number = 4,
    .order = 40,
    .label = "No signs",
    .detail = "",
    .color = {238, 53, 46, 255},
}};

inline GLuint dark() {
  static GLuint texture = [] {
    GLuint t = 0;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    const uint8_t dot[4] = {18, 18, 20, 255};
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, dot);
    gpu::sampling(GL_TEXTURE_2D, false, GL_REPEAT);
    return t;
  }();
  return texture;
}

inline Idea idea{{
    .name = "no_signs",
    .about = "blank signs while the circle is lit",
    .things = [](Game &g, const View &, const Zones &) {
      static std::map<Piece::Part *, std::pair<GLuint, float>> was;
      static constexpr const char *SIGNS[] = {"signs", "sign_board", "car_sign", "car_led", "screens", "tablets", "plates"};
      const bool blank = g.mode().set & mode.what.set;
      for (auto &[name, piece] : g.station->rooms.pieces)
        for (Piece::Part &part : piece.parts)
          if (std::ranges::any_of(SIGNS, [&](const char *s) { return part.name == s; })) {
            if (!was.contains(&part)) was[&part] = {part.color, part.look.glow};
            part.color = blank ? dark() : was[&part].first, part.look.glow = blank ? 0 : was[&part].second;
          }
    },
}};

}  // namespace no_signs

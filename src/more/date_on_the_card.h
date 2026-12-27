#pragma once
// A stamp on the HurryCard with the day you ran it, a little crooked the way a stamp lands.
#include <ctime>

namespace date_on_the_card {

inline Idea idea{{
    .name = "date_on_the_card",
    .about = "the card is stamped with the date",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::MADE_IT || g.trip.lasted() - g.trip.time < .45f) return;
          const float below = (g.trip.perfect > 0 ? 52.f : 0.f) + (g.best.time > 0 ? 52.f : 0.f);
          const float cx = w < 1460 ? w / 2 : std::min(w / 2, w - 545 - Card::W / 2), cy = (high - below) / 2;
          const float x = cx + 252, y = cy - 202, angle = -11, u = h.u;
          const raylib::Color ink{0, 72, 140, 225};
          // The frame, drawn as four turned bars so it can sit at an angle.
          for (const auto &[dx, dy, bw, bh] : {std::tuple{-118.f, -46.f, 236.f, 5.f}, {-118.f, 41.f, 236.f, 5.f}, {-118.f, -46.f, 5.f, 92.f}, {113.f, -46.f, 5.f, 92.f}})
            raylib::DrawRectanglePro({x * u, y * u, bw * u, bh * u}, {-dx * u, -dy * u}, angle, ink);
          const std::time_t t = std::time(nullptr);
          char day[32];
          std::strftime(day, sizeof(day), "%d %b %Y", std::localtime(&t));
          for (char &c : day) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
          auto stamp = [&](const std::string &words, float size, float dy) {
            raylib::DrawTextPro(h.bold, words.c_str(), {x * u, y * u}, {h.wide(h.bold, words, size) / 2 * u, -dy * u}, angle, size * u, 2 * u, ink);
          };
          stamp(day, 38, -34);
          stamp("14 ST-UNION SQ", 24, 8);
        },
}};

}  // namespace date_on_the_card

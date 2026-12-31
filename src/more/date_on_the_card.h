#pragma once
// A stamp on the HurryCard with the day you ran it, a little crooked the way a stamp lands.
#include <ctime>

namespace date_on_the_card {

inline Idea idea{{
    .name = "date_on_the_card",
    .about = "the card is stamped with the date", .part = true,
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::MADE_IT || g.trip.lasted() - g.trip.time < .45f) return;
          const float below = (g.trip.perfect > 0 ? 52.f : 0.f) + (g.best.time > 0 ? 52.f : 0.f);
          const float cx = w < 1460 ? w / 2 : std::min(w / 2, w - 545 - Card::W / 2), cy = (high - below) / 2;
          const float x = cx + 134, y = cy - 231, angle = -9, u = h.u;  // over the time and under the edge, clear of both
          const raylib::Color ink{0, 72, 140, 225};
          // The frame, drawn as four turned bars so it can sit at an angle.
          for (const auto &[dx, dy, bw, bh] : {std::tuple{-104.f, -35.f, 208.f, 4.f}, {-104.f, 31.f, 208.f, 4.f}, {-104.f, -35.f, 4.f, 70.f}, {100.f, -35.f, 4.f, 70.f}})
            raylib::DrawRectanglePro({x * u, y * u, bw * u, bh * u}, {-dx * u, -dy * u}, angle, ink);
          std::string day = daily::today().seed();  // New York's day, not this computer's time zone
          day = day.substr(6, 2) + " " + daily::today().short_said().substr(0, 3) + " " + day.substr(0, 4);
          for (char &c : day) c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
          std::string where = !g.station || g.station->name == "union_sq" ? "14 ST-UNION SQ" : g.station->name == "times_sq" ? "TIMES SQ-42 ST" : g.station->name == "fulton_st" ? "FULTON ST" : g.station->name;
          for (char &c : where) c = c == '_' ? ' ' : static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
          auto stamp = [&](const std::string &words, float size, float dy) {
            const float wide = h.wide(h.bold, words, size) + 2 * static_cast<float>(words.size() - 1);
            raylib::DrawTextPro(h.bold, words.c_str(), {x * u, y * u}, {wide / 2 * u, -dy * u}, angle, size * u, 2 * u, ink);
          };
          stamp(day, 30, -27);
          stamp(where, 19, 6);
        },
}};

}  // namespace date_on_the_card

#pragma once
// A camcorder tape: soft picture, color that arrives late and bleeds, noise at the bottom, and the date burned in.

static Idea tape_1994_idea{{
    .name = "tape_1994",
    .about = "Tape from 1994",
    .things = [](Game &g, const View &, const Zones &) { g.film.looks.push_back("tape_1994"); },
    .hud =
        [](Game &g, Hud &h, float w, float height) {
          const int seconds = 7 * 3600 + 3 * 60 + 24 + static_cast<int>(std::max(0.f, g.trip.clock + 6.5f));
          const std::string when = std::format("PM {}:{:02}:{:02}", seconds / 3600, seconds / 60 % 60, seconds % 60);
          const raylib::Color amber{255, 176, 64, 235};
          h.write(h.plain, when, w - 70 - h.wide(h.plain, when, 40), height - 150, 40, amber);
          h.write(h.plain, "DEC. 27 1994", w - 70 - h.wide(h.plain, "DEC. 27 1994", 40), height - 102, 40, amber);
        },
    .usual = 0,
}};

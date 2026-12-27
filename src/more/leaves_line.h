#pragma once
// The white line on top of your train's board is the time you have left. It gets shorter as the
// train gets closer to going, turns red, and flashes through the last five seconds.

namespace leaves_line {

inline Idea idea{{
    .name = "leaves_line",
    .about = "the line on your train's board is the time you have left",
    .hud =
        [](Game &g, Hud &h, float, float) {
          if (g.trip.state != Trip::WALKING) return;
          const FloorPlan &plan = *g.floor;
          const bool out_to = g.trip.boards < 0;
          const std::string toward = out_to ? plan.goals[g.trip.to].label : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)].toward;
          const float wide = h.wide(h.bold, toward, 46) + 142;
          float until = g.trip.next_leaves(), from = 0;
          if (!out_to)
            for (const Train::Visit &v : g.trip.trains[static_cast<size_t>(g.trip.boards)].visits)
              if (v.service == g.trip.want && v.leaves <= g.trip.clock) from = v.leaves;
          if (until <= from) return;
          const float left = std::clamp((until - g.trip.clock) / (until - from), 0.f, 1.f), seconds = until - g.trip.clock;
          const bool flash = seconds < 5 && std::fmod(g.trip.clock, .8f) < .45f;
          h.box(36, 36, wide, 10, {70, 70, 68, 255});
          h.box(36, 36, wide * left, 10, g.trip.missed || seconds < 15 ? Hud::ALERT : Hud::CHALK);
          if (flash) {
            const raylib::Color red = Hud::ALERT;
            h.box(30, 30, wide + 12, 6, red), h.box(30, 148, wide + 12, 6, red), h.box(30, 30, 6, 124, red), h.box(36 + wide, 30, 6, 124, red);
            const std::string words = "Doors closing";
            h.box(36, 212, h.wide(h.bold, words, 30) + 36, 52, Hud::BOARD);
            h.write(h.bold, words, 54, 223, 30, red);
          }
        },
}};

}  // namespace leaves_line

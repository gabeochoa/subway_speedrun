#pragma once
// Bigger boards for people who need bigger writing. The train, the clock and the splits are drawn
// again at the size you chose, in the same places and the same sign language.

namespace big_boards {

Setting scale{"text_scale", "how much bigger the boards are", 1.4f, 1, 1.6f};

inline Idea idea{{
    .name = "big_boards",
    .about = "bigger writing, from the usual size up to well past it",
    .hud =
        [](Game &g, Hud &h, float w, float) {
          if (g.trip.state != Trip::WALKING) return;
          const float s = scale;
          const FloorPlan &plan = *g.floor;
          const bool out_to = g.trip.boards < 0;
          const Service street{"", "#FFFFFF", "", "#000000", plan.goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
          // Your train.
          const float tw = (h.wide(h.bold, to.toward, 46) + 142) * s;
          h.box(36, 36, tw, 112 * s, Hud::BOARD), h.box(36, 36 + 6 * s, tw, 3 * s, Hud::CHALK);
          h.bullet(to, 36 + 50 * s, 36 + 60 * s, 33 * s);
          h.write(h.bold, to.toward, 36 + 100 * s, 36 + 20 * s, 46 * s, Hud::CHALK);
          const float until = g.trip.next_leaves() - g.trip.clock;
          h.write(h.plain, g.trip.missed ? (out_to ? "You are late" : "You missed it. Next one in " + Hud::left(until)) : (out_to ? "Be out in " : "7:05, leaves in ") + Hud::left(until), 36 + 101 * s, 36 + 68 * s, 30 * s, g.trip.missed || until < 15 ? Hud::ALERT : Hud::SOFT);
          // The clock and the splits.
          const float wide = 460 * s, x = w - 36 - wide, edge = w - 36 - 18 * s, top = 36;
          h.box(x, top, wide, 84 * s, Hud::BOARD), h.box(x, top + 6 * s, wide, 3 * s, Hud::CHALK);
          const std::string now = Hud::timer(std::max(0.f, g.trip.lasted()));
          h.write(h.plain, std::format("Seed {}", g.options.seed.name), x + 18 * s, top + 28 * s, 28 * s, Hud::SOFT);
          h.write(h.bold, now, edge - h.wide(h.bold, now, 64 * s), top + 12 * s, 64 * s, Hud::CHALK);
          const std::vector<Splits::Gate> ahead = g.to_beat.ahead_of(g.splits);
          float y = top + 84 * s, was = 0;
          auto row = [&](const Splits::Gate &gate, raylib::Color ink, raylib::Color back) {
            h.box(x, y, wide, 42 * s, back);
            const std::string name = gate.place == Splits::END ? (out_to ? "Out" : "On the (" + to.letter + ")") : plan.places[static_cast<size_t>(gate.place)];
            h.label(plan, name, x + 18 * s, y + 7 * s, 28 * s, ink);
            const std::string at = Hud::timer(gate.time);
            h.write(h.plain, at, edge - h.wide(h.plain, at, 28 * s), y + 7 * s, 28 * s, ink);
            y += 42 * s;
          };
          size_t skip = g.splits.gates.size() + ahead.size() > 8 ? std::min(g.splits.gates.size(), g.splits.gates.size() + ahead.size() - 8) : 0;
          for (; skip < g.splits.gates.size(); skip++) {
            const Splits::Gate &gate = g.splits.gates[skip];
            const float row_y = y;
            row(gate, Hud::CHALK, Hud::BOARD);
            if (gate.raced) h.write(h.bold, Hud::behind(gate.off), edge - 112 * s - h.wide(h.bold, Hud::behind(gate.off), 28 * s), row_y + 7 * s, 28 * s, Hud::pace(gate.off, was, gate.gold)), was = gate.off;
          }
          for (size_t i = 0; i < ahead.size(); i++) row(ahead[i], i == 0 ? Hud::CHALK : Hud::FAR, i == 0 ? raylib::Color{38, 62, 116, 240} : Hud::BOARD);
        },
    .usual = 0,
}};

}  // namespace big_boards

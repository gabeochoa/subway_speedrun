#pragma once
// A tall window gets a tall board at the end, instead of a landscape card squeezed into the
// middle of a phone-shaped picture. Same sign language, read top to bottom.

namespace tall_card_board {

inline Idea idea{{
    .name = "tall_card_board",
    .about = "a tall end board for a tall window",
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state < Trip::MADE_IT || high <= w * 1.15f) return;
          const FloorPlan &plan = *g.floor;
          static constexpr const char *NAME[] = {"No medal", "Bronze", "Silver", "Gold", "Top time"};
          static constexpr raylib::Color COLOR[] = {{110, 110, 106, 255}, {196, 116, 60, 255}, {186, 196, 204, 255}, {246, 190, 40, 255}, {28, 160, 98, 255}};
          const float x = 42, wide = w - 84, y = 120;
          h.box(x, y, wide, high - 240, {13, 13, 14, 255}), h.box(x, y + 12, wide, 5, Hud::CHALK);
          const bool out_to = g.trip.boards < 0;
          const Service street{"", "#FFFFFF", "", "#000000", plan.goals[g.trip.to].label, "Up to the street"}, &to = out_to ? street : plan.trains[static_cast<size_t>(g.trip.boards)].services[static_cast<size_t>(g.trip.want)];
          h.bullet(to, x + 92, y + 118, 58);
          float size = 58;
          while (h.wide(h.bold, to.toward, size) > wide - 190) size -= 2;
          h.write(h.bold, to.toward, x + 176, y + 118 - size * .54f, size, Hud::CHALK);
          h.write(h.plain, to.bound, x + 178, y + 132 + size * .3f, 34, Hud::SOFT);
          const std::string big = g.trip.state == Trip::MADE_IT ? Hud::timer(g.trip.time) : g.trip.state == Trip::OUTSIDE ? "Wrong way out" : "Wrong train";
          float big_size = 150;
          while (h.wide(h.bold, big, big_size) > wide - 80) big_size -= 4;
          h.write(h.bold, big, w / 2 - h.wide(h.bold, big, big_size) / 2, y + 250, big_size, Hud::CHALK);
          if (g.trip.state == Trip::MADE_IT && g.trip.perfect > 0) {
            const Trip::Medal m = g.trip.medal();
            const float mw = h.wide(h.bold, NAME[m], 48) + 58;
            h.box(w / 2 - mw / 2, y + 450, 34, 34, COLOR[m]);
            h.write(h.bold, NAME[m], w / 2 - mw / 2 + 58, y + 440, 48, Hud::CHALK);
            const std::string next = m == Trip::Top ? "As good as the computer" : std::format("{} is {}", NAME[m + 1], Hud::timer(g.trip.needed(static_cast<Trip::Medal>(m + 1))));
            h.write(h.plain, next, w / 2 - h.wide(h.plain, next, 36) / 2, y + 522, 36, Hud::SOFT);
          }
          float row = y + 640;
          h.box(x + 36, row - 28, wide - 72, 3, {90, 90, 86, 255});
          for (const Splits::Gate &gate : g.splits.gates) {
            if (row > high - 300) break;
            const std::string name = gate.place == Splits::END ? (out_to ? "Out" : "On the (" + to.letter + ")") : plan.places[static_cast<size_t>(gate.place)];
            h.label(plan, name, x + 36, row, 36, Hud::SOFT);
            const std::string at = Hud::timer(gate.time);
            h.write(h.bold, at, x + wide - 36 - h.wide(h.bold, at, 38), row - 2, 38, Hud::CHALK);
            row += 64;
          }
          const std::string seed = std::format("Seed {}", g.options.seed.name);
          h.write(h.bold, seed, x + 36, high - 220, 38, Hud::CHALK);
          h.write(h.plain, "R  again      N  new trip      T  type a seed", x + 36, high - 158, 34, Hud::SOFT);
        },
}};

}  // namespace tall_card_board

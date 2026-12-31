#pragma once
// One lit screen on the mezzanine takes turns: train times, an ad, then the weekend notice.
// The halfway pictures are painted blends, so each change fades instead of cutting.
static Idea screens_that_change({
    .name = "screens_that_change",
    .about = "A mezzanine screen cycles through trains, an ad and a notice", .part = true,
    .things =
        [](Game &g, const View &, const Zones &) {
          static constexpr const char *FACES[] = {"screens_that_change", "change_screen_1", "change_screen_2",
                                                  "change_screen_3", "change_screen_4", "change_screen_5"};
          if (!g.riding() || g.station->name != "union_sq") return;
          const float t = std::fmod(g.crowd.time(), 18.f);
          const int face = static_cast<int>(t / 6.f) * 2 + (std::fmod(t, 6.f) > 5.4f ? 1 : 0);
          const Game::Place at = g.place("strip", -27.10f, 67.30f);
          for (int i = 0; i < 6; i++) {
            auto &placed = g.station->rooms.piece(FACES[i]).placed;
            placed.clear();
            if (i == face % 6) placed.push_back(Game::stands(at, 70));
          }
        }});

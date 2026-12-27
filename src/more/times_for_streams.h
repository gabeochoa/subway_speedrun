#pragma once
// Small text files a stream can read: the clock, the last split and the seed, rewritten as the
// trip goes. Off unless somebody is actually showing their runs.

namespace times_for_streams {

float next = 0;

inline Idea idea{{
    .name = "times_for_streams",
    .about = "the clock and splits as text files for a stream",
    .start = [](Game &) { next = 0; },
    .step =
        [](Game &g) {
          if (g.trip.clock < next) return;
          next = g.trip.clock + .25f;
          const std::filesystem::path folder = Tape::shelf("any").parent_path().parent_path() / "stream";
          std::error_code failed;
          std::filesystem::create_directories(folder, failed);
          std::ofstream(folder / "clock.txt") << Hud::timer(std::max(0.f, g.trip.state >= Trip::MADE_IT ? g.trip.time : g.trip.lasted())) << '\n';
          std::ofstream(folder / "seed.txt") << g.options.seed.name << '\n';
          std::ofstream split(folder / "split.txt");
          if (!g.splits.gates.empty()) {
            const Splits::Gate &gate = g.splits.gates.back();
            split << (gate.place == Splits::END ? "Done" : g.floor->places[static_cast<size_t>(gate.place)]) << ' ' << Hud::timer(gate.time);
            if (gate.raced) split << ' ' << Hud::behind(gate.off);
            split << '\n';
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (g.trip.state != Trip::WALKING) return;
          const std::string words = "Stream files are live";
          h.box(w - 36 - h.wide(h.plain, words, 25) - 36, high - 86, h.wide(h.plain, words, 25) + 36, 52, Hud::BOARD);
          h.write(h.plain, words, w - 36 - h.wide(h.plain, words, 25) - 18, high - 73, 25, Hud::SOFT);
        },
    .usual = 0,
}};

}  // namespace times_for_streams

#pragma once
// Practice mode. One switch, in the menu settings, after / or on Z, and while it is on no run
// counts. Hold Q and everything goes back up to ten seconds, people and trains and all. J keeps
// a spot and moment of your own, and K puts you back there as often as you like. The tools join
// the mode in src/more.h, so the next one is one line and gets the sign and the not counting
// for nothing.

namespace practice_mode {

// Going back, a moment every quarter of a second for ten seconds.
struct Moment {
  Run run;
  Splits splits;
  size_t tape = 0;
};
struct Rewind {
  std::vector<Moment> kept;
  float going_back_to = 1e9f;
  bool going = false;
} rewind;

void keep(Game &g) {
  while (!rewind.kept.empty() && rewind.kept.back().run.trip.clock > g.trip.clock) rewind.kept.pop_back();  // a kept spot can put you behind these
  if (!rewind.kept.empty() && g.trip.clock - rewind.kept.back().run.trip.clock < .25f) return;
  rewind.kept.push_back({static_cast<Run &>(g), g.splits, g.tape.steps.size()});
  while (rewind.kept.size() > 1 && g.trip.clock - rewind.kept.front().run.trip.clock > 10.2f) rewind.kept.erase(rewind.kept.begin());
}
void back_to(Game &g, const Run &run, const Splits &splits) {
  const float behind = g.behind;
  static_cast<Run &>(g) = run;
  g.splits = splits, g.behind = behind, g.over = false, g.by_hand = false, g.fresh = true;
  g.doors();
}

// A spot of your own, and how the tries from it went.
struct Spot {
  std::optional<Run> kept;
  Splits splits;
  float at = 0, last = 0, best = 0;
  bool trying = false;
} spot;

static bool rewinding = Practice::join({
    .start = [](Game &g) { rewind = {}, keep(g); },
    .step = [](Game &g) { if (!rewind.going) keep(g); },
    .press =
        [](Game &g) {
          const bool held = controls::down("rewind") && !rewind.kept.empty() && g.trip.state == Trip::WALKING && !g.watching;
          if (held) {
            if (!rewind.going) rewind.going_back_to = g.trip.clock;
            rewind.going = true;
            rewind.going_back_to = std::max(rewind.kept.front().run.trip.clock, rewind.going_back_to - .055f);
            size_t at = 0;
            while (at + 1 < rewind.kept.size() && rewind.kept[at + 1].run.trip.clock <= rewind.going_back_to) at++;
            const size_t tape = rewind.kept[at].tape;
            back_to(g, rewind.kept[at].run, rewind.kept[at].splits);
            g.tape.steps.resize(std::min(g.tape.steps.size(), tape));
          } else rewind.going = false;
        },
    .line = [](Game &g) { return rewind.going ? std::format("{}  rewinding, {:.1f}s kept", controls::prompt("rewind"), rewind.kept.empty() ? 0.f : std::max(0.f, g.trip.clock - rewind.kept.front().run.trip.clock)) : controls::prompt("rewind") + "  hold to rewind"; },
});

static bool spotted = Practice::join({
    .start = [](Game &) { spot = {}; },
    .step =
        [](Game &g) {
          if (!spot.trying || g.trip.state < Trip::MADE_IT) return;
          spot.trying = false, spot.last = g.trip.time - spot.at;
          if (g.trip.state == Trip::MADE_IT && (!spot.best || spot.last < spot.best)) spot.best = spot.last;
        },
    .press =
        [](Game &g) {
          if (g.watching || (g.trip.state != Trip::WALKING && g.trip.state < Trip::MADE_IT)) return;
          if (controls::pressed("keep_spot") && g.trip.state == Trip::WALKING) spot.kept = static_cast<Run &>(g), spot.splits = g.splits, spot.at = g.trip.lasted(), spot.last = spot.best = 0, spot.trying = true;
          if (controls::pressed("spot") && spot.kept) {
            if (spot.trying) spot.last = g.trip.lasted() - spot.at;
            back_to(g, *spot.kept, spot.splits);
            g.tape = {}, spot.trying = true;
          }
        },
    .line =
        [](Game &g) {
          if (!spot.kept) return std::format("{}  keep a spot      {}  go back to it", controls::prompt("keep_spot"), controls::prompt("spot"));
          std::string words = std::format("{}  again      {:.2f}s from the spot", controls::prompt("spot"), std::max(0.f, (g.trip.state >= Trip::MADE_IT ? g.trip.time : g.trip.lasted()) - spot.at));
          if (spot.best) words += std::format("      best {:.2f}", spot.best);
          else if (spot.last) words += std::format("      last {:.2f}", spot.last);
          return words;
        },
});

std::string whose;
void fresh(Game &g) {
  // Turning the mode on in the middle of another trip must not bring an old spot with it.
  const std::string trip = std::format("{}:{}:{}:{}:{}", g.options.seed.name, g.station ? g.station->name : "", g.options.people, g.trip.from, g.trip.to);
  if (trip == whose) return;
  whose = trip;
  for (const Practice::Tool &tool : Practice::tools())
    if (tool.start) tool.start(g);
}

inline Idea idea{{
    .name = "practice_mode",
    .about = "Rewind and go back to a spot. Runs do not count. Z, or practice after /",
    .start =
        [](Game &g) {
          whose.clear(), fresh(g), g.by_hand = false;
        },
    .step =
        [](Game &g) {
          fresh(g), g.by_hand = false;  // nothing done in here is a time
          for (const Practice::Tool &tool : Practice::tools())
            if (tool.step) tool.step(g);
        },
    .keys =
        [](Game &g) {
          fresh(g);
          for (const Practice::Tool &tool : Practice::tools())
            if (tool.press) tool.press(g);
        },
    .hud =
        [](Game &g, Hud &h, float, float high) {
          if (g.watching) return;
          const float wide = 400, tall = 72 + 38 * static_cast<float>(Practice::tools().size()), x = 36, y = high - 100 - tall;
          h.pages.foot = std::min(h.pages.foot, y - 14);  // the boards page before they reach this
          h.box(x, y, wide, tall, Hud::BOARD), h.box(x, y, 6, tall, {246, 190, 40, 255});
          h.write(h.bold, "Practice mode", x + 24, y + 14, 34, Hud::CHALK);
          const std::string off = controls::prompt("practice") + " leaves";
          h.write(h.plain, off, x + wide - 20 - h.wide(h.plain, off, 25), y + 20, 25, Hud::FAR);
          h.write(h.plain, "Runs do not count", x + 24, y + 50, 25, {246, 190, 40, 255});
          float row = y + 82;
          for (const Practice::Tool &tool : Practice::tools()) {
            if (!tool.line) continue;
            const std::string words = tool.line(g);
            float size = 27;
            while (size > 19 && h.wide(h.plain, words, size) > wide - 44) size -= 1;
            h.write(h.plain, words, x + 24, row, size, Hud::SOFT);
            row += 38;
          }
        },
    .usual = 0,
}};

}  // namespace practice_mode

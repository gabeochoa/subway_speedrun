#pragma once
#include <ranges>
// A replay you can wind. The game keeps the whole station every couple of seconds while a run
// plays back, so left and right really go back and forward, crowd and all.

namespace replay_wind {

struct Moment { float clock; Run run; Splits splits; };
std::vector<Moment> moments;
const char *was = nullptr;
bool paused = false;
float longest = 0;

void go(Game &g, float clock) {
  clock = std::clamp(clock, -Trip::RIDE, longest > 0 ? longest + 2 : g.trip.clock + 5);
  if (clock < g.trip.clock) {
    auto it = std::ranges::find_if(std::views::reverse(moments), [&](const Moment &m) { return m.clock <= clock; });
    if (it == std::views::reverse(moments).end()) return;
    static_cast<Run &>(g) = it->run, g.splits = it->splits, g.fresh = true;
  }
  if (clock > g.trip.clock) {
    const auto stop = g.stop;
    g.stop = [&] { return g.trip.clock >= clock; };
    g.tick(clock - g.trip.clock + .1f);
    g.stop = stop;
  }
}

inline Idea idea{{
    .name = "replay_wind",
    .about = "wind a replay back and forward", .part = true,
    .start = [](Game &g) { if (paused) g.stop = {}; moments.clear(), was = nullptr, paused = false, longest = 0; },
    .step =
        [](Game &g) {
          if (!g.watching || g.mode().chains) return void(was = nullptr);  // a chain has more than one trip in it, and this only knows one clock per trip
          if (was != g.watching) moments.clear(), was = g.watching, longest = g.you.alone ? g.perfect.time : g.best.time;
          if (moments.empty() || g.trip.clock >= moments.back().clock + 2) moments.push_back({g.trip.clock, static_cast<const Run &>(g), g.splits});
        },
    .keys =
        [](Game &g) {
          if (!g.watching || g.mode().chains) return;
          if (controls::pressed("replay_back")) paused = false, g.stop = {}, go(g, g.trip.clock - 5);
          if (controls::pressed("replay_forward")) paused = false, g.stop = {}, go(g, g.trip.clock + 5);
          if (controls::pressed("replay_pause") && !g.options.scripted) {
            paused = !paused;
            g.stop = paused ? std::function<bool()>([] { return true; }) : std::function<bool()>{};
          }
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (!g.watching || longest <= 0) return;
          const float x = w / 2 - 460, wide = 920, y = high - 104;
          h.box(x, y, wide, 72, Hud::BOARD), h.box(x, y + 5, wide, 3, Hud::CHALK);
          const float from = x + 24, room = wide - 48;
          h.box(from, y + 42, room, 6, {86, 86, 82, 255});
          const float done = std::clamp(g.trip.lasted() / longest, 0.f, 1.f);
          h.box(from, y + 42, room * done, 6, Hud::CHALK);
          for (const Splits::Gate &gate : g.splits.gates) h.box(from + room * std::clamp(gate.time / longest, 0.f, 1.f) - 2, y + 34, 4, 22, {246, 190, 40, 255});
          if (!moments.empty())
            for (const Splits::Gate &gate : moments.back().splits.gates) h.box(from + room * std::clamp(gate.time / longest, 0.f, 1.f) - 2, y + 34, 4, 22, {150, 150, 146, 255});
          h.write(h.plain, paused ? "Stopped   space goes on" : "Left and right wind it   space stops it", from, y + 10, 25, Hud::SOFT);
          const std::string when = std::format("{} of {}", Hud::timer(std::max(0.f, g.trip.lasted())), Hud::timer(longest));
          h.write(h.bold, when, x + wide - 24 - h.wide(h.bold, when, 27), y + 9, 27, Hud::CHALK);
        },
}};

}  // namespace replay_wind

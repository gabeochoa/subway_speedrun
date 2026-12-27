#pragma once
// F6 shows how long the recent frames really took. A number says the average and hides the one
// frame that juddered; the graph keeps it where you can see it.
#include <chrono>

namespace frame_graph {

std::vector<float> frames;
std::chrono::steady_clock::time_point last;
bool showing = false, have = false;

inline Idea idea{{
    .name = "frame_graph",
    .about = "F6 shows frames a second as a small graph",
    .keys = [](Game &) { showing ^= graphics::is_key_pressed(raylib::KEY_F6); },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          const auto now = std::chrono::steady_clock::now();
          if (have) {
            const float ms = std::chrono::duration<float, std::milli>(now - last).count();
            if (ms < 250) frames.push_back(ms);
            if (frames.size() > 150) frames.erase(frames.begin(), frames.end() - 150);
          }
          last = now, have = true;
          if (!showing || frames.empty()) return;
          const float wide = 460, x = w - 36 - wide, y = high - 258;
          h.box(x, y, wide, 222, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::CHALK);
          float total = 0, worst = 0;
          for (float ms : frames) total += ms, worst = std::max(worst, ms);
          const float mean = total / static_cast<float>(frames.size());
          h.write(h.bold, std::format("{:.0f} fps", 1000 / mean), x + 20, y + 18, 42, Hud::CHALK);
          const std::string detail = std::format("{:.1f} ms, worst {:.1f}", mean, worst);
          h.write(h.plain, detail, x + wide - 20 - h.wide(h.plain, detail, 28), y + 30, 28, Hud::SOFT);
          const float foot = y + 190, room = wide - 40, slot = room / 150;
          for (size_t i = 0; i < frames.size(); i++) {
            const float tall = std::min(108.f, frames[i] / 33.3f * 108);
            h.box(x + 20 + slot * static_cast<float>(i), foot - tall, std::max(1.5f, slot - .6f), tall, frames[i] > 20 ? Hud::ALERT : frames[i] > 16.7f ? raylib::Color{246, 190, 40, 255} : raylib::Color{52, 214, 104, 255});
          }
          h.box(x + 20, foot - 16.7f / 33.3f * 108, room, 2, {210, 210, 206, 180});
          h.box(x + 20, foot, room, 3, {160, 160, 156, 255});
          h.write(h.plain, std::format("{} people, {} on screen", g.crowd.count(), g.view.drawn), x + 20, foot + 6, 24, Hud::FAR);
          const std::string line = "60 fps line";
          h.write(h.plain, line, x + wide - 20 - h.wide(h.plain, line, 24), foot + 6, 24, Hud::FAR);
        },
}};

}  // namespace frame_graph

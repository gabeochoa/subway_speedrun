#pragma once
// The keys you need, one at a time and only until you have used them. A first trip should not
// begin with a table of controls, and a second one should not mention them at all.

namespace first_run_keys {

int stage = 0;       // 0 walk, 1 hurry, 2 restart, 3 nothing left to say
float shown = -1;
std::filesystem::path shelf() { return Tape::shelf("any").parent_path().parent_path() / "keys_learned.txt"; }
void learned(int next) {
  stage = next, shown = -1;
  std::error_code failed;
  std::filesystem::create_directories(shelf().parent_path(), failed);
  std::ofstream(shelf()) << stage << '\n';
}

inline Idea idea{{
    .name = "first_run_keys",
    .about = "the keys, one at a time, on your first trip",
    .start =
        [](Game &) {
          stage = 0, shown = -1;
          std::ifstream(shelf()) >> stage;
        },
    .step =
        [](Game &g) {
          if (stage == 2 && shown >= 0 && g.trip.lasted() - shown > 9) learned(3);
          if (stage < 0 || stage > 3) stage = 3;
        },
    .keys =
        [](Game &g) {
          if (g.watching) return;
          if (stage == 0 && (controls::down("forward") || controls::down("left") || controls::down("back") || controls::down("right") || g.you.keys.forward != 0 || g.you.keys.right != 0)) learned(1);
          else if (stage == 1 && controls::down("hurry")) learned(2);
          else if (stage == 2 && controls::pressed("again")) learned(3);
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (stage >= 3 || (stage == 1 && !g.mode().can_hurry) || g.trip.state != Trip::WALKING || g.watching) return;
          if (shown < 0) shown = g.trip.lasted();
          const bool pad = controls::last == afterhours::input::Device::Gamepad;
          const std::vector<std::string> caps = stage == 0 && pad ? std::vector<std::string>{"Left stick"} : stage == 0 ? std::vector<std::string>{controls::prompt("forward"), controls::prompt("left"), controls::prompt("back"), controls::prompt("right")} : std::vector<std::string>{controls::prompt(stage == 1 ? "hurry" : "again")};
          const std::string words = stage == 0 && pad ? "walk, and look with the right stick" : stage == 0 ? "walk, and look with the mouse" : stage == 1 ? "hurry, until you run out of breath" : "start the same trip again, any time";
          float caps_wide = 0;
          for (const std::string &c : caps) caps_wide += std::max(52.f, h.wide(h.bold, c, 32) + 28) + 10;
          const float wide = caps_wide + h.wide(h.plain, words, 32) + 64, x = w / 2 - wide / 2, y = high - 150;
          h.box(x, y, wide, 92, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::CHALK);
          float at = x + 24;
          for (const std::string &c : caps) {
            const float cw = std::max(52.f, h.wide(h.bold, c, 32) + 28);
            h.box(at, y + 20, cw, 52, Hud::CHALK);
            h.write(h.bold, c, at + cw / 2 - h.wide(h.bold, c, 32) / 2, y + 30, 32, {13, 13, 14, 255});
            at += cw + 10;
          }
          h.write(h.plain, words, at + 12, y + 31, 32, Hud::CHALK);
        },
}};

}  // namespace first_run_keys

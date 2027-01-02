#pragma once
// What a first trip needs, one thing at a time and only until it has been used. The signs
// come before hurrying: straight out of the doors is usually another track, and somebody
// told to hurry before they know where the way is written will do exactly that. A second
// trip should not mention any of it.

namespace first_run_keys {

int stage = 0;       // 0 walk, 1 read a sign, 2 hurry, 3 restart, 4 nothing left to say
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
          // A hint nobody takes up still gives way to the next one, and a trip where
          // nobody can hurry has nothing to say about hurrying.
          if (stage == 1 && shown >= 0 && g.trip.lasted() - shown > 12) learned(2);
          if (stage == 2 && shown >= 0 && g.trip.lasted() - shown > 12) learned(3);
          if (stage == 2 && !g.mode().can_hurry) learned(3);
          if (stage == 3 && shown >= 0 && g.trip.lasted() - shown > 9) learned(4);
          if (stage < 0 || stage > 4) stage = 4;
        },
    .keys =
        [](Game &g) {
          if (g.watching || g.trip.state != Trip::WALKING) return;
          if (stage == 0 && (controls::down("forward") || controls::down("left") || controls::down("back") || controls::down("right") || g.you.keys.forward != 0 || g.you.keys.right != 0)) learned(1);
          else if (stage == 1 && testing::platform_input::is_mouse_button_down(raylib::MOUSE_BUTTON_RIGHT)) learned(2);
          else if (stage == 2 && controls::down("hurry")) learned(3);
          else if (stage == 3 && controls::pressed("again")) learned(4);
        },
    .hud =
        [](Game &g, Hud &h, float w, float high) {
          if (stage >= 4 || g.watching) return;
          // Before the doors, the one thing worth saying is where the way is written.
          if (g.trip.state == Trip::RIDING) {
            if (stage) return;
            const std::string words = g.trip.came >= 0 ? "Get off here, then follow the hanging signs" : "Follow the hanging signs";
            const float wide = h.wide(h.plain, words, 32) + 64, x = w / 2 - wide / 2, y = high - 150;
            h.box(x, y, wide, 92, Hud::BOARD), h.box(x, y + 6, wide, 3, Hud::CHALK);
            h.write(h.plain, words, x + 32, y + 31, 32, Hud::CHALK);
            return;
          }
          if (g.trip.state != Trip::WALKING || h.at_gate) return;
          if (shown < 0) shown = g.trip.lasted();
          const bool pad = controls::last == afterhours::input::Device::Gamepad;
          const std::vector<std::string> caps = stage == 0 && pad ? std::vector<std::string>{"Left stick"} : stage == 0 ? std::vector<std::string>{controls::prompt("forward"), controls::prompt("left"), controls::prompt("back"), controls::prompt("right")} : stage == 1 ? std::vector<std::string>{pad ? "Right stick" : "Right mouse"} : std::vector<std::string>{controls::prompt(stage == 2 ? "hurry" : "again")};
          const std::string words = stage == 0 && pad ? "walk, and look with the right stick" : stage == 0 ? "walk, and look with the mouse" : stage == 1 && pad ? "look up at the hanging signs" : stage == 1 ? "hold to read a hanging sign" : stage == 2 ? "hurry, until you run out of breath" : "start the same trip again, any time";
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

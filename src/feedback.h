#pragma once
// Say what you think of what is in front of you. + stops everything and takes one line, and Enter keeps it in feedback/ with
// the picture you were looking at, where that was, and the keys that got you there, so that anybody can go and see the same.
#include "hud.h"
#include "tape.h"
#include "src/plugins/e2e_testing/platform_test_input.h"
#include <ctime>

struct Feedback {
  static constexpr size_t LONGEST = 400;
  bool open = false;
  std::string text;
  size_t at = 0;       // where the next letter goes
  std::string kept;    // the file of the last one, for as long as it says thank you
  std::chrono::steady_clock::time_point when{};
  std::vector<uint8_t> picture;
  static inline std::filesystem::path folder = "feedback";  // a test has one of its own

  static bool plus() {
    namespace graphics = afterhours::graphics;
    return graphics::is_key_pressed(raylib::KEY_EQUAL) || graphics::is_key_pressed(raylib::KEY_KP_ADD);
  }
  bool showing() const { return open || (!kept.empty() && std::chrono::steady_clock::now() - when < std::chrono::seconds(4)); }
  void show(std::vector<uint8_t> seen) {
    open = true, text.clear(), at = 0, picture = std::move(seen);
    while (afterhours::testing::platform_input::get_char_pressed() > 0) {}  // the + itself
  }

  // True once there is something to keep.
  bool type() {
    namespace graphics = afterhours::graphics;
    auto pressed = [](int key) { return graphics::is_key_pressed(key) || graphics::is_key_pressed_repeat(key); };
    auto held = [](int a, int b) { return graphics::is_key_down(a) || graphics::is_key_down(b); };
    const bool command = held(raylib::KEY_LEFT_SUPER, raylib::KEY_RIGHT_SUPER) || held(raylib::KEY_LEFT_CONTROL, raylib::KEY_RIGHT_CONTROL), word = held(raylib::KEY_LEFT_ALT, raylib::KEY_RIGHT_ALT);
    auto put = [&](std::string_view s) {
      for (const char c : s)
        if (text.size() < LONGEST && c >= 32 && c <= 126) text.insert(text.begin() + static_cast<std::ptrdiff_t>(at++), c);
    };
    for (int c; (c = afterhours::testing::platform_input::get_char_pressed()) > 0;)
      if (c < 128 && !command) put(std::string(1, static_cast<char>(c)));
    if (command && graphics::is_key_pressed(raylib::KEY_V))
      if (const char *copied = raylib::GetClipboardText()) put(copied);
    if (pressed(raylib::KEY_BACKSPACE) && at > 0) {
      const size_t to = command ? 0 : word ? back_a_word() : at - 1;
      text.erase(to, at - to), at = to;
    }
    if (pressed(raylib::KEY_LEFT) && at > 0) at = command ? 0 : word ? back_a_word() : at - 1;
    if (pressed(raylib::KEY_RIGHT) && at < text.size()) at = command ? text.size() : at + 1;
    if (graphics::is_key_pressed(raylib::KEY_ESCAPE)) return open = false, picture.clear(), false;
    if (!graphics::is_key_pressed(raylib::KEY_ENTER) && !graphics::is_key_pressed(raylib::KEY_KP_ENTER)) return false;
    open = false;
    if (text.find_first_not_of(' ') == std::string::npos) picture.clear();
    return text.find_first_not_of(' ') != std::string::npos;
  }

  // facts are lines of what was going on. A run from the keys goes along, and then the note says how to see it again.
  void keep(const std::vector<std::pair<std::string, std::string>> &facts, int w, int h, const Tape &run) {
    const std::time_t now = std::time(nullptr);
    char letters[32];
    std::strftime(letters, sizeof letters, "%Y%m%d-%H%M%S", std::localtime(&now));
    const std::string stamp = letters;
    std::error_code failed;
    std::filesystem::create_directories(folder, failed);
    std::string name = (folder / std::format("feedback-{}", stamp)).string();
    for (int k = 2; std::filesystem::exists(name + ".txt"); k++) name = (folder / std::format("feedback-{}-{}", stamp, k)).string();
    std::ofstream f(name + ".txt");
    f << "note: " << text << "\ntime: " << stamp << "\nversion: " << version() << '\n';
    for (const auto &[what, is] : facts) f << what << ": " << is << '\n';
    const bool shown = !picture.empty() && raylib::ExportImage({picture.data(), w, h, 1, raylib::PIXELFORMAT_UNCOMPRESSED_R8G8B8A8}, (name + ".png").c_str());
    f << "picture: " << (shown ? name + ".png" : "none") << '\n';
    if (!run.steps.empty()) run.save(name + ".run"), f << "run: " << name << ".run\n";
    kept = f.flush() ? name + ".txt" : "", when = std::chrono::steady_clock::now(), picture.clear();
  }

  void draw(const Hud &h, float w, float tall) const {
    static constexpr float SIZE = 36, STEP = 46;
    if (!open) {
      if (!showing()) return;
      const std::string thanks = "Saved on this computer. + again to say more";
      const float wide = std::min(w - 40, h.wide(h.plain, thanks, 26) + 48);
      return h.box((w - wide) / 2, tall - 92, wide, 58, Hud::BOARD), h.write(h.plain, thanks, (w - wide) / 2 + 24, tall - 77, 26, Hud::CHALK);
    }
    const float wide = std::min(w - 80, 1240.f), x = (w - wide) / 2;
    std::vector<std::pair<size_t, size_t>> rows{{0, 0}};  // where each line starts, and how long it is
    for (size_t i = 0; i < text.size(); i++) {
      auto &[from, n] = rows.back();
      n++;
      if (h.wide(h.plain, text.substr(from, n), SIZE) < wide - 72) continue;
      const size_t space = text.rfind(' ', i), cut = space != std::string::npos && space > from ? space + 1 : i;
      n = cut - from, rows.push_back({cut, i + 1 - cut});
    }
    const float high = 152 + STEP * static_cast<float>(rows.size()), y = tall * .30f;
    h.box(0, 0, w, tall, {0, 0, 0, 120}), h.box(x, y, wide, high, {13, 13, 14, 246}), h.box(x, y + 8, wide, 4, Hud::CHALK);
    h.write(h.plain, "What do you think?", x + 34, y + 28, 32, Hud::SOFT);
    for (const auto &[from, n] : rows) {
      const float line = y + 82 + STEP * static_cast<float>(&from - &rows[0].first) / 2;
      h.write(h.plain, text.substr(from, n), x + 34, line, SIZE, Hud::CHALK);
      if (at >= from && (at < from + n || from == rows.back().first)) h.box(x + 35 + h.wide(h.plain, text.substr(from, at - from), SIZE), line, 3, 40, Hud::CHALK);
    }
    h.write(h.plain, "Enter  keep it with this picture    Esc  back", x + 34, y + high - 50, 28, Hud::FAR);
  }

private:
  size_t back_a_word() const {
    size_t to = at;
    while (to > 0 && text[to - 1] == ' ') to--;
    while (to > 0 && text[to - 1] != ' ') to--;
    return to;
  }
  // Which commit this is, if it is played from a clone.
  static std::string version() {
    auto first_line = [](const std::filesystem::path &p) { std::ifstream f(p); std::string l; std::getline(f, l); return l; };
    const std::string head = first_line(".git/HEAD");
    if (!head.starts_with("ref: ")) return head.empty() ? "unknown" : head.substr(0, 9);
    if (const std::string there = first_line(".git/" + head.substr(5)); !there.empty()) return there.substr(0, 9);
    std::ifstream packed(".git/packed-refs");
    for (std::string l; std::getline(packed, l);)
      if (l.ends_with(' ' + head.substr(5))) return l.substr(0, 9);
    return "unknown";
  }
};

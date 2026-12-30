#pragma once
// Every action, its key and its controller button, through Afterhours input.
// Defaults are the keys the game always had. Changed keys live in controls.txt
// next to settings, in Afterhours' own binding words.
#include "paths.h"
#include "src/plugins/input_binding_codec.h"
#include "src/plugins/input_prompts.h"
#include <filesystem>
#include <cstdio>
#include <fstream>

namespace controls {
using Input = afterhours::input;
inline Input::Device last = Input::Device::KeyboardMouse;
inline Input::AxisEdges edges;
enum Where { Run = 1, Practice = 2, Replay = 4, End = 8, Menu = 16 };
struct Action { const char *id, *label; int where; Input::ValidInputs inputs; };
inline Input::AnyInput key(int k) { return Input::KeyChord{k}; }
inline Input::AnyInput pad(int b) { return static_cast<raylib::GamepadButton>(b); }
inline std::vector<Action> &all() {
  using namespace raylib;
  static std::vector<Action> a{
      {"forward", "Forward", Run, {key(KEY_W), key(KEY_UP)}},
      {"back", "Back", Run, {key(KEY_S), key(KEY_DOWN)}},
      {"left", "Left", Run, {key(KEY_A), key(KEY_LEFT)}},
      {"right", "Right", Run, {key(KEY_D), key(KEY_RIGHT)}},
      {"hurry", "Hurry", Run, {key(KEY_LEFT_SHIFT), pad(GAMEPAD_BUTTON_RIGHT_TRIGGER_2)}},
      {"tap", "Tap in", Run, {key(KEY_SPACE), pad(GAMEPAD_BUTTON_RIGHT_FACE_DOWN)}},
      {"again", "Start again", Run | End | Replay, {key(KEY_R), pad(GAMEPAD_BUTTON_RIGHT_FACE_UP)}},
      {"watch", "Watch the tool-assisted run", Run | Replay | End, {key(KEY_V), pad(GAMEPAD_BUTTON_RIGHT_FACE_LEFT)}},
      {"best", "Watch your best", Run | Replay | End, {key(KEY_B), pad(GAMEPAD_BUTTON_LEFT_TRIGGER_1)}},
      {"new_trip", "New trip", Run | Replay | End, {key(KEY_N), pad(GAMEPAD_BUTTON_RIGHT_TRIGGER_1)}},
      {"seed", "Type a seed", Run | Replay | End, {key(KEY_T)}},
      {"boards", "Next board", Run | Replay | End, {key(KEY_TAB), pad(GAMEPAD_BUTTON_MIDDLE_LEFT)}},
      {"menu", "Menu", Run | Replay | End, {key(KEY_ESCAPE), pad(GAMEPAD_BUTTON_MIDDLE_RIGHT)}},
      {"start", "Start", End | Menu, {key(KEY_ENTER), pad(GAMEPAD_BUTTON_RIGHT_FACE_DOWN)}},
      {"practice", "Practice", Run, {key(KEY_Z), pad(GAMEPAD_BUTTON_LEFT_THUMB)}},
      {"rewind", "Rewind", Run | Practice, {key(KEY_Q), pad(GAMEPAD_BUTTON_LEFT_TRIGGER_2)}},
      {"keep_spot", "Keep a spot", Run | Practice, {key(KEY_J), pad(GAMEPAD_BUTTON_LEFT_FACE_UP)}},
      {"spot", "Back to the spot", Run | Practice, {key(KEY_K), pad(GAMEPAD_BUTTON_LEFT_FACE_DOWN)}},
      {"save_card", "Save the card", End, {key(KEY_K)}},
      {"replay_back", "Replay back five seconds", Replay, {key(KEY_LEFT), pad(GAMEPAD_BUTTON_LEFT_FACE_LEFT)}},
      {"replay_forward", "Replay on five seconds", Replay, {key(KEY_RIGHT), pad(GAMEPAD_BUTTON_LEFT_FACE_RIGHT)}},
      {"replay_pause", "Pause a replay", Replay, {key(KEY_SPACE), pad(GAMEPAD_BUTTON_RIGHT_FACE_DOWN)}},
      {"camera", "Camera effects", Run | Replay | End, {key(KEY_C)}},
      {"mute", "Mute", Run | Replay | End, {key(KEY_M)}},
      {"ghost", "Ghost", Run, {key(KEY_G)}},
      {"race", "Splits against", Run, {key(KEY_I)}},
      {"others", "Watch the others", End, {key(KEY_O), pad(GAMEPAD_BUTTON_LEFT_FACE_RIGHT)}},
      {"others_back", "The one before", End, {key(KEY_LEFT), pad(GAMEPAD_BUTTON_LEFT_FACE_LEFT)}},
      {"copy", "Copy the day", End, {key(KEY_U)}},
      {"hide", "Hide the screen", Run | Replay | End, {key(KEY_F1)}},
      {"photo", "Photo mode", Run, {key(KEY_F2), pad(GAMEPAD_BUTTON_RIGHT_THUMB)}},
      {"cameras", "Station cameras", Replay, {key(KEY_F7)}},
  };
  return a;
}
// Layers in Afterhours live on an entity singleton, and this game has no entities,
// so an action says the situations it counts in. No two share a key or a button in one.
inline int listens(const Action &a) { return a.where & Practice ? a.where | Run : a.where & Run ? a.where | Practice : a.where; }
inline bool no_clashes(const std::vector<Action> &actions) {
  for (auto &a : actions) for (auto &b : actions) if (&a < &b && (listens(a) & listens(b)))
    for (auto &x : a.inputs) for (auto &y : b.inputs) if (x == y) return false;
  return true;
}
inline bool no_clashes() { return no_clashes(all()); }
inline Action *find(std::string_view id) {
  for (Action &a : all()) if (id == a.id) return &a;
  return nullptr;
}
inline void noted(const Input::ActionCheckResult &r) {
  if (r.activity.keyboard) last = Input::Device::KeyboardMouse;
  else if (r.activity.gamepad_button || r.activity.gamepad_axes) last = Input::Device::Gamepad;
}
inline bool pressed(std::string_view id) {
  const auto r = Input::check_single_action_pressed(0, find(id)->inputs, edges);
  noted(r);
  return r.value > 0;
}
inline bool down(std::string_view id) {
  const auto r = Input::check_single_action_down(0, find(id)->inputs, edges);
  noted(r);
  return r.value > 0;
}
inline int key_of(const Action &a) { return std::get<Input::KeyChord>(a.inputs[0]).key; }
inline std::string short_button_name(raylib::GamepadButton b) {
  using namespace raylib;
  switch (b) {
    case GAMEPAD_BUTTON_RIGHT_FACE_DOWN: return "A"; case GAMEPAD_BUTTON_RIGHT_FACE_RIGHT: return "B";
    case GAMEPAD_BUTTON_RIGHT_FACE_LEFT: return "X"; case GAMEPAD_BUTTON_RIGHT_FACE_UP: return "Y";
    case GAMEPAD_BUTTON_LEFT_FACE_UP: return "Up"; case GAMEPAD_BUTTON_LEFT_FACE_DOWN: return "Down";
    case GAMEPAD_BUTTON_LEFT_FACE_LEFT: return "Left"; case GAMEPAD_BUTTON_LEFT_FACE_RIGHT: return "Right";
    case GAMEPAD_BUTTON_MIDDLE_LEFT: return "Select"; case GAMEPAD_BUTTON_MIDDLE_RIGHT: return "Start";
    case GAMEPAD_BUTTON_LEFT_TRIGGER_1: return "LB"; case GAMEPAD_BUTTON_LEFT_TRIGGER_2: return "LT";
    case GAMEPAD_BUTTON_RIGHT_TRIGGER_1: return "RB"; case GAMEPAD_BUTTON_RIGHT_TRIGGER_2: return "RT";
    case GAMEPAD_BUTTON_LEFT_THUMB: return "LS"; case GAMEPAD_BUTTON_RIGHT_THUMB: return "RS";
    default: return "?";
  }
}
inline std::string short_key_name(int k) { return k == raylib::KEY_ESCAPE ? "Esc" : k == raylib::KEY_LEFT_SHIFT ? "Shift" : afterhours::input_prompts::key_label(k); }
inline std::string prompt(std::string_view id) {
  Action *a = find(id);
  if (last == Input::Device::Gamepad)
    for (auto &i : a->inputs) if (std::holds_alternative<raylib::GamepadButton>(i)) return short_button_name(std::get<raylib::GamepadButton>(i));
  return short_key_name(key_of(*a));
}
inline std::string button_of(const Action &a) {
  for (auto &i : a.inputs) if (std::holds_alternative<raylib::GamepadButton>(i)) return short_button_name(std::get<raylib::GamepadButton>(i));
  return "";
}
inline std::filesystem::path file;
inline bool fixed_key_conflict(const Action &a, int k, const std::vector<Action> &actions) {
  if (k == raylib::KEY_EQUAL || k == raylib::KEY_KP_ADD) return true;  // feedback, not on the page
  for (auto &other : actions)
    if (listens(a) & listens(other))
      for (size_t i = 1; i < other.inputs.size(); i++)
        if (auto *c = std::get_if<Input::KeyChord>(&other.inputs[i]); c && c->key == k) return true;
  return false;
}
// Cartographer's assign_binding: swap only where situations meet, refuse fixed
// second keys either way, go through all pairs, and only then keep it.
inline bool assign_binding(size_t index, int k) {
  if (index >= all().size() || k <= 0 || k >= 512 || fixed_key_conflict(all()[index], k, all())) return false;
  auto next = all();
  const int previous = key_of(next[index]);
  next[index].inputs[0] = key(k);
  for (size_t other = 0; other < next.size(); other++) {
    if (other == index || !(listens(next[index]) & listens(next[other])) || key_of(next[other]) != k) continue;
    if (fixed_key_conflict(next[other], previous, next)) return false;
    next[other].inputs[0] = key(previous);
  }
  if (!no_clashes(next)) return false;
  all() = next;
  return true;
}
inline std::string rebind(Action &a, int k) {
  const size_t index = static_cast<size_t>(&a - all().data());
  for (Action &other : all())
    if (&other != &a && (listens(a) & listens(other)))
      for (auto &i : other.inputs) if (auto *c = std::get_if<Input::KeyChord>(&i); c && c->key == k) return std::string("That key is ") + other.label;
  if (!assign_binding(index, k)) return "That key is the game's";
  const bool saved = paths::replace_file(file, [](std::ofstream &f) {
    for (Action &x : all()) {
      f << x.id;
      for (const std::string &w : afterhours::input_binding_codec::encode_bindings(x.inputs)) f << ' ' << w;
      f << '\n';
    }
  });
  // The key still works for this session; say plainly that it was not kept.
  return saved ? "" : "That key could not be saved";
}
inline void load(const std::filesystem::path &where) {
  file = where;
  std::ifstream f(file);
  std::vector<std::pair<std::string, int>> saved;
  for (std::string line; std::getline(f, line);) {
    std::istringstream in(line);
    std::string id;
    in >> id;
    std::vector<std::string> words;
    for (std::string w; in >> w;) words.push_back(w);
    if (auto got = afterhours::input_binding_codec::decode_bindings(words); got && !got->empty())
      if (auto *c = std::get_if<Input::KeyChord>(&(*got)[0])) saved.push_back({id, c->key});
  }
  // From the defaults, each saved difference through assign_binding, so a
  // broken file cannot make a clash either.
  for (auto &[id, k] : saved)
    if (Action *a = find(id); a && key_of(*a) != k) assign_binding(static_cast<size_t>(a - all().data()), k);
  if (!no_clashes()) std::fprintf(stderr, "two actions share a key or a button in one situation\n"), std::abort();
}
}  // namespace controls

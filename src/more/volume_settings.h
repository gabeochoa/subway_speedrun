#pragma once
// Three volumes rather than one, because people disagree about which part of a station is too
// much. The crowd is usually the one they want down and the trains are usually the one they don't.
// The game reads them before any idea speaks and Sounds applies them where a sound is played, so
// every sound in its table answers to one of them, or to Everything alone. While the Sound page
// is open the crowd and the trains are heard from the station behind the menu. Your own steps are
// silent there, so moving You plays one soft step at the level you just picked.
namespace volume_settings {
inline Setting crowd{"crowd_volume", "how loud other people are", 1, 0, 1.5f};
inline Setting trains{"train_volume", "how loud the trains are", 1, 0, 1.5f};
inline Setting mine{"your_volume", "how loud you are", 1, 0, 1.5f};
inline float said = 1, wait = 0;  // the level the last step was played at, and how long until another may be
inline Idea idea{{.name = "volume_settings", .about = "three volumes", .part = true, .heard = [](Game &g, Sounds &s, Sounds::Moment &m) {
  wait -= m.dt;
  if (!g.menu.open || g.menu.page != menu::Menu::SoundPage) return void(said = mine);
  if (mine == said || wait > 0) return;
  said = mine, wait = .18f;  // a drag crosses many levels, and a step for every one of them is a rattle
  s.once("step3", .30f);
}}};
}

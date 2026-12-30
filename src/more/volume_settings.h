#pragma once
// Three volumes rather than one, because people disagree about which part of a station is too
// much. The crowd is usually the one they want down and the trains are usually the one they don't.
namespace volume_settings {
inline Setting crowd{"crowd_volume", "how loud other people are", 1, 0, 1.5f};
inline Setting trains{"train_volume", "how loud the trains are", 1, 0, 1.5f};
inline Setting mine{"your_volume", "how loud you are", 1, 0, 1.5f};
inline Idea idea{{.name = "volume_settings", .about = "three volumes", .part = true, .heard = [](Game &, Sounds &, Sounds::Moment &m) {
  m.crowds *= crowd, m.trains *= trains, m.mine *= mine;
}}};
}

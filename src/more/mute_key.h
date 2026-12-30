#pragma once
// M mutes everything and says so for a moment, low in the middle where nothing else lives.
namespace mute_key {
inline bool muted = false;
inline float said = -9;
inline Idea idea{{.name = "mute_key", .about = "M mutes everything", .part = true,
  .start = [](Game &) { said = -9; },
  .keys = [](Game &g) {
    if (controls::pressed("mute")) muted = !muted, said = g.crowd.time();
  },
  .hud = [](Game &g, Hud &h, float w, float tall) {
    const float since = g.crowd.time() - said;
    if (since < 0 || since > 1.6f) return;
    const std::string words = muted ? "Muted" : "Sound on";
    const float wide = h.wide(h.bold, words, 34), fade = std::min(1.f, (1.6f - since) / .4f);
    h.box((w - wide) / 2 - 24, tall - 150, wide + 48, 64, {13, 13, 14, static_cast<unsigned char>(236 * fade)});
    h.write(h.bold, words, (w - wide) / 2, tall - 136, 34, {255, 255, 255, static_cast<unsigned char>(255 * fade)});
  },
  .heard = [](Game &, Sounds &s, Sounds::Moment &) { if (muted) s.all = 0; }}};  // never back to 1: the Everything slider had already said what full is
}
